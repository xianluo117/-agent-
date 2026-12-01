"""Offline ASGI regressions for permission-aware frontend redesign.

No HTTP listener, database, browser, or external request is used here.
"""
import asyncio
from dataclasses import replace
from html.parser import HTMLParser
import json
import unittest

from selection_pipeline.query_contracts import Principal, PUBLIC_FIELDS
from selection_pipeline.web_read import create_app
from test_web_read import Repository, invoke_asgi


class _Document(HTMLParser):
    def __init__(self, body):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.feed(body.decode('utf-8'))

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

    def attrs(self, tag):
        return [attrs for name, attrs in self.elements if name == tag]


class FrontendRedesignTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repository()
        self.principal = Principal('alice', frozenset({('o', 's')}), PUBLIC_FIELDS,
                                   True, frozenset({'batch'}))
        self.app = self.make_app()

    def make_app(self, **kwargs):
        return create_app(self.repo, lambda request: self.principal,
                          audit=lambda event: True, trusted_origin='http://test', **kwargs)

    def request(self, path='/products', headers=None, app=None):
        return asyncio.run(invoke_asgi(app or self.app, 'GET', path, headers))

    def test_viewer_has_no_unauthorized_controls(self):
        self.principal = replace(self.principal, fields=frozenset({'id'}), can_export=False)
        status, _, body = self.request('/products?batch_id=batch')
        self.assertEqual(status, 200)
        doc = _Document(body)
        names = {attrs.get('name') for tag, attrs in doc.elements
                 if tag in ('input', 'select', 'textarea')}
        self.assertTrue({'q', 'category', 'status', 'csrf_token'}.isdisjoint(names))
        options = {attrs.get('value') for attrs in doc.attrs('option')}
        self.assertTrue({'title', 'updated_at'}.isdisjoint(options))
        self.assertFalse(any('/progress' in attrs.get('href', '') for attrs in doc.attrs('a')))
        self.assertFalse(any('/exports' in attrs.get('action', '') for attrs in doc.attrs('form')))
        self.assertFalse(any('/exports' in attrs.get('href', '') for attrs in doc.attrs('a')))

    def test_pages_have_language_skip_link_and_explicit_button_types(self):
        for path in ('/products', '/products/1', '/batches/batch/progress'):
            with self.subTest(path=path):
                status, headers, body = self.request(path)
                self.assertEqual(status, 200)
                self.assertIn('text/html', headers['content-type'])
                doc = _Document(body)
                self.assertEqual(doc.attrs('html')[0].get('lang'), 'zh-CN')
                self.assertTrue(any(attrs.get('href') == '#main' for attrs in doc.attrs('a')))
                self.assertTrue(any(attrs.get('id') == 'main' for attrs in doc.attrs('main')))
                for attrs in doc.attrs('button'):
                    self.assertIn(attrs.get('type'), ('submit', 'button', 'reset'))
                self.assertFalse(any('style' in attrs for _, attrs in doc.elements))
                self.assertEqual(doc.attrs('style'), [])
                self.assertNotIn("'unsafe-inline'", headers['content-security-policy'])

    def test_stylesheet_is_same_origin_and_served_as_css(self):
        _, _, body = self.request()
        styles = [attrs for attrs in _Document(body).attrs('link')
                  if attrs.get('rel') == 'stylesheet']
        self.assertTrue(styles)
        for attrs in styles:
            href = attrs['href']
            self.assertTrue(href.startswith('/') and not href.startswith('//'))
            status, headers, css = self.request(href)
            self.assertEqual(status, 200)
            self.assertIn('text/css', headers['content-type'])
            self.assertTrue(css.strip())
            self.assertEqual(headers.get('x-content-type-options'), 'nosniff')

    def test_empty_state_has_no_spurious_product_detail_links(self):
        status, _, body = self.request('/products?category=does-not-exist')
        self.assertEqual(status, 200)
        self.assertIn('没有匹配', body.decode('utf-8'))
        self.assertFalse(any(attrs.get('href', '').startswith('/products/')
                             for attrs in _Document(body).attrs('a')))

    def test_html_errors_are_documents_while_api_errors_remain_json(self):
        cases = [('/products?page=0', '/api/v1/products?page=0', 422),
                 ('/products/missing', '/api/v1/products/missing', 404)]
        for html_path, api_path, expected in cases:
            with self.subTest(status=expected):
                status, headers, body = self.request(html_path, {'accept': 'text/html'})
                self.assertEqual(status, expected)
                self.assertIn('text/html', headers['content-type'])
                self.assertTrue(_Document(body).attrs('main'))
                status, headers, body = self.request(api_path, {'accept': 'text/html'})
                self.assertEqual(status, expected)
                self.assertIn('application/json', headers['content-type'])
                self.assertIn('detail', json.loads(body))
        self.principal = None
        status, headers, body = self.request('/products', {'accept': 'text/html'})
        self.assertEqual(status, 401)
        self.assertIn('text/html', headers['content-type'])
        self.assertTrue(_Document(body).attrs('main'))
        status, headers, body = self.request('/api/v1/products')
        self.assertEqual(status, 401)
        self.assertIn('application/json', headers['content-type'])
        self.assertEqual(json.loads(body), {'detail': 'authentication required'})

    def test_html_unavailable_error_does_not_disclose_exception(self):
        def fail(principal, query):
            raise RuntimeError('password=FRONTEND_SECRET')
        self.repo.list_products = fail
        status, headers, body = self.request('/products', {'accept': 'text/html'})
        self.assertEqual(status, 503)
        self.assertIn('text/html', headers['content-type'])
        self.assertTrue(_Document(body).attrs('main'))
        self.assertNotIn(b'FRONTEND_SECRET', body)
        status, headers, body = self.request('/api/v1/products')
        self.assertEqual(status, 503)
        self.assertIn('application/json', headers['content-type'])
        self.assertEqual(json.loads(body), {'detail': 'request unavailable'})

    def test_detail_does_not_imply_unauthorized_status(self):
        self.principal = replace(self.principal, fields=frozenset({'id'}), can_export=False)
        status, _, body = self.request('/products/1')
        self.assertEqual(status, 200)
        text = body.decode('utf-8')
        self.assertNotIn('当前状态', text)
        self.assertNotIn('ready', text)
        self.assertNotIn('SECRET', text)

    def test_synthetic_marker_requires_explicit_opt_in(self):
        status, _, body = self.request()
        self.assertEqual(status, 200)
        self.assertNotIn('合成', body.decode('utf-8'))
        status, _, body = self.request(app=self.make_app(synthetic=True))
        self.assertEqual(status, 200)
        self.assertIn('合成', body.decode('utf-8'))


if __name__ == '__main__':
    unittest.main()
