"""任务处理器；真实分析模型与业务写回尚未接入。"""

import asyncio
import errno
import hashlib
import socket
import json
import os
import re
import subprocess
import shutil
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .config import HTTP_USER_AGENT


class BatchStopError(RuntimeError):
    """表示必须停止当前批次继续领取任务的固定业务信号。"""

    def __init__(self, reason):
        if reason not in ('unsupported_encoding', 'scheduler_paused', 'RISK_CONTROL'):
            raise ValueError('未知批次停止原因')
        self.reason = reason
        super().__init__('批次停止：' + reason)


async def simulate(task, storage):
    await asyncio.sleep(0)
    return {'simulation': True, 'task_id': task['id'],
            'message': '仅验证本地调度，未调用模型、查询规格或产生风险结论'}


async def analyze(task, storage):
    raise RuntimeError('真实视觉模型未配置，不能执行分析或产生风险结论')


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class SkuRequestError(ConnectionError):
    """只携带白名单网络诊断，不保留第三方异常原文。"""

    def __init__(self, error, method, path):
        reason = error.reason if isinstance(error, urllib.error.URLError) else error
        number = getattr(reason, 'errno', None)
        number = number if type(number) is int else None
        if isinstance(reason, (TimeoutError, socket.timeout)) or number in (errno.ETIMEDOUT, 10060):
            category = 'timeout'
        elif isinstance(reason, ConnectionRefusedError) or number in (errno.ECONNREFUSED, 10061):
            category = 'connection_refused'
        elif isinstance(reason, socket.gaierror):
            category = 'dns'
        elif isinstance(reason, ValueError):
            category = 'invalid_request'
        else:
            category = 'connection'
        known = (urllib.error.URLError, TimeoutError, ConnectionRefusedError,
                 ConnectionResetError, socket.gaierror, OSError, ValueError)
        exception_type = next((kind.__name__ for kind in known if type(error) is kind), 'network_error')
        self.diagnostic = {
            'exception_type': exception_type, 'errno': number, 'reason_category': category,
            'method': method if method in ('GET', 'POST') else 'OTHER',
            'route': '/api/v2/sku-tasks/{remote_id}' if method == 'GET' else '/api/v2/sku-tasks',
        }
        super().__init__('SKU 连接或请求失败（敏感请求信息已隐藏）')


class SkuHttpError(RuntimeError):
    """HTTP 拒绝只保存有限白名单信息；提交失败不代表远端未创建。"""

    def __init__(self, error, method):
        def clean(value):
            if not isinstance(value, (str, int)) or isinstance(value, bool):
                return None
            text = str(value)
            secrets = [value for name, value in os.environ.items() if value and
                       any(part in name.lower() for part in ('key', 'token', 'secret', 'password'))]
            for secret in sorted(secrets, key=len, reverse=True):
                text = text.replace(secret, '[已隐藏]')
            text = re.sub(r'https?://[^\s]+', '[链接已隐藏]', text, flags=re.I)
            text = re.sub(r'(?i)(bearer\s+|(?:api[_-]?key|token|password|secret|authorization)\s*[=:]\s*)[^\s,;]+',
                          '[凭据已隐藏]', text)
            return ''.join(char for char in text if char.isprintable())[:256]

        self.diagnostic = {
            'exception_type': 'HTTPError', 'status': error.code,
            'method': method if method in ('POST', 'GET') else 'OTHER',
            'route': '/api/v2/sku-tasks/{remote_id}' if method == 'GET' else '/api/v2/sku-tasks',
            'stage': 'poll' if method == 'GET' else 'submit',
        }
        headers = error.headers or {}
        for source, target in (('x-request-id', 'request_id'), ('server', 'server'),
                               ('cf-ray', 'cf_ray'), ('retry-after', 'retry_after')):
            value = clean(headers.get(source))
            if value is not None:
                self.diagnostic[target] = value
        try:
            raw = error.read(65537)
            if len(raw) <= 65536:
                body = json.loads(raw)
                if isinstance(body, dict):
                    nested = body.get('error')
                    detail = body.get('detail')
                    for item in (body, nested if isinstance(nested, dict) else {},
                                 detail if isinstance(detail, dict) else {}):
                        for field in ('code', 'message', 'title', 'detail', 'reason',
                                      'error_code', 'error_name', 'retry_after'):
                            value = clean(item.get(field))
                            if value is not None:
                                self.diagnostic['service_' + field] = value
                    if isinstance(nested, str):
                        self.diagnostic['service_error'] = clean(nested)
                    if type(body.get('retryable')) is bool:
                        self.diagnostic['service_retryable'] = body['retryable']
                    self.diagnostic['body_kind'] = 'json_object'
                else:
                    self.diagnostic['body_kind'] = 'non_object'
            else:
                self.diagnostic['body_kind'] = 'oversized'
        except (ValueError, UnicodeError):
            self.diagnostic['body_kind'] = 'non_json'
        except (OSError, AttributeError):
            self.diagnostic['body_kind'] = 'unavailable'
        finally:
            error.close()
        super().__init__(f'SKU HTTP 请求失败，状态码 {error.code}')


class SkuHandler:
    """约定 JSON 协议：提交返回 task_id；查询返回 status 和 result.status。"""

    def __init__(self, submit_concurrency=1, poll_interval=2, max_polls=60, timeout=30):
        self.submit_slots = asyncio.Semaphore(submit_concurrency)
        self.poll_interval = poll_interval
        self.max_polls = max_polls
        self.timeout = timeout

    def request(self, method, path, payload=None, idempotency_key=None):
        base = os.environ.get('SKU_API_BASE_URL', '').rstrip('/')
        key = os.environ.get('SKU_API_KEY')
        if not base or not key:
            raise RuntimeError('SKU_API_BASE_URL / SKU_API_KEY 未配置')
        parsed = urllib.parse.urlsplit(base)
        if parsed.scheme not in ('http', 'https') or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise RuntimeError('SKU_API_BASE_URL 必须是不含凭据、查询或片段的 HTTP(S) 地址')
        headers = {
            'Accept': 'application/json',
            'X-API-Key': key,
            'User-Agent': HTTP_USER_AGENT,
        }
        if idempotency_key:
            headers['Idempotency-Key'] = idempotency_key
        data = None
        if payload is not None:
            headers['Content-Type'] = 'application/json'
            data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        request = urllib.request.Request(base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.build_opener(NoRedirect).open(request, timeout=self.timeout) as response:
                if not 200 <= response.status < 300:
                    raise RuntimeError(f'SKU HTTP 状态异常，状态码 {response.status}')
                raw = response.read(2 * 1024 * 1024 + 1)
                if len(raw) > 2 * 1024 * 1024:
                    raise RuntimeError('SKU 响应超过大小限制')
        except urllib.error.HTTPError as exc:
            raise SkuHttpError(exc, method) from None
        except (urllib.error.URLError, OSError, ValueError) as error:
            raise SkuRequestError(error, method, path) from None
        try:
            body = json.loads(raw)
        except (ValueError, UnicodeError):
            raise RuntimeError('SKU 响应不是有效 JSON') from None
        if not isinstance(body, dict):
            raise RuntimeError('SKU 响应必须是 JSON 对象')
        return body

    @staticmethod
    def stop_reason(body):
        result = body.get('result')
        meta = result.get('meta') if isinstance(result, dict) else None
        scheduler = body.get('scheduler')
        if isinstance(meta, dict) and meta.get('reason') == 'unsupported_encoding':
            return 'unsupported_encoding'
        for item in (body, result, meta, scheduler, body.get('error')):
            if not isinstance(item, dict):
                continue
            if any(item.get(key) == 'RISK_CONTROL' for key in ('code', 'reason', 'error_code', 'status')):
                return 'RISK_CONTROL'
            if any(item.get(key) == 'scheduler paused' for key in ('reason', 'message', 'status')):
                return 'scheduler_paused'
        if scheduler == 'paused' or (isinstance(scheduler, dict) and
                                     any(scheduler.get(key) == 'paused' for key in ('status', 'state'))):
            return 'scheduler_paused'
        return None

    @staticmethod
    def saved_checkpoint(task, storage):
        if storage.db.execute('SELECT 1 FROM flow_tasks WHERE id=?', (task['id'],)).fetchone():
            return dict(storage.flow_task(task['id']).get('checkpoint') or {})
        row = storage.db.execute('SELECT checkpoint FROM tasks WHERE id=?', (task['id'],)).fetchone()
        return json.loads(row['checkpoint']) if row and row['checkpoint'] else {}

    def save_checkpoint(self, task, storage, value):
        checkpoint = self.saved_checkpoint(task, storage)
        checkpoint.update(value)
        storage.checkpoint(task['id'], checkpoint)

    async def request_saved(self, task, storage, method, path, payload=None,
                            idempotency_key=None, remote_id=None, retry_count=0):
        # to_thread 无法中断底层请求；取消时排空请求并保存提交回执，禁止丢失远端 ID。
        pending = asyncio.create_task(asyncio.to_thread(
            self.request, method, path, payload, idempotency_key))
        cancelled = False

        def save_network_error(error):
            checkpoint = self.saved_checkpoint(task, storage)
            raw = checkpoint.get('raw_response')
            raw_status = raw.get('status') if isinstance(raw, dict) else None
            checkpoint['request_error'] = {
                **error.diagnostic, 'attempt': retry_count + 1, 'retry_count': retry_count,
                'has_remote_id': bool(checkpoint.get('remote_task_id') or remote_id),
                'remote_terminal': checkpoint.get('remote_terminal') is True,
                'remote_status': checkpoint.get('remote_status') if checkpoint.get('remote_status') in
                ('queued', 'running', 'succeeded', 'failed', 'cancelled') else
                raw_status if raw_status in ('queued', 'running') else None,
            }
            if method == 'POST' and not checkpoint['request_error']['has_remote_id']:
                checkpoint['submission_outcome'] = 'outcome_unknown'
            checkpoint['request_errors'] = [*checkpoint.get('request_errors', []), checkpoint['request_error']]
            checkpoint['request_retry_count'] = retry_count
            storage.checkpoint(task['id'], checkpoint)

        try:
            body = await asyncio.shield(pending)
        except (SkuRequestError, SkuHttpError) as error:
            save_network_error(error)
            raise
        except asyncio.CancelledError:
            cancelled = True
            try:
                body = await pending
            except (SkuRequestError, SkuHttpError) as error:
                save_network_error(error)
                raise asyncio.CancelledError() from None
            except Exception:
                raise asyncio.CancelledError() from None
        identity = body.get('task_id') if remote_id is None else remote_id
        valid_id = (isinstance(identity, (str, int)) and not isinstance(identity, bool)
                    and bool(str(identity).strip()))
        terminal = body.get('status') in ('succeeded', 'failed', 'cancelled')
        reason = self.stop_reason(body)
        if valid_id or terminal or reason:
            checkpoint = {'raw_response': body, 'request_retry_count': retry_count}
            if valid_id:
                checkpoint['remote_task_id'] = str(identity)
            if terminal:
                checkpoint.update(remote_terminal=True, remote_status=body['status'])
            if reason:
                checkpoint['batch_stop_reason'] = reason
            self.save_checkpoint(task, storage, checkpoint)
        if cancelled:
            raise asyncio.CancelledError()
        if reason:
            raise BatchStopError(reason)
        return body

    async def __call__(self, task, storage):
        checkpoint = task.get('checkpoint')
        saved_success = (checkpoint or {}).get('remote_status') == 'succeeded'
        if checkpoint and not saved_success and (checkpoint.get('remote_terminal') is True or
                                                checkpoint.get('remote_status') in ('failed', 'cancelled')):
            raise RuntimeError('SKU 已有失败终态检查点，禁止再次执行或自动重新提交')
        body = checkpoint.get('raw_response') if saved_success else None
        if saved_success and not isinstance(body, dict):
            raise RuntimeError('SKU 成功检查点缺少原始响应，禁止自动重新提交')
        if saved_success and self.stop_reason(body) == 'unsupported_encoding':
            raise RuntimeError('SKU 成功检查点为 unsupported_encoding，禁止自动重新提交')
        # 历史停批信号不是当前风控；非终态必须查询原 ID，成功快照只做结果校验。
        if checkpoint:
            remote_id = checkpoint.get('remote_task_id')
            if not isinstance(remote_id, (str, int)) or isinstance(remote_id, bool) or not str(remote_id).strip():
                reason = checkpoint.get('batch_stop_reason')
                raw = checkpoint.get('raw_response')
                if not reason and isinstance(raw, dict):
                    reason = self.stop_reason(raw)
                if reason and not saved_success:
                    raise BatchStopError(reason)
                raise RuntimeError('SKU 检查点缺少有效远程任务 ID，禁止自动重新提交')
        else:
            async with self.submit_slots:
                body = await self.request_saved(
                    task, storage, 'POST', '/api/v2/sku-tasks',
                    {'product_url': task['payload']['product_url']}, task['id'])
                remote_id = body.get('task_id')
                if not isinstance(remote_id, (str, int)) or isinstance(remote_id, bool) or not str(remote_id).strip():
                    if body.get('status') in ('failed', 'cancelled'):
                        storage.checkpoint(task['id'], {
                            'remote_terminal': True, 'remote_status': body['status'],
                            'raw_response': body})
                    raise RuntimeError('SKU 提交响应缺少有效 task_id')
                storage.checkpoint(task['id'], {'remote_task_id': str(remote_id)})
                if body.get('status') not in ('succeeded', 'failed', 'cancelled'):
                    if body.get('success') is False or body.get('status') == 'error':
                        raise RuntimeError('SKU 提交返回业务失败；已保存远程任务 ID')
                    body = None
        path = '/api/v2/sku-tasks/' + urllib.parse.quote(str(remote_id), safe='')
        for index in range(self.max_polls):
            if body is None:
                try:
                    body = await self.request_saved(task, storage, 'GET', path, remote_id=remote_id)
                except SkuRequestError as error:
                    if error.diagnostic['reason_category'] not in (
                            'timeout', 'connection', 'connection_refused', 'dns'):
                        raise
                    body = await self.request_saved(
                        task, storage, 'GET', path, remote_id=remote_id, retry_count=1)
            state = body.get('status')
            if state in ('succeeded', 'failed', 'cancelled'):
                self.save_checkpoint(task, storage, {
                    'remote_task_id': str(remote_id), 'remote_terminal': True,
                    'remote_status': state, 'raw_response': body})
            if state in ('failed', 'cancelled'):
                raise RuntimeError(f'SKU 远端任务终态为 {state}；已保存完整响应，禁止自动重新提交')
            if state == 'succeeded':
                result = body.get('result')
                if body.get('success') is False or not isinstance(result, dict) or result.get('status') not in ('success', 'partial_success') or result.get('success') is False:
                    raise RuntimeError('SKU result 业务状态不是 success / partial_success')
                meta = result.get('meta')
                reason = meta.get('reason') if isinstance(meta, dict) else None
                if not saved_success and reason in ('unsupported_encoding', 'scheduler paused', 'RISK_CONTROL'):
                    raise BatchStopError({'scheduler paused': 'scheduler_paused'}.get(reason, reason))
                data = result.get('data')
                if not isinstance(data, dict) or not isinstance(meta, dict) or not isinstance(data.get('skus'), list) or not data['skus']:
                    raise RuntimeError('SKU result 缺少 data/meta 或有效 SKU 列表')
                product = data.get('product')
                identity = product.get('id') if isinstance(product, dict) else None
                expected_ids = []
                for value in (task.get('product_id'), task['payload'].get('product_id')):
                    if value is not None:
                        if isinstance(value, bool) or not isinstance(value, (str, int)) or not str(value).strip():
                            raise RuntimeError('SKU 本地商品身份无效')
                        expected_ids.append(str(value).strip())
                url = urllib.parse.urlsplit(task['payload']['product_url'])
                match = re.fullmatch(r'/offer/(\d+)\.html/?', url.path)
                if match:
                    expected_ids.append(match.group(1))
                query = urllib.parse.parse_qs(url.query, keep_blank_values=True)
                for key in ('id', 'offerId', 'offer_id', 'product_id'):
                    expected_ids.extend(query.get(key, []))
                if (isinstance(identity, bool) or not isinstance(identity, (str, int)) or
                        not str(identity).strip() or not expected_ids or
                        any(str(identity).strip() != value for value in expected_ids)):
                    raise RuntimeError('SKU 返回商品身份缺失或与本地商品/链接 ID 不一致')
                return {'simulation': False, 'remote_task_id': str(remote_id),
                        'result': result, 'raw_response': body}
            if body.get('success') is False or state not in ('queued', 'running'):
                raise RuntimeError('SKU 任务状态未知或业务失败')
            body = None
            if index + 1 < self.max_polls:
                await asyncio.sleep(self.poll_interval)
        raise RuntimeError('SKU 轮询达到上限；已保留远程任务 ID，不自动重新提交')


def backup_source(storage, source, name, mode='bitable'):
    if mode not in ('bitable', 'original-file'):
        raise ValueError('未知备份模式')
    path = Path(source)
    original_file = mode == 'original-file'
    if path.suffix.lower() not in ('.xls', '.xlsx', '.csv'):
        raise ValueError('仅支持 xls/xlsx/csv 源文件')
    if not isinstance(name, str) or not name.strip():
        raise ValueError('备份名称不能为空')
    if not path.is_file():
        raise ValueError('源文件不存在')
    absolute = path.resolve()
    try:
        relative = os.path.relpath(absolute, Path.cwd().resolve())
    except ValueError:
        raise ValueError('源文件与当前目录需位于同一 Windows 盘符，才能使用相对路径') from None
    if Path(relative).parts[0] == '..':
        raise ValueError('飞书 CLI 仅接受当前目录内的相对路径，请从源文件所在目录或其父目录执行')
    if not original_file:
        from .backup import backup_bitable
        return backup_bitable(storage, absolute, name)
    kind = 'original_file_upload'
    fingerprint = None
    if original_file:
        digest = hashlib.sha256()
        with absolute.open('rb') as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b''):
                digest.update(block)
        fingerprint = digest.hexdigest()
    saved = storage.backup_receipt(str(absolute))
    if saved:
        receipt = saved['receipt']
        if (original_file and isinstance(receipt, dict) and receipt.get('kind') == kind
                and receipt.get('source_sha256') == fingerprint
                and receipt.get('original_file_status') == 'succeeded'
                and isinstance(receipt.get('file_token'), str) and receipt['file_token'].strip()):
            return _original_file_backup_result(absolute, receipt, reused=True)
        raise ValueError('该源文件已有备份记录，禁止重复创建；请通过 status 查看 receipt 并人工核对')
    executable = os.environ.get('LARK_CLI_PATH') or shutil.which('lark-cli')
    if not executable and os.name == 'nt':
        bundled = Path.home() / '.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/bin/lark-cli.exe'
        if bundled.is_file():
            executable = str(bundled)
    if not executable:
        raise RuntimeError('未找到飞书命令程序，请配置 LARK_CLI_PATH')
    extension = path.suffix.lower()
    upload_name = name if name.lower().endswith(extension) else name + extension
    command = [executable, 'drive', '+upload', '--file', Path(relative).as_posix(),
               '--name', upload_name, '--as', 'user', '--format', 'json']
    initial = {'kind': kind, 'source_sha256': fingerprint,
               'original_file_status': 'unknown' if original_file else 'not_requested',
               'bitable_status': 'not_requested' if original_file else 'pending'}
    storage.start_backup(str(absolute), name, initial)
    try:
        completed = subprocess.run(command, capture_output=True, text=True, encoding='utf-8',
                                   errors='replace', timeout=300, check=False)
        receipt = {**initial, 'returncode': completed.returncode, 'stdout': completed.stdout,
                   'stderr': completed.stderr}
        try:
            envelope = json.loads(completed.stdout.lstrip('\ufeff'))
        except ValueError:
            envelope = {}
        envelope = envelope if isinstance(envelope, dict) else {}
        data = envelope.get('data')
        data = data if isinstance(data, dict) else {}
        success = completed.returncode == 0 and envelope.get('ok') is True
        token = data.get('file_token')
        success = success and isinstance(token, str) and bool(token.strip())
        if success:
            receipt.update(original_file_status='succeeded', file_token=token)
        error = None if success else '原文件上传未确认完成，请核对 receipt；禁止自动重传'
    except (OSError, subprocess.TimeoutExpired):
        receipt = {**initial, 'remote_result': 'unknown'}
        error = 'lark-cli 不可用或调用超时；远程结果需人工核对，不自动重建'
    storage.finish_backup(str(absolute), receipt, error)
    return _original_file_backup_result(absolute, receipt, error=error)


def _original_file_backup_result(source, receipt, reused=False, error=None):
    return {'source': str(source), 'mode': 'original-file',
            'status': 'failed' if error else 'succeeded', 'receipt': receipt,
            'original_file_status': receipt['original_file_status'],
            'bitable_status': 'not_requested', 'structured_backup_completed': False,
            'reused': reused, 'error': error,
            'message': '仅执行原文件保真上传；未执行结构化多维表格备份，未转换或解析源文件'}
