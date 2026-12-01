"""标准库实现的 OpenAI 兼容模型客户端。"""

import asyncio
import json
import urllib.error
import urllib.request

from .config import HTTP_USER_AGENT


_MAX_RESPONSE_BYTES = 20 * 1024 * 1024


class _TransportError(RuntimeError):
    def __init__(self, category, status=None):
        super().__init__(category)
        self.category = category
        self.status = status


class ModelResponseError(RuntimeError):
    def __init__(self, stage, code, *, status=None, request_id=None, exception_type=None):
        self.diagnostic = {'stage': stage, 'code': code, 'http_status': status,
                           'request_id': request_id, 'exception_type': exception_type,
                           'message': '模型调用或响应解析失败；未将远端正文或凭据写入诊断'}
        super().__init__(code)


def parse_chat_response(raw):
    """解析已约定的 Chat Completions 文本及文本分块，不猜测其它协议。"""
    request_id = None
    try:
        envelope = json.loads(raw.decode('utf-8-sig'))
        request_id = envelope.get('id') if isinstance(envelope, dict) else None
        if not isinstance(request_id, str) or len(request_id) > 200:
            request_id = None
        message = envelope['choices'][0]['message']
        if message.get('refusal'):
            raise ModelResponseError('response', 'model_refusal', status=200, request_id=request_id)
        text = message['content']
        if isinstance(text, list):
            if not all(isinstance(p, dict) and p.get('type') == 'text' and isinstance(p.get('text'), str) for p in text):
                raise ValueError
            text = ''.join(p['text'] for p in text)
        if not isinstance(text, str):
            raise ValueError
        text = text.strip()
        if not text:
            raise ModelResponseError('parse', 'empty_content', status=200, request_id=request_id)
        if text.startswith('```'):
            lines = text.splitlines()
            if lines[0].strip().lower() not in ('```', '```json') or lines[-1].strip() != '```':
                raise ValueError
            text = '\n'.join(lines[1:-1]).strip()
        result = json.loads(text)
        if not isinstance(result, dict):
            raise ModelResponseError('parse', 'expected_json_object', status=200, request_id=request_id)
        return result
    except ModelResponseError:
        raise
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError) as exc:
        raise ModelResponseError('parse', 'invalid_chat_response', status=200,
                                 request_id=request_id, exception_type=type(exc).__name__) from None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _transport(request, timeout):
    opener = urllib.request.build_opener(_NoRedirect())
    try:
        with opener.open(request, timeout=timeout) as response:
            if response.status != 200:
                raise _TransportError('http', response.status)
            body = response.read(_MAX_RESPONSE_BYTES + 1)
    except urllib.error.HTTPError as error:
        status = error.code
        error.close()
        raise _TransportError('http', status) from None
    except (urllib.error.URLError, OSError, ValueError):
        raise _TransportError('connection') from None
    if len(body) > _MAX_RESPONSE_BYTES:
        raise _TransportError('size')
    return body


class ModelClient:
    """transport 为同步函数 (urllib.request.Request, timeout) -> bytes。

    transport 在工作线程中执行；省略时使用禁用重定向的 urllib。
    同一客户端的全部 ask 调用共享一个并发信号量。
    """

    def __init__(self, settings, transport=None):
        settings.validate(require_feishu=False)
        base = settings.vision_base_url.rstrip('/')
        self._url = base if base.endswith('/chat/completions') else base + '/chat/completions'
        self._key = settings.vision_api_key
        self._model = settings.vision_model
        self._timeout = settings.vision_timeout
        self._semaphore = asyncio.Semaphore(settings.vision_concurrency)
        self._transport = transport if transport is not None else _transport

    async def ask(self, prompt: str, payload: dict, images: list[str] | None = None) -> dict:
        user_json = json.dumps(payload, ensure_ascii=False, allow_nan=False)
        content = user_json
        if images:
            content = [{'type': 'text', 'text': user_json}]
            content.extend(
                {'type': 'image_url', 'image_url': {'url': image}}
                for image in images
            )
        body = json.dumps({
            'model': self._model,
            'messages': [
                {'role': 'system', 'content': prompt},
                {'role': 'user', 'content': content},
            ],
            'temperature': 0,
        }, ensure_ascii=False, allow_nan=False).encode('utf-8')
        request = urllib.request.Request(
            self._url,
            data=body,
            headers={
                'Authorization': 'Bearer ' + self._key,
                'Content-Type': 'application/json; charset=utf-8',
                'Accept': 'application/json',
                'User-Agent': HTTP_USER_AGENT,
            },
            method='POST',
        )
        async with self._semaphore:
            # 屏蔽传输异常细节，防止远端正文或凭据进入异常输出。
            try:
                raw = await asyncio.to_thread(self._transport, request, self._timeout)
            except _TransportError as error:
                if error.category == 'http' and type(error.status) is int:
                    raise ModelResponseError('transport', 'http_error', status=error.status, exception_type=type(error).__name__) from None
                if error.category == 'connection':
                    raise ModelResponseError('transport', 'connection_outcome_unknown', exception_type=type(error).__name__) from None
                if error.category == 'size':
                    raise RuntimeError('模型响应超过 20 MB 上限') from None
                raise RuntimeError('模型传输失败（敏感信息已隐藏）') from None
            except urllib.error.HTTPError as error:
                status = error.code
                error.close()
                if type(status) is int:
                    raise RuntimeError(f'模型服务 HTTP 状态异常：{status}') from None
                raise RuntimeError('模型服务 HTTP 状态异常') from None
            except (urllib.error.URLError, OSError):
                raise RuntimeError('模型服务连接失败') from None
            except (ValueError, UnicodeError):
                raise RuntimeError('模型传输或 JSON 数据无效') from None
            except Exception:
                raise RuntimeError('模型传输失败（敏感信息已隐藏）') from None
        if not isinstance(raw, bytes):
            raise RuntimeError('模型传输必须返回 bytes')
        if len(raw) > _MAX_RESPONSE_BYTES:
            raise RuntimeError('模型响应超过 20 MB 上限')
        return parse_chat_response(raw)
