"""Real loopback HTTP acceptance, synthetic fixtures, no PG claim."""
import http.client
import json
import threading
import unittest

from selection_pipeline.query_contracts import Principal, PUBLIC_FIELDS
from selection_pipeline.read_demo import DemoRepository
from selection_pipeline.web_read import create_app
from tools.read_web_demo import make_server


class RealHTTPTests(unittest.TestCase):
    def setUp(self):
        self.users = {
            'exporter': Principal('alice', frozenset({('demo-org', 'demo-shop')}), PUBLIC_FIELDS,
                                  True, frozenset({'demo-batch'})),
            'viewer': Principal('bob', frozenset({('demo-org', 'demo-shop')}), frozenset({'id'}),
                                False, frozenset({'demo-batch'})),
            'outsider': Principal('eve', frozenset({('other-org', 'other-shop')}), PUBLIC_FIELDS,
                                  True, frozenset({'other-batch'})),
        }
        self.events = []
        def audit(event):
            self.events.append(event)
            return True
        # Synthetic bearer mapping belongs to the test, never application defaults.
        def auth(request):
            return self.users.get(request.headers.get('authorization', ''))
        self.server = make_server(None)
        self.origin = 'http://127.0.0.1:' + str(self.server.server_port)
        app = create_app(DemoRepository(), auth, audit=audit, trusted_origin=self.origin)
        # Handler captures application; recreate on same assigned port before serving.
        port = self.server.server_port
        self.server.server_close()
        self.server = make_server(app, port)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(5)

    def request(self, path, user='exporter', method='GET', extra=None):
        conn = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=10)
        headers = {'Authorization': user}
        headers.update(extra or {})
        conn.request(method, path, headers=headers)
        response = conn.getresponse()
        result = response.status, dict(response.getheaders()), response.read()
        conn.close()
        return result

    def test_http_authorization_pagination_and_xss(self):
        self.assertIn(self.request('/api/v1/products', 'unknown')[0], (401, 403))
        status, headers, body = self.request('/products')
        self.assertEqual(status, 200)
        self.assertNotIn(b'<script>alert(1)</script>', body)
        self.assertIn(b'&lt;script&gt;', body)
        self.assertIn('no-store', headers.get('cache-control', ''))
        first = self.request('/api/v1/products?page_size=2&page=1')
        second = self.request('/api/v1/products?page_size=2&page=2')
        self.assertEqual(first[0], 200)
        self.assertNotEqual(first[2], second[2])
        self.assertEqual(self.request('/api/v1/products/private')[0], 404)
        self.assertEqual(self.request('/api/v1/products/1', 'outsider')[0], 404)
        visible = self.request('/api/v1/products/1', 'viewer')[2]
        self.assertNotIn(b'title', visible)
        self.assertIn(self.request('/api/v1/products?page_size=101')[0], (400, 422))
        self.assertIn(self.request('/api/v1/products?sort=source_json')[0], (400, 422))
        progress = self.request('/api/v1/batches/demo-batch/progress')
        self.assertEqual(progress[0], 200)
        self.assertIn(b'unknown', progress[2])
        self.assertEqual(self.request('/api/v1/batches/demo-batch/progress', 'outsider')[0], 404)

    def test_http_export_csrf_formula_revocation(self):
        self.assertIn(self.request('/api/v1/exports', method='POST')[0], (400, 403))
        token = json.loads(self.request('/api/v1/csrf')[2])['csrf_token']
        headers = {'Origin': self.origin, 'X-CSRF-Token': token}
        result = self.request('/api/v1/exports', method='POST', extra=headers)
        self.assertEqual(result[0], 201, result[2])
        url = json.loads(result[2])['download_url']
        download = self.request(url)
        self.assertEqual(download[0], 200)
        self.assertIn(b"'=SUM(1,2)", download[2])
        self.assertNotIn(b'Hidden', download[2])
        self.assertIn(self.request(url, 'viewer')[0], (403, 404))
        self.users['exporter'] = Principal('alice')
        self.assertIn(self.request(url)[0], (403, 404))
        self.assertTrue(self.events)


if __name__ == '__main__':
    unittest.main()
