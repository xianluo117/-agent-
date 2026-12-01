"""Injected, read-only web adapter. No production identity or server is configured.

Repository implementations must enforce scope/batch authorization on every query
(including counts) and bound database execution time. In-memory export artifacts
are process-local, private, and deliberately do not survive restart.
"""
from dataclasses import asdict, dataclass
import csv
import hashlib
import hmac
import io
from pathlib import Path
import secrets
import threading
import time
from urllib.parse import urlencode, parse_qs, quote

from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, Response
from jinja2 import Environment, FileSystemLoader, select_autoescape
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.concurrency import run_in_threadpool

from .query_contracts import Principal, ProductQuery, PUBLIC_FIELDS, visible_product


@dataclass(frozen=True)
class ExportPolicy:
    max_rows: int = 1000
    max_bytes: int = 1_000_000
    max_artifacts: int = 16
    ttl_seconds: int = 120
    min_interval_seconds: int = 10
    max_subjects: int = 1024
    max_seconds: int = 10

    def __post_init__(self):
        limits = {'max_rows': 10000, 'max_bytes': 10_000_000,
                  'max_artifacts': 64, 'ttl_seconds': 300,
                  'min_interval_seconds': 3600, 'max_subjects': 4096,
                  'max_seconds': 30}
        if any(type(getattr(self, k)) is not int or not 1 <= getattr(self, k) <= v
               for k, v in limits.items()):
            raise ValueError('invalid export limits')


def create_app(repo, authentication=None, *, audit=None, trusted_origin=None,
               export_policy=None, clock=time.monotonic, synthetic=False):
    """Auth: sync (Request)->Principal|None; audit: sync (dict)->True.

    Export POST accepts query-string ProductQuery filters and either the
    X-CSRF-Token header or a <=4096 byte URL-encoded csrf_token form body.
    Origin must exactly equal the explicitly configured trusted_origin.
    Repository and audit callbacks MUST enforce their own execution timeout;
    elapsed checks reject late results but cannot preempt a Python callback.
    """
    policy = export_policy or ExportPolicy()
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    templates = Environment(loader=FileSystemLoader(Path(__file__).parent / 'templates'),
                            autoescape=select_autoescape(['html']))
    templates.globals.update(
        synthetic=synthetic,
        quote=quote,
        field_labels={'id': '商品编号', 'title': '商品标题', 'category': '类目',
                      'status': '状态', 'generation': '代次', 'updated_at': '更新时间'},
        state_labels={'ready': '就绪', 'succeeded': '已成功', 'failed': '失败',
                      'blocked': '已阻断', 'unknown': '结果未知', 'pending': '待处理',
                      'running': '处理中', 'completed': '已完成', 'excluded': '已排除'})

    def error_response(request, status, detail):
        # Browser navigation gets a safe actionable view; API clients keep JSON.
        form_export = (request.method == 'POST' and request.url.path == '/api/v1/exports'
                       and request.headers.get('content-type', '').split(';')[0] == 'application/x-www-form-urlencoded')
        if ('text/html' not in request.headers.get('accept', '')
                or (request.url.path.startswith('/api/') and not form_export)):
            return JSONResponse({'detail': detail}, status_code=status)
        messages = {
            401: ('需要登录', '当前会话未通过身份验证，请联系管理员确认访问方式。'),
            403: ('无法执行此操作', '当前权限、来源或验证信息不满足要求。请返回目录刷新后重试。'),
            404: ('未找到可访问的内容', '内容不存在、已失效或不在当前授权范围内。'),
            413: ('请求超出范围', '请减少筛选结果后重新导出，或缩短提交内容。'),
            422: ('筛选条件无效', '页码应为 1–1000，每页条数应为 1–100；请检查筛选条件。'),
            429: ('导出暂时繁忙', '请稍后重试，避免重复提交导出请求。'),
            503: ('查询暂不可用', '本次请求未完成，请稍后返回目录重试。')}
        title, message = messages.get(status, ('请求未完成', '请返回商品目录重试。'))
        return HTMLResponse(templates.get_template('read_error.html').render(
            error_title=title, error_message=message, error_status=status), status_code=status)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request, exc):
        return error_response(request, exc.status_code, exc.detail)

    lock = threading.Lock()
    artifacts, rates = {}, {}
    secret = secrets.token_bytes(32)

    @app.middleware('http')
    async def secure_response(request, call_next):
        try:
            response = await call_next(request)
        except Exception:
            response = error_response(request, 503, 'request unavailable')
        response.headers.update({'Cache-Control': 'no-store, private',
                                 'X-Content-Type-Options': 'nosniff',
                                 # Keep same-origin form POST Origin non-opaque in Chromium;
                                 # cross-origin requests still disclose no referrer.
                                 'Referrer-Policy': 'same-origin',
                                 'Content-Security-Policy': "default-src 'none'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"})
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request, exc):
        return error_response(request, 422, 'invalid request')

    def principal(request):
        p = authentication(request) if authentication else None
        if not isinstance(p, Principal) or not p.subject or len(p.subject) > 256:
            raise HTTPException(401, 'authentication required')
        if not p.scopes or p.batches == frozenset():
            raise HTTPException(403, 'access denied')
        return p

    def query(request):
        allowed = {'q', 'category', 'status', 'batch_id', 'page', 'page_size', 'sort'}
        params = request.query_params
        if any(k not in allowed or len(params.getlist(k)) != 1 for k in params):
            raise HTTPException(422, 'invalid query')
        try:
            values = dict(params)
            for k in ('page', 'page_size'):
                if k in values:
                    values[k] = int(values[k])
            return ProductQuery(**values)
        except (TypeError, ValueError):
            raise HTTPException(422, 'invalid query') from None

    def scoped(p, q):
        required = {q.sort}
        if q.q:
            required.update({'id', 'title'})
        if q.category:
            required.add('category')
        if q.status:
            required.add('status')
        # Default ID ordering is intrinsic pagination, not an exposed sort choice.
        if q.sort == 'id':
            required.discard('id')
            if q.q:
                required.add('id')
        if not required <= p.fields:
            raise HTTPException(403, 'field access denied')
        if q.batch_id and p.batches is not None and q.batch_id not in p.batches:
            raise HTTPException(404, 'not found')

    def html(name, **context):
        return HTMLResponse(templates.get_template(name).render(**context))

    def csrf(p):
        expiry = str(int(clock()) + policy.ttl_seconds)
        digest = hmac.new(secret, (p.subject + '\0' + expiry).encode(), hashlib.sha256).hexdigest()
        return expiry + '.' + digest

    def valid_csrf(p, token):
        try:
            expiry, digest = token.split('.')
            expected = hmac.new(secret, (p.subject + '\0' + expiry).encode(), hashlib.sha256).hexdigest()
            return clock() < int(expiry) <= clock() + policy.ttl_seconds and hmac.compare_digest(digest, expected)
        except (ValueError, AttributeError):
            return False

    @app.get('/assets/read.css')
    def read_stylesheet():
        css = (Path(__file__).parent / 'templates' / 'read.css').read_bytes()
        return Response(css, media_type='text/css')

    @app.get('/api/v1/csrf')
    def csrf_endpoint(request: Request):
        return {'csrf_token': csrf(principal(request))}

    def listing(request):
        p, q = principal(request), query(request)
        scoped(p, q)
        page = repo.list_products(p, q)
        return p, q, page, [visible_product(row, p) for row in page.items]

    @app.get('/api/v1/products')
    def products_api(request: Request):
        p, q, page, items = listing(request)
        return {'items': items, 'total': page.total, 'page': q.page, 'page_size': q.page_size}

    @app.get('/products')
    @app.get('/')
    def products_html(request: Request):
        p, q, page, items = listing(request)
        def link(number):
            return '/products?' + urlencode({**asdict(q), 'page': number})
        fields = sorted(p.fields & PUBLIC_FIELDS)
        return html('read_list.html', items=items, fields=fields,
                    field_labels={'id': '商品编号', 'title': '商品标题', 'category': '类目',
                                  'status': '状态', 'generation': '代次', 'updated_at': '更新时间'},
                    query=q, total=page.total, previous=link(q.page - 1) if q.page > 1 else None,
                    next=link(q.page + 1) if q.page < 1000 and q.page * q.page_size < page.total else None,
                    export_url='/api/v1/exports?' + urlencode(asdict(q)),
                    csrf_token=csrf(p), can_export=p.can_export and audit is not None and trusted_origin is not None,
                    can_filter_q={'id', 'title'} <= p.fields, can_filter_category='category' in p.fields,
                    can_filter_status='status' in p.fields, can_filter_batch=p.batches is None or bool(p.batches),
                    active='products', batch_id=q.batch_id, can_view_progress='status' in p.fields,
                    sort_fields=[f for f in ('id', 'title', 'updated_at') if f == 'id' or f in p.fields],
                    export_max_rows=policy.max_rows, quote=quote)

    def detail(request, product_id):
        p = principal(request)
        if len(product_id) > 120:
            raise HTTPException(404, 'not found')
        row = repo.get_product(p, product_id)
        if row is None:
            raise HTTPException(404, 'not found')
        return visible_product(row, p)

    @app.get('/api/v1/products/{product_id}')
    def detail_api(request: Request, product_id: str):
        return detail(request, product_id)

    @app.get('/products/{product_id}')
    def detail_html(request: Request, product_id: str):
        p = principal(request)
        return html('read_detail.html', item=detail(request, product_id),
                    field_labels={'id': '商品编号', 'title': '商品标题', 'category': '类目',
                                  'status': '状态', 'generation': '代次', 'updated_at': '更新时间'},
                    active='products', can_export=p.can_export and audit is not None and trusted_origin is not None,
                    batch_id='')

    def progress(request, batch_id):
        p = principal(request)
        if 'status' not in p.fields:
            raise HTTPException(403, 'field access denied')
        if len(batch_id) > 120 or (p.batches is not None and batch_id not in p.batches):
            raise HTTPException(404, 'not found')
        result = repo.batch_progress(p, batch_id)
        if result is None:
            raise HTTPException(404, 'not found')
        return asdict(result)

    @app.get('/api/v1/batches/{batch_id}/progress')
    def progress_api(request: Request, batch_id: str):
        return progress(request, batch_id)

    @app.get('/batches/{batch_id}/progress')
    def progress_html(request: Request, batch_id: str):
        p = principal(request)
        return html('read_progress.html', progress=progress(request, batch_id), active='progress',
                    can_export=p.can_export and audit is not None and trusted_origin is not None,
                    batch_id=batch_id, can_view_progress=True)

    def cleanup():
        now = clock()
        for key in list(artifacts):
            if artifacts[key]['expires'] <= now:
                del artifacts[key]
        for key in list(rates):
            if rates[key] + policy.min_interval_seconds <= now:
                del rates[key]

    def authorize_export(p):
        if not p.can_export or not (p.fields & PUBLIC_FIELDS) or audit is None:
            raise HTTPException(403, 'export denied')

    def audited(event):
        if audit(event) is not True:
            raise HTTPException(503, 'export unavailable')

    def create_export(p, q):
        authorize_export(p)
        scoped(p, q)
        # Serialize bounded snapshot/render/audit/storage work, without an unbounded queue.
        if not lock.acquire(blocking=False):
            raise HTTPException(429, 'export busy')
        try:
            cleanup()
            if p.subject in rates or len(rates) >= policy.max_subjects or len(artifacts) >= policy.max_artifacts:
                raise HTTPException(429, 'export limit reached')
            rates[p.subject] = clock()
            start = clock()
            rows = repo.export_products(p, q, policy.max_rows)
            if clock() - start > policy.max_seconds:
                raise HTTPException(503, 'export unavailable')
            if len(rows) > policy.max_rows:
                raise HTTPException(413, 'narrow export filters')
            fields = sorted(p.fields & PUBLIC_FIELDS)
            payload = bytearray()
            def append(values):
                buffer = io.StringIO(newline='')
                csv.writer(buffer).writerow(values)
                encoded = buffer.getvalue().encode('utf-8')
                if len(payload) + len(encoded) > policy.max_bytes:
                    raise HTTPException(413, 'narrow export filters')
                payload.extend(encoded)
            append(fields)
            def cell(value):
                text = str(value)
                if len(text) > policy.max_bytes:
                    raise HTTPException(413, 'narrow export filters')
                # Prefix formulas, whitespace/control-led content (including CR/LF).
                if text and (text[0] in '=+-@' or text[0].isspace() or ord(text[0]) < 32 or ord(text[0]) == 127):
                    text = "'" + text
                return text
            for row in rows:
                append([cell(getattr(row, field)) for field in fields])
                if clock() - start > policy.max_seconds:
                    raise HTTPException(503, 'export unavailable')
            key = secrets.token_urlsafe(32)
            metadata = {'action': 'export_created', 'subject': p.subject, 'artifact_id': key,
                        'query': asdict(q), 'fields': fields, 'scopes': sorted(p.scopes),
                        'batches': None if p.batches is None else sorted(p.batches),
                        'rows': len(rows), 'bytes': len(payload),
                        'sha256': hashlib.sha256(payload).hexdigest(),
                        'snapshot_generations': [(r.org_id, r.shop_id, r.id, r.generation) for r in rows]}
            audited(metadata)
            if clock() - start > policy.max_seconds:
                raise HTTPException(503, 'export unavailable')
            artifacts[key] = {'principal': p, 'expires': clock() + policy.ttl_seconds,
                              'payload': bytes(payload), 'query': q}
            return JSONResponse({'id': key, 'download_url': '/api/v1/exports/' + key,
                                 'expires_in': policy.ttl_seconds}, status_code=201)
        finally:
            lock.release()

    @app.post('/api/v1/exports')
    async def export_endpoint(request: Request):
        p = await run_in_threadpool(principal, request)
        authorize_export(p)
        if not trusted_origin or request.headers.get('origin') != trusted_origin:
            raise HTTPException(403, 'origin denied')
        token = request.headers.get('x-csrf-token', '')
        if not token:
            if request.headers.get('content-type', '').split(';')[0] != 'application/x-www-form-urlencoded':
                raise HTTPException(403, 'CSRF denied')
            body = bytearray()
            async for chunk in request.stream():
                if len(body) + len(chunk) > 4096:
                    raise HTTPException(413, 'request too large')
                body.extend(chunk)
            try:
                values = parse_qs(body.decode('ascii'), max_num_fields=2)
                tokens = values.get('csrf_token', [])
                token = tokens[0] if len(tokens) == 1 else ''
            except ValueError:
                raise HTTPException(403, 'CSRF denied') from None
        if not valid_csrf(p, token):
            raise HTTPException(403, 'CSRF denied')
        response = await run_in_threadpool(create_export, p, query(request))
        if request.headers.get('content-type', '').split(';')[0] == 'application/x-www-form-urlencoded':
            import json
            result = json.loads(response.body)
            return HTMLResponse(templates.get_template('read_export.html').render(
                **result, active='products', can_export=True, batch_id=''), status_code=201)
        return response

    @app.get('/api/v1/exports/{artifact_id}')
    def download(request: Request, artifact_id: str):
        p = principal(request)
        authorize_export(p)
        if not lock.acquire(blocking=False):
            raise HTTPException(429, 'export busy')
        try:
            cleanup()
            artifact = artifacts.get(artifact_id)
            if not artifact or artifact['principal'].subject != p.subject:
                raise HTTPException(404, 'not found')
            old = artifact['principal']
            # Conservative: every original granted scope/batch must remain authorized.
            if not old.scopes <= p.scopes or not (old.fields & PUBLIC_FIELDS) <= p.fields:
                raise HTTPException(403, 'export denied')
            if p.batches is not None and (old.batches is None or not old.batches <= p.batches):
                raise HTTPException(403, 'export denied')
            scoped(p, artifact['query'])
            audited({'action': 'export_downloaded', 'subject': p.subject, 'artifact_id': artifact_id})
            return Response(artifact['payload'], media_type='text/csv; charset=utf-8',
                            headers={'Content-Disposition': 'attachment; filename="products.csv"'})
        finally:
            lock.release()

    return app
