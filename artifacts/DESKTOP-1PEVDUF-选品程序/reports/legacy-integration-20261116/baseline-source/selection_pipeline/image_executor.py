"""独立图片网络执行器；不加载环境文件，不自动启动或重试付费请求。"""

import asyncio
import base64
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
import uuid
import warnings


class Blocked(ValueError):
    pass


class RequestUnknown(RuntimeError):
    pass


@dataclass
class Response:
    status: int
    body: bytes
    headers: dict


def positive(env, name, default):
    value = str(env.get(name, default))
    if not re.fullmatch(r'[1-9][0-9]*', value):
        raise Blocked('配置须为正整数：' + name)
    return int(value)


def safe_url(value):
    try:
        parsed = urllib.parse.urlsplit(value)
        valid = parsed.scheme in ('http', 'https') and parsed.hostname and parsed.port != 0
        if not valid or parsed.username or parsed.password or parsed.fragment:
            raise ValueError
    except (ValueError, TypeError):
        raise Blocked('HTTP地址配置无效') from None
    return value


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class HttpTransport:
    """同步有界HTTP传输，仅由独立线程池调用，不跟随重定向。"""

    def request(self, method, url, headers, body, timeout, limit):
        from .config import HTTP_USER_AGENT
        request_headers = {key: value for key, value in headers.items() if key.lower() != 'user-agent'}
        request_headers['User-Agent'] = HTTP_USER_AGENT
        request = urllib.request.Request(safe_url(url), data=body, headers=request_headers, method=method)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect())
        try:
            response = opener.open(request, timeout=timeout)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            data = response.read(limit + 1)
            if len(data) > limit:
                raise RequestUnknown('响应超限；禁止自动重发')
            return Response(response.code, data, dict(response.headers))


def inspect_image(data, max_bytes, max_pixels):
    if not data or len(data) > max_bytes:
        raise Blocked('图片字节数超限或为空')
    try:
        from PIL import Image
        with warnings.catch_warnings():
            warnings.simplefilter('error', Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as image:
                if image.format not in ('PNG', 'JPEG', 'WEBP'):
                    raise ValueError
                width, height = image.size
                if width < 1 or height < 1 or width * height > max_pixels or getattr(image, 'n_frames', 1) != 1:
                    raise ValueError
                fmt = image.format
                image.verify()
            with Image.open(io.BytesIO(data)) as image:
                image.load()
    except ImportError:
        raise Blocked('图片校验需要Pillow') from None
    except Exception:
        raise Blocked('图片内容、格式或尺寸校验失败') from None
    return {'PNG': 'image/png', 'JPEG': 'image/jpeg', 'WEBP': 'image/webp'}[fmt]


def validate_colors(content, identifiers, palette):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError
            result[key] = value
        return result
    try:
        text = content.strip()
        if text.startswith('```json\n') and text.endswith('```'):
            text = text[8:-3].strip()
        data = json.loads(text, object_pairs_hook=unique)
        if not isinstance(data, list) or not palette or len(set(identifiers)) != len(identifiers):
            raise ValueError
        result = {}
        for item in data:
            if not isinstance(item, dict) or set(item) != {'id', 'color'}:
                raise ValueError
            identifier, color = item['id'], item['color']
            if not isinstance(identifier, str) or identifier in result or color not in palette:
                raise ValueError
            result[identifier] = color
        if set(result) != set(identifiers) or len(set(result.values())) != len(result):
            raise ValueError
        return result
    except (ValueError, TypeError, AttributeError, KeyError):
        raise Blocked('颜色映射不完整、非字典颜色或发生源色合并') from None


class ReceiptStore:
    """独立执行回执，只追加确定内容；不存请求头、密钥或登录令牌。"""

    def __init__(self, path):
        self.db = sqlite3.connect(path)
        tables = {row[0] for row in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if tables - {'executor_receipts'}:
            self.db.close()
            raise Blocked('执行回执库不能与其他业务库混用')
        self.db.execute('CREATE TABLE IF NOT EXISTS executor_receipts (task_id TEXT,kind TEXT,payload TEXT NOT NULL,PRIMARY KEY(task_id,kind))')
        self.db.commit()

    def save(self, task_id, kind, value):
        payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            old = self.db.execute('SELECT payload FROM executor_receipts WHERE task_id=? AND kind=?', (task_id, kind)).fetchone()
            if old and old[0] != payload:
                raise Blocked('已有不同执行回执，拒绝覆盖')
            self.db.execute('INSERT OR IGNORE INTO executor_receipts VALUES(?,?,?)', (task_id, kind, payload))

    def load(self, task_id, kind):
        row = self.db.execute('SELECT payload FROM executor_receipts WHERE task_id=? AND kind=?', (task_id, kind)).fetchone()
        if row is None:
            raise Blocked('缺少持久执行回执，未知任务不得盲恢复')
        return json.loads(row[0])

    def close(self):
        self.db.close()


class ImageExecutor:
    def __init__(self, store, output_dir, env=None, transport=None):
        self.store = store
        self.env = dict(os.environ if env is None else env)
        self.output_dir = Path(output_dir)
        if not self.output_dir.is_dir():
            raise Blocked('产物目录必须已存在')
        self.max_bytes = positive(self.env, 'IMAGE_DELIVERY_MAX_BYTES', 25 * 1024 * 1024)
        self.max_pixels = positive(self.env, 'IMAGE_DELIVERY_MAX_PIXELS', 40_000_000)
        self.timeout = positive(self.env, 'IMAGE_DELIVERY_TIMEOUT', 300)
        self.poll_attempts = positive(self.env, 'IMAGE_DELIVERY_POLL_ATTEMPTS', 60)
        self.poll_seconds = positive(self.env, 'IMAGE_DELIVERY_POLL_SECONDS', 2)
        generation = positive(self.env, 'IMAGE_DELIVERY_GENERATION_CONCURRENCY', 1)
        upload = positive(self.env, 'IMAGE_DELIVERY_UPLOAD_CONCURRENCY', 1)
        self.generation_pool = ThreadPoolExecutor(max_workers=generation, thread_name_prefix='image-generation')
        self.upload_pool = ThreadPoolExecutor(max_workers=upload, thread_name_prefix='image-upload')
        self.generation_gate = asyncio.Semaphore(generation)
        self.upload_gate = asyncio.Semaphore(upload)
        self._upload_auth_lock = asyncio.Lock()
        self._upload_auth_attempted = False
        self._upload_token = None
        self.transport = transport or HttpTransport()
        receipt_path = self.output_dir / 'image-executor-receipts.sqlite3'
        if receipt_path.is_symlink():
            raise Blocked('执行回执路径不能是符号链接')
        self.receipts = ReceiptStore(receipt_path)

    def close(self):
        self.generation_pool.shutdown(wait=True)
        self.upload_pool.shutdown(wait=True)
        self.receipts.close()

    async def _request(self, method, url, headers=None, body=None, pool=None, limit=None):
        try:
            return await asyncio.get_running_loop().run_in_executor(
                pool or self.generation_pool, self.transport.request,
                method, safe_url(url), headers or {}, body, self.timeout, limit or self.max_bytes * 2 + 65536)
        except (Blocked, RequestUnknown):
            raise
        except Exception:
            # 不保留供应商错误原文、URL、请求头或密钥，也不链出底层异常。
            raise RequestUnknown('网络请求结果未知；请核对远端记录，禁止自动重发') from None

    async def _json(self, method, url, headers=None, value=None, pool=None, body=None):
        headers = dict(headers or {})
        if value is not None:
            body = json.dumps(value, ensure_ascii=False).encode('utf-8')
            headers['Content-Type'] = 'application/json'
        response = await self._request(method, url, headers, body, pool)
        if not 200 <= response.status < 300 or response.status == 202:
            raise RequestUnknown('远端HTTP状态异常：' + str(response.status))
        try:
            return json.loads(response.body), response.headers
        except (ValueError, TypeError):
            raise RequestUnknown('远端响应结构无效；禁止自动重发') from None

    async def _download(self, url, pool=None):
        response = await self._request('GET', url, pool=pool, limit=self.max_bytes)
        if response.status != 200:
            raise Blocked('图片下载HTTP状态异常')
        mime = inspect_image(response.body, self.max_bytes, self.max_pixels)
        declared = next((v for k, v in response.headers.items() if k.lower() == 'content-type'), '').split(';')[0].lower()
        if declared and declared not in (mime, 'application/octet-stream'):
            raise Blocked('图片声明类型与内容不一致')
        return response.body, mime

    def _provider(self, payload):
        provider = payload.get('provider')
        prefix = {'legacy': 'STUDIO_IMAGE_', 'gemini': 'STUDIO_GEMINI_'}.get(provider)
        if prefix is None:
            raise Blocked('未配置生图provider')
        values = [self.env.get(prefix + name, '').strip() for name in ('BASE_URL', 'MODEL', 'API_KEY')]
        if not all(values):
            raise Blocked('缺少生图BASE_URL、MODEL或API_KEY')
        base, model, key = values
        safe_url(base)
        if urllib.parse.urlsplit(base).query or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', model):
            raise Blocked('生图基础地址或模型标识无效')
        if self.env.get('IMAGE_DELIVERY_GENERATION_ENABLED') != 'true':
            raise Blocked('真实生图未显式启用')
        return provider, base.rstrip('/'), model, key

    async def generate(self, task_id):
        async with self.generation_gate:
            task = self.store.task(task_id)
            payload = task['payload']
            self.store.validate_retry(task)
            if task['generation_status'] != 'planned':
                raise Blocked('仅planned可生成；未知、已提交或已生成任务不重发')
            if payload.get('blocked_config') or payload.get('blocked_data'):
                raise Blocked('冻结任务仍存在配置或数据阻塞')
            provider, base, model, key = self._provider(payload)
            prompt = (payload.get('prompt') or {}).get('text')
            if not isinstance(prompt, str) or not prompt.strip():
                raise Blocked('缺少冻结提示词')
            parent_id = payload.get('depends_on')
            references = []
            if parent_id:
                parent = self.store.task(parent_id)
                if (parent['generation_status'] != 'generated' or
                        parent['payload'].get('slot') != 1 or
                        any(parent['payload'].get(k) != payload.get(k) for k in ('product_key', 'generation', 'color', 'retry_attempt'))):
                    raise Blocked('父图未生成或不属于当前商品颜色代次')
                data = Path(parent['artifact']).read_bytes()
                references.append((data, inspect_image(data, self.max_bytes, self.max_pixels)))
            else:
                if payload.get('slot') != 1:
                    raise Blocked('slot2/3必须依赖slot1')
                urls = payload.get('original_images') or []
                if not urls or (provider == 'gemini' and len(urls) > 14):
                    raise Blocked('原始参考图缺失或超限')
                for url in urls:
                    references.append(await self._download(url))
            if provider == 'legacy':
                url = base + '/images/edits'
                headers = {'Authorization': 'Bearer ' + key}
                body = {'model': model, 'prompt': prompt, 'n': 1, 'output_format': 'png',
                        'size': '1536x2048', 'quality': 'medium',
                        'images': [{'image_url': 'data:' + mime + ';base64,' + base64.b64encode(data).decode('ascii')}
                                   for data, mime in references]}
            else:
                url = base + '/models/' + model + ':generateContent'
                headers = {'x-goog-api-key': key}
                body = {'contents': [{'role': 'user', 'parts': [{'text': prompt}] + [
                    {'inlineData': {'mimeType': mime, 'data': base64.b64encode(data).decode('ascii')}}
                    for data, mime in references]}], 'generationConfig': {'responseModalities': ['IMAGE'],
                    'responseFormat': {'image': {'aspectRatio': '3:4', 'imageSize': '1K'}}}}
            # 序列化、路径及写权限检查都在付费提交标记前完成。
            wire_body = json.dumps(body, ensure_ascii=False).encode('utf-8')
            if len(wire_body) > self.max_bytes * 2 + 65536:
                raise Blocked('生成请求体超限')
            confirmation = self.output_dir / 'generation-write-confirmations.jsonl'
            if confirmation.is_symlink():
                raise Blocked('写前确认文件不能为符号链接')
            with confirmation.open('ab') as stream:
                stream.write((json.dumps({'task_id': task_id, 'event': 'pre_generation_write_confirmed'},
                                         ensure_ascii=False) + '\n').encode('utf-8'))
                stream.flush()
                os.fsync(stream.fileno())
            if any(self.output_dir.glob(hashlib.sha256(task_id.encode()).hexdigest() + '.*')):
                raise Blocked('提交前已存在任务产物，须核对回执')
            self.store.begin_generation(task_id)
            result, response_headers = await self._json('POST', url,
                {**headers, 'Content-Type': 'application/json'}, body=wire_body)
            try:
                request_id = result.get('id') if provider == 'legacy' else result.get('responseId')
                request_id = request_id or next((v for k, v in response_headers.items() if k.lower() == 'x-request-id'), None)
                if not isinstance(request_id, str) or not request_id or len(request_id) > 256:
                    raise ValueError
                if provider == 'legacy':
                    items = result['data']
                    if not isinstance(items, list) or len(items) != 1:
                        raise ValueError
                    item = items[0]
                    encoded, source, mime = item.get('b64_json'), item.get('url'), None
                else:
                    candidates = result['candidates']
                    if len(candidates) != 1:
                        raise ValueError
                    images = [p['inlineData'] for p in candidates[0]['content']['parts'] if 'inlineData' in p]
                    if len(images) != 1:
                        raise ValueError
                    encoded, source, mime = images[0]['data'], None, images[0]['mimeType']
                if not encoded and not source:
                    raise ValueError
            except (ValueError, TypeError, KeyError, IndexError, AttributeError):
                raise RequestUnknown('生成响应缺少真实回执或唯一图片；禁止重发') from None
            if source:
                safe_url(source)
            self.receipts.save(task_id, 'generation', {'request_id': request_id, 'provider': provider,
                'encoded': encoded, 'source': source, 'mime': mime})
            self.store.generation_receipt(task_id, {'request_id': request_id, 'provider': provider})
            return await self._finish_generation(task_id)

    async def resume_generation(self, task_id):
        """只读远端图片及本地落盘，永不POST生图。"""
        async with self.generation_gate:
            return await self._finish_generation(task_id)

    async def _finish_generation(self, task_id):
        task = self.store.task(task_id)
        if task['generation_status'] not in ('unknown', 'submitted'):
            raise Blocked('当前状态不能续取生成结果')
        saved = self.receipts.load(task_id, 'generation')
        receipt = {key: saved[key] for key in ('request_id', 'provider')}
        self.store.generation_receipt(task_id, receipt)
        if saved.get('encoded'):
            try:
                data = base64.b64decode(saved['encoded'], validate=True)
            except (ValueError, TypeError):
                raise RequestUnknown('图片编码无效；回执保留，禁止重新生成') from None
            actual_mime = inspect_image(data, self.max_bytes, self.max_pixels)
            if saved.get('mime') and saved['mime'] != actual_mime:
                raise RequestUnknown('生成图片类型不一致；禁止重新生成')
        else:
            data, actual_mime = await self._download(saved['source'])
        name = hashlib.sha256(task_id.encode()).hexdigest() + {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp'}[actual_mime]
        artifact = self.output_dir / name
        if artifact.is_symlink():
            raise Blocked('产物路径不能是符号链接')
        if artifact.exists():
            if artifact.read_bytes() != data:
                raise Blocked('产物已存在且内容不同，拒绝覆盖')
        else:
            retained = self.output_dir / ('received-generation-' + uuid.uuid4().hex + '.bin')
            with retained.open('xb') as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            # 完整接收原件永久保留；硬链接发布避免暴露未写完的正式图片。
            try:
                os.link(retained, artifact)
            except FileExistsError:
                if artifact.is_symlink() or artifact.read_bytes() != data:
                    raise Blocked('产物已存在且内容不同，拒绝覆盖') from None
        self.store.generation_receipt(task_id, receipt, str(artifact.resolve()))
        return {'task_id': task_id, 'generation_status': 'generated'}

    async def upload(self, task_id, *, imagehost_sku=None):
        async with self.upload_gate:
            task = self.store.task(task_id)
            if task['generation_status'] != 'generated' or task['upload_status'] not in ('pending', 'failed'):
                raise Blocked('上传无生成产物或已有未知上传；不得重传或重生')
            sku = str(task['payload']['product_key']) if imagehost_sku is None else imagehost_sku
            if not isinstance(sku, str) or not sku.strip() or any(ord(character) < 32 or ord(character) == 127 for character in sku):
                raise Blocked('图床商品标识为空或包含非法控制字符')
            base, username, password = [self.env.get('IMAGEHOST_' + k, '').strip() for k in ('BASE_URL', 'USERNAME', 'PASSWORD')]
            if not all((base, username, password)):
                raise Blocked('缺少图床配置')
            safe_url(base)
            if urllib.parse.urlsplit(base).query:
                raise Blocked('图床基础地址不能包含查询参数')
            base = base.rstrip('/')
            data = Path(task['artifact']).read_bytes()
            mime = inspect_image(data, self.max_bytes, self.max_pixels)
            pool = self.upload_pool
            login, _ = await self._json('POST', base + '/api/auth/login',
                {'Content-Type': 'application/x-www-form-urlencoded'}, pool=pool,
                body=urllib.parse.urlencode({'username': username, 'password': password}).encode())
            token = login.get('access_token')
            if not isinstance(token, str) or not token:
                raise Blocked('图床未返回有效令牌')
            headers = {'Authorization': 'Bearer ' + token}
            me, _ = await self._json('GET', base + '/api/auth/me', headers, pool=pool)
            employee = me.get('employee_id')
            if not isinstance(employee, (str, int)) or not str(employee):
                raise Blocked('图床未提供员工标识')
            # 上传名称与任务身份一一对应，不用源颜色名称合并文件。
            stem = hashlib.sha256(task_id.encode()).hexdigest()
            extension = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp'}[mime]
            filename = stem + extension
            boundary = 'image-' + uuid.uuid4().hex
            chunks = []
            for key, value in {'sku': sku, 'ratio_width': 3, 'ratio_height': 4, 'min_short_side_px': 1500}.items():
                chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode())
            chunks += [f'--{boundary}\r\nContent-Disposition: form-data; name="files"; filename="{filename}"\r\nContent-Type: {mime}\r\n\r\n'.encode(),
                       data, f'\r\n--{boundary}--\r\n'.encode()]
            self.store.begin_upload(task_id)
            accepted, _ = await self._json('POST', base + '/api/images/upload',
                {**headers, 'Content-Type': 'multipart/form-data; boundary=' + boundary}, pool=pool, body=b''.join(chunks))
            try:
                items = accepted['results']
                if (len(items) != 1 or items[0].get('success') is not True or
                        items[0].get('filename', items[0].get('image', {}).get('original_filename')) != filename or
                        items[0].get('image', {}).get('original_filename') != filename):
                    raise ValueError
                remote_id = items[0]['image']['id']
                if not isinstance(remote_id, (str, int)) or not str(remote_id):
                    raise ValueError
            except (ValueError, TypeError, KeyError, IndexError):
                raise RequestUnknown('上传受理结构不明确；须对账，不能重新生成') from None
            self.receipts.save(task_id, 'upload', {'base': base, 'employee': str(employee), 'sku': sku,
                'filename': filename, 'remote_id': str(remote_id)})
            return await self._finish_upload(task_id, token)

    async def reconcile_upload(self, task_id):
        """仅按已证实列表协议查找原文件，不重新上传。"""
        task = self.store.task(task_id)
        if task['generation_status'] != 'generated' or task['upload_status'] != 'unknown':
            raise Blocked('当前状态不能对账上传')
        base, username, password = [self.env.get('IMAGEHOST_' + k, '').strip()
                                    for k in ('BASE_URL', 'USERNAME', 'PASSWORD')]
        if not all((base, username, password)):
            raise Blocked('缺少图床配置')
        base = safe_url(base).rstrip('/')
        async with self.upload_gate:
            async with self._upload_auth_lock:
                if not self._upload_token:
                    if self._upload_auth_attempted:
                        raise Blocked('本次图床鉴权已失败，禁止重复登录')
                    self._upload_auth_attempted = True
                    login, _ = await self._json('POST', base + '/api/auth/login',
                        {'Content-Type': 'application/x-www-form-urlencoded'}, pool=self.upload_pool,
                        body=urllib.parse.urlencode({'username': username, 'password': password}).encode())
                    token = login.get('access_token')
                    if not isinstance(token, str) or not token:
                        raise Blocked('图床未返回有效令牌')
                    me, _ = await self._json('GET', base + '/api/auth/me',
                        {'Authorization': 'Bearer ' + token}, pool=self.upload_pool)
                    employee = me.get('employee_id')
                    if not isinstance(employee, (str, int)) or not str(employee):
                        raise Blocked('图床未提供员工标识')
                    self._upload_token, self._upload_employee, self._upload_base = token, str(employee), base
                if self._upload_base != base:
                    raise Blocked('图床服务身份不一致')
            mime = inspect_image(Path(task['artifact']).read_bytes(), self.max_bytes, self.max_pixels)
            filename = hashlib.sha256(task_id.encode()).hexdigest() + {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp'}[mime]
            sku = str(task['payload']['product_key'])
            query = urllib.parse.urlencode({'sku': sku, 'filename': filename, 'employee_id': self._upload_employee, 'page_size': 200})
            response, _ = await self._json('GET', base + '/api/images?' + query,
                {'Authorization': 'Bearer ' + self._upload_token}, pool=self.upload_pool)
            items = response.get('items')
            if not isinstance(items, list) or response.get('total') != len(items):
                raise Blocked('图床对账分页不完整')
            matches = [item for item in items if item.get('sku') == sku and item.get('original_filename') == filename
                       and str(item.get('employee_id')) == self._upload_employee]
            if not matches:
                self.receipts.save(task_id, 'upload_reconciliation', {'state': 'not_found', 'filename': filename,
                    'sku': sku, 'base': base, 'employee': self._upload_employee})
                raise Blocked('未找到唯一原上传；仅显式一次授权可派生重传')
            if len(matches) != 1 or not matches[0].get('id'):
                raise Blocked('未找到唯一原上传；不能据此重传')
            self.receipts.save(task_id, 'upload', {'base': base, 'employee': self._upload_employee,
                'sku': sku, 'filename': filename, 'remote_id': str(matches[0]['id'])})
            return await self._finish_upload(task_id, self._upload_token)

    async def resume_upload(self, task_id, token=None):
        """仅正常鉴权及GET既有remoteID，不重新上传或生图。"""
        async with self.upload_gate:
            saved = self.receipts.load(task_id, 'upload')
            token = token or self.env.get('IMAGEHOST_ACCESS_TOKEN')
            if not isinstance(token, str) or not token:
                token = await self._resume_upload_token(saved['base'], saved['employee'])
            return await self._finish_upload(task_id, token)

    async def _resume_upload_token(self, saved_base, saved_employee):
        async with self._upload_auth_lock:
            if self._upload_token:
                if self._upload_employee != str(saved_employee) or self._upload_base != saved_base.rstrip('/'):
                    raise Blocked('缓存图床鉴权与原上传服务或员工身份不一致')
                return self._upload_token
            if self._upload_auth_attempted:
                raise Blocked('本次图床鉴权已失败，禁止重复登录')
            base, username, password = [self.env.get('IMAGEHOST_' + k, '').strip()
                                        for k in ('BASE_URL', 'USERNAME', 'PASSWORD')]
            if not all((base, username, password)) or base.rstrip('/') != saved_base.rstrip('/'):
                raise Blocked('续接图床配置缺失或服务身份不一致')
            base = safe_url(base).rstrip('/')
            self._upload_auth_attempted = True
            login, _ = await self._json('POST', base + '/api/auth/login',
                {'Content-Type': 'application/x-www-form-urlencoded'}, pool=self.upload_pool,
                body=urllib.parse.urlencode({'username': username, 'password': password}).encode())
            token = login.get('access_token')
            if not isinstance(token, str) or not token:
                raise Blocked('图床未返回有效令牌')
            me, _ = await self._json('GET', base + '/api/auth/me',
                                   {'Authorization': 'Bearer ' + token}, pool=self.upload_pool)
            if not isinstance(me.get('employee_id'), (str, int)) or not str(me['employee_id']):
                raise Blocked('图床未提供员工标识')
            if str(me['employee_id']) != str(saved_employee):
                raise Blocked('图床续接员工身份与原上传回执不一致')
            self._upload_employee = str(me['employee_id'])
            self._upload_base = base
            self._upload_token = token
            return token

    async def _finish_upload(self, task_id, token):
        task = self.store.task(task_id)
        if task['upload_status'] != 'unknown' or task['generation_status'] != 'generated':
            raise Blocked('当前状态不能续接上传')
        saved = self.receipts.load(task_id, 'upload')
        base = safe_url(saved['base'])
        remote_id, filename = saved['remote_id'], saved['filename']
        headers = {'Authorization': 'Bearer ' + token}
        for _ in range(self.poll_attempts):
            state, _ = await self._json('GET', base + '/api/images/' + urllib.parse.quote(remote_id, safe=''), headers, pool=self.upload_pool)
            if state.get('status') in ('success', 'completed') and state.get('current_revision'):
                if state.get('original_filename') and state['original_filename'] != filename:
                    raise RequestUnknown('图床文件身份不匹配，须对账')
                parts = [saved['employee'], saved['sku'], Path(filename).stem]
                url = base + '/api/public/images/' + '/'.join(urllib.parse.quote(x, safe='') for x in parts) + '/processed?rev=' + urllib.parse.quote(str(state['current_revision']), safe='')
                self.store.upload_receipt(task_id, {'remote_id': remote_id, 'url': url})
                return {'task_id': task_id, 'upload_status': 'uploaded'}
            if state.get('status') in ('failed', 'error'):
                raise RequestUnknown('图床处理失败；保留生成产物，须对账上传')
            await asyncio.sleep(self.poll_seconds)
        raise RequestUnknown('图床处理超时；禁止重复上传或重新生成')

    async def match_colors(self, product_type, records, palette):
        if not records or not palette:
            raise Blocked('缺少颜色记录或标准字典')
        identifiers = [record.get('id') for record in records]
        if any(not isinstance(x, str) or not x for x in identifiers) or len(set(identifiers)) != len(identifiers):
            raise Blocked('颜色原规格标识无效')
        base, model, key = [self.env.get('STUDIO_COLOR_LLM_' + k, '').strip() for k in ('BASE_URL', 'MODEL', 'API_KEY')]
        if not any((base, model, key)):
            base, model, key = [self.env.get(k, '').strip() for k in
                                ('VISION_API_BASE_URL', 'VISION_MODEL', 'VISION_API_KEY')]
        if not all((base, model, key)):
            raise Blocked('缺少独立颜色模型配置')
        safe_url(base)
        content = [{'type': 'text', 'text': json.dumps({'product_type': product_type,
                    'variants': [{'id': r['id'], 'color': r.get('color', '')} for r in records]}, ensure_ascii=False)}]
        for record in records:
            if not record.get('images'):
                raise Blocked('源颜色缺少参考图，不能猜测映射')
            for url in record['images']:
                data, mime = await self._download(url)
                content += [{'type': 'text', 'text': '以下参考图属于原规格 id=' + record['id']},
                            {'type': 'image_url', 'image_url': {'url': 'data:' + mime + ';base64,' + base64.b64encode(data).decode('ascii')}}]
        system = ('依据原颜色名和全部参考图，为每个原规格选择不同标准色。禁止合并、遗漏、伪造标识或任意改色。'
                  '无合理映射则返回空数组。仅返回JSON数组，每项严格为{id:原标识,color:标准颜色}。允许颜色：' + json.dumps(list(palette), ensure_ascii=False))
        url = base.rstrip('/')
        if not url.endswith('/chat/completions'):
            url += '/chat/completions'
        async with self.generation_gate:
            result, _ = await self._json('POST', url, {'Authorization': 'Bearer ' + key},
                {'model': model, 'messages': [{'role': 'system', 'content': system}, {'role': 'user', 'content': content}]})
        try:
            return validate_colors(result['choices'][0]['message']['content'], identifiers, palette)
        except (KeyError, IndexError, TypeError):
            raise Blocked('颜色模型输出缺少有效聊天内容') from None
