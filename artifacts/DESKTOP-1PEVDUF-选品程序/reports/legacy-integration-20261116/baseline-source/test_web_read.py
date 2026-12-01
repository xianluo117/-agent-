"""Dependency-free ASGI harness; synthetic fixtures only, no network or DB."""
import asyncio
from dataclasses import replace
import json
import unittest
from urllib.parse import urlsplit

from selection_pipeline.query_contracts import (Principal, Product, ProductPage,
                                                BatchProgress, PUBLIC_FIELDS)
from selection_pipeline.web_read import create_app, ExportPolicy


async def invoke_asgi(app, method='GET', path='/api/v1/products', headers=None, body=b''):
    """Return (status, lowercase-header dict, bytes) using ASGI HTTP messages."""
    parsed = urlsplit(path)
    sent, consumed = [], False
    blocked = asyncio.Event()
    async def receive():
        nonlocal consumed
        if not consumed:
            consumed = True
            return {'type': 'http.request', 'body': body, 'more_body': False}
        await blocked.wait()
        return {'type': 'http.disconnect'}
    async def send(message):
        sent.append(message)
    scope = {'type': 'http', 'asgi': {'version': '3.0', 'spec_version': '2.3'},
             'http_version': '1.1', 'method': method, 'scheme': 'http',
             'path': parsed.path, 'raw_path': parsed.path.encode(),
             'query_string': parsed.query.encode(), 'root_path': '',
             'headers': [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()],
             'server': ('test', 80), 'client': ('127.0.0.1', 12345)}
    await app(scope, receive, send)
    start = next(m for m in sent if m['type'] == 'http.response.start')
    return (start['status'], {k.decode(): v.decode() for k, v in start['headers']},
            b''.join(m.get('body', b'') for m in sent if m['type'] == 'http.response.body'))


class Repository:
    def __init__(self):
        self.rows = (Product('1', 'o', 's', '<script>alert(1)</script>', 'jeans', 'ready', 1, '2026'),
                     Product('2', 'o', 's', '=HYPERLINK("evil")', 'shirts', 'blocked', 2, '2026'),
                     Product('3', 'other', 's', 'SECRET', 'jeans', 'ready', 1, '2026'))
    def selected(self, p, q=None):
        rows = [r for r in self.rows if (r.org_id, r.shop_id) in p.scopes]
        if q:
            rows = [r for r in rows if (not q.q or q.q in r.title or q.q == r.id)
                    and (not q.category or r.category == q.category)
                    and (not q.status or r.status == q.status)]
        return rows
    def list_products(self, p, q):
        rows = self.selected(p, q)
        return ProductPage(tuple(rows[(q.page-1)*q.page_size:q.page*q.page_size]), len(rows))
    def get_product(self, p, product_id):
        return next((r for r in self.selected(p) if r.id == product_id), None)
    def batch_progress(self, p, batch_id):
        return BatchProgress(batch_id, 2, 3, {'ready': 1, 'blocked': 1, 'unknown': 1})
    def export_products(self, p, q, limit):
        return tuple(self.selected(p, q)[:limit+1])


class WebReadTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repository()
        self.p = Principal('alice', frozenset({('o', 's')}), PUBLIC_FIELDS, True, frozenset({'batch'}))
        self.events, self.now = [], 1000
        def audit(event):
            self.events.append(event)
            return True
        self.app = create_app(self.repo, lambda request: self.p, audit=audit,
                              trusted_origin='http://test', clock=lambda: self.now)
    def request(self, method='GET', path='/api/v1/products', headers=None, body=b'', app=None):
        return asyncio.run(invoke_asgi(app or self.app, method, path, headers, body))
    def export(self, path='/api/v1/exports'):
        token = json.loads(self.request(path='/api/v1/csrf')[2])['csrf_token']
        return self.request('POST', path, {'origin': 'http://test', 'x-csrf-token': token})
    def test_default_deny_and_headers_not_identity(self):
        result = self.request(headers={'x-role':'admin','x-user':'alice'}, app=create_app(self.repo))
        self.assertEqual(result[0], 401)
    def test_read_filter_pagination_scope_and_detail(self):
        data = json.loads(self.request(path='/api/v1/products?page_size=1')[2])
        self.assertEqual((data['total'], len(data['items'])), (2, 1))
        data = json.loads(self.request(path='/api/v1/products?category=shirts')[2])
        self.assertEqual(data['items'][0]['id'], '2')
        self.assertEqual(self.request(path='/api/v1/products/3')[0], 404)
        self.assertEqual(self.request(path='/api/v1/products/1')[0], 200)
    def test_fields_default_denied(self):
        self.p = replace(self.p, fields=frozenset())
        self.assertEqual(json.loads(self.request()[2])['items'], [{}, {}])
        self.assertEqual(json.loads(self.request(path='/api/v1/products/1')[2]), {})
        self.assertEqual(self.export()[0], 403)
    def test_validation_and_batch(self):
        for query in ['page=0', 'page_size=101', 'sort=secret', 'q='+'x'*121, 'q=a&q=b', 'unknown=x']:
            self.assertEqual(self.request(path='/api/v1/products?'+query)[0], 422)
        self.assertEqual(self.request(path='/api/v1/products?batch_id=other')[0], 404)
        self.assertEqual(self.request(path='/api/v1/batches/other/progress')[0], 404)
        progress = json.loads(self.request(path='/api/v1/batches/batch/progress')[2])
        self.assertEqual(progress['states']['unknown'], 1)
        self.assertEqual(progress['basis'], 'frozen_batch_generations_v1')
    def test_html_escapes_and_security_headers(self):
        for path in ['/products','/products/1','/batches/batch/progress']:
            status, headers, body = self.request(path=path)
            self.assertEqual(status, 200)
            self.assertNotIn(b'<script>', body)
            self.assertIn('no-store', headers['cache-control'])
            self.assertEqual(headers['referrer-policy'], 'same-origin')
            self.assertIn("frame-ancestors 'none'", headers['content-security-policy'])
        self.assertIn(b'&lt;script&gt;', self.request(path='/products')[2])
    def test_export_csrf_origin_and_audit_required(self):
        self.assertEqual(self.request('POST', '/api/v1/exports')[0], 403)
        self.assertEqual(self.request('POST','/api/v1/exports',{'origin':'http://evil','x-csrf-token':'fake'})[0],403)
        app = create_app(self.repo, lambda request:self.p, trusted_origin='http://test')
        self.assertEqual(self.request('POST','/api/v1/exports',app=app)[0],403)
    def test_export_csv_audit_rate_ownership_expiry(self):
        status, _, body = self.export()
        self.assertEqual(status,201)
        url = json.loads(body)['download_url']
        status, headers, payload = self.request(path=url)
        self.assertEqual(status,200)
        self.assertIn(b"'=HYPERLINK",payload)
        self.assertNotIn(b'SECRET',payload)
        self.assertIn('attachment',headers['content-disposition'])
        self.assertEqual([e['action'] for e in self.events], ['export_created','export_downloaded'])
        self.assertEqual(self.export()[0],429)
        original = self.p
        self.p = replace(original, subject='bob')
        self.assertEqual(self.request(path=url)[0],404)
        self.p = original
        self.now += 121
        self.assertEqual(self.request(path=url)[0],404)
    def test_download_rechecks_all_authorizations(self):
        url = json.loads(self.export()[2])['download_url']
        original = self.p
        for p in [replace(original,can_export=False), replace(original,fields=frozenset({'id'})),
                  replace(original,scopes=frozenset({('other','s')})),
                  replace(original,batches=frozenset({'other'}))]:
            self.p=p
            self.assertEqual(self.request(path=url)[0],403)
        self.p = original
        self.assertEqual(self.request(path=url)[0],200)
    def test_expired_csrf_and_subject_binding(self):
        token = json.loads(self.request(path='/api/v1/csrf')[2])['csrf_token']
        headers = {'origin':'http://test','x-csrf-token':token}
        self.p = replace(self.p, subject='bob')
        self.assertEqual(self.request('POST','/api/v1/exports',headers)[0],403)
        self.p = replace(self.p, subject='alice')
        self.now += 121
        self.assertEqual(self.request('POST','/api/v1/exports',headers)[0],403)

    def test_download_audit_failure_and_artifact_capacity(self):
        accepting = [True]
        self.app = create_app(self.repo,lambda request:self.p,
                              audit=lambda event:accepting[0], trusted_origin='http://test',
                              export_policy=ExportPolicy(max_artifacts=1), clock=lambda:self.now)
        url = json.loads(self.export()[2])['download_url']
        accepting[0] = False
        self.assertEqual(self.request(path=url)[0],503)
        accepting[0] = True
        self.now += 11
        self.assertEqual(self.export()[0],429)
        self.now += 121
        self.assertEqual(self.export()[0],201)

    def test_concurrent_export_is_rejected_without_second_snapshot(self):
        import threading
        entered, release = threading.Event(), threading.Event()
        original = self.repo.export_products
        def paused(p,q,limit):
            entered.set()
            if not release.wait(5):
                raise RuntimeError('test timeout')
            return original(p,q,limit)
        self.repo.export_products = paused
        results = []
        worker = threading.Thread(target=lambda:results.append(self.export()[0]))
        worker.start()
        try:
            self.assertTrue(entered.wait(5))
            self.assertEqual(self.export()[0],429)
            self.assertEqual(self.request(path='/api/v1/exports/unknown')[0],429)
        finally:
            release.set()
            worker.join(5)
        self.assertEqual(results,[201])

    def test_denied_fields_cannot_be_inferred_by_filter_sort_progress(self):
        self.p = replace(self.p, fields=frozenset({'id'}))
        for query in ['q=secret','category=jeans','status=ready','sort=title','sort=updated_at']:
            self.assertEqual(self.request(path='/api/v1/products?'+query)[0],403)
        self.assertEqual(self.request(path='/api/v1/batches/batch/progress')[0],403)
        self.assertEqual(self.request()[0],200)

    def test_slow_empty_snapshot_and_audit_rejected(self):
        def slow_empty(p,q,limit):
            self.now += 11
            return ()
        self.repo.export_products = slow_empty
        self.assertEqual(self.export()[0],503)
        self.assertEqual(self.events,[])
        self.repo.export_products = lambda p,q,limit: ()
        def slow_audit(event):
            self.now += 11
            return True
        self.app = create_app(self.repo, lambda request:self.p,audit=slow_audit,
                              trusted_origin='http://test',clock=lambda:self.now)
        self.assertEqual(self.export()[0],503)

    def test_snapshot_attribution_and_html_export(self):
        token = json.loads(self.request(path='/api/v1/csrf')[2])['csrf_token']
        result = self.request('POST','/api/v1/exports',
                              {'origin':'http://test','content-type':'application/x-www-form-urlencoded'},
                              ('csrf_token='+token).encode())
        self.assertEqual(result[0],201)
        self.assertIn(b'Download CSV',result[2])
        self.assertEqual(self.events[0]['snapshot_generations'], [('o','s','1',1),('o','s','2',2)])

    def test_row_byte_bounds_audit_failure_and_error_redaction(self):
        for policy in [ExportPolicy(max_rows=1),ExportPolicy(max_bytes=10)]:
            self.app = create_app(self.repo,lambda request:self.p,audit=lambda e:True,
                                  trusted_origin='http://test',export_policy=policy)
            self.assertEqual(self.export()[0],413)
        self.app = create_app(self.repo,lambda request:self.p,audit=lambda e:False,trusted_origin='http://test')
        self.assertEqual(self.export()[0],503)
        def fail(p,q):
            raise RuntimeError('password=SECRET')
        self.repo.list_products=fail
        status,_,body=self.request()
        self.assertEqual(status,503)
        self.assertNotIn(b'SECRET',body)


if __name__ == '__main__':
    unittest.main()
