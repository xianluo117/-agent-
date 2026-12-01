"""Raw synthetic loopback evidence, executed by the existing isolation guard runner."""
import hashlib
import http.client
import json
import os
from pathlib import Path
import socket
import unittest

import test_read_http as fixture

REPORT = Path(__file__).resolve().parent / 'http'


class SyntheticHTTPAcceptance(unittest.TestCase):
    def setUp(self):
        REPORT.mkdir(exist_ok=True)
        self.fixture = fixture.RealHTTPTests()
        self.fixture.setUp()
        self.port = self.fixture.server.server_port
        self.results = []
        (REPORT / 'lifecycle-start.json').write_text(json.dumps({
            'pid': os.getpid(), 'address': self.fixture.server.server_address,
            'origin': self.fixture.origin, 'fixture': 'DemoRepository',
            'guard': 'tools/run_isolated_tests.py', 'postgresql': 'denied by runner',
        }, indent=2) + '\n', encoding='ascii')

    def request(self, label, path, user='exporter', method='GET', extra=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.port, timeout=10)
        headers = {'Authorization': user, **(extra or {})}
        (REPORT / (label + '.request.json')).write_text(json.dumps({
            'method': method, 'path': path, 'headers': headers,
        }, indent=2) + '\n', encoding='ascii')
        try:
            connection.request(method, path, headers=headers)
            response = connection.getresponse()
            status = response.status
            response_headers = response.getheaders()
            body = response.read()
            (REPORT / (label + '.body')).write_bytes(body)
            (REPORT / (label + '.headers.txt')).write_text(
                'HTTP/1.1 ' + str(status) + ' ' + response.reason + '\n' +
                ''.join(key + ': ' + value + '\n' for key, value in response_headers), encoding='utf-8')
            self.results.append({'label': label, 'status': status, 'bytes': len(body),
                                 'sha256': hashlib.sha256(body).hexdigest()})
            return status, dict(response_headers), body
        finally:
            connection.close()

    def test_synthetic_http_flow(self):
        self.assertIn(self.request('unauthorized', '/api/v1/products', user='unknown')[0], (401, 403))
        for label, path in [('homepage', '/'), ('list', '/products'), ('detail', '/products/1')]:
            status, headers, body = self.request(label, path)
            self.assertEqual(status, 200)
            self.assertIn('text/html', headers.get('content-type', ''))
            self.assertIn('no-store', headers.get('cache-control', ''))
            self.assertTrue(body)
            self.assertNotIn(b'<script>alert(1)</script>', body)
        status, _, body = self.request('api-list', '/api/v1/products')
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body))
        self.assertIn(self.request('csrf-denied', '/api/v1/exports', method='POST')[0], (400, 403))
        status, _, body = self.request('csrf', '/api/v1/csrf')
        self.assertEqual(status, 200)
        headers = {'Origin': self.fixture.origin, 'X-CSRF-Token': json.loads(body)['csrf_token']}
        status, _, body = self.request('export-create', '/api/v1/exports', method='POST', extra=headers)
        self.assertEqual(status, 201)
        url = json.loads(body)['download_url']
        status, response_headers, body = self.request('export-download', url)
        self.assertEqual(status, 200)
        self.assertIn('text/csv', response_headers.get('content-type', ''))
        self.assertIn(b"'=SUM(1,2)", body)
        self.assertNotIn(b'Hidden', body)
        self.assertIn(self.request('export-viewer-denied', url, user='viewer')[0], (403, 404))
        self.assertEqual(self.request('outsider-detail-denied', '/api/v1/products/1', user='outsider')[0], 404)
        self.assertTrue(self.fixture.events)
        (REPORT / 'audit-events.txt').write_text(repr(self.fixture.events) + '\n', encoding='utf-8')

    def tearDown(self):
        try:
            self.fixture.tearDown()
        finally:
            with socket.socket() as probe:
                probe.settimeout(2)
                closed = probe.connect_ex(('127.0.0.1', self.port)) != 0
            thread_stopped = not self.fixture.thread.is_alive()
            workers = self.fixture.server.lingering_workers
            (REPORT / 'results.json').write_text(json.dumps(self.results, indent=2) + '\n', encoding='ascii')
            (REPORT / 'lifecycle-end.json').write_text(json.dumps({
                'pid': os.getpid(), 'thread_stopped': thread_stopped,
                'listener_closed': closed, 'lingering_workers': workers,
            }, indent=2) + '\n', encoding='ascii')
            self.assertTrue(thread_stopped)
            self.assertTrue(closed)
            self.assertEqual(workers, 0)
