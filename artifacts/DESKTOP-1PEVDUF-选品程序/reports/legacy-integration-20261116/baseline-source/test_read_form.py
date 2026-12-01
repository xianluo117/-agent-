"""Form protocol regressions supplement, not replace real browser acceptance."""
import asyncio, csv, io, json, re, unittest
from urllib.parse import urlencode
from selection_pipeline.query_contracts import Principal, PUBLIC_FIELDS
from selection_pipeline.read_demo import DemoRepository
from selection_pipeline.web_read import create_app
from test_web_read import invoke_asgi

class FormExportTests(unittest.TestCase):
    def test_form_download_and_fail_closed(self):
        principal=Principal('owner',frozenset({('demo-org','demo-shop')}),PUBLIC_FIELDS,True,frozenset({'demo-batch'}))
        current=[principal]
        app=create_app(DemoRepository(),lambda request:current[0],audit=lambda e:True,trusted_origin='http://test')
        def req(method,path,headers=None,body=b''):
            return asyncio.run(invoke_asgi(app,method,path,headers,body))
        page=req('GET','/products?category=shirts&page_size=2')
        self.assertEqual(page[1]['referrer-policy'],'same-origin')
        token=re.search(rb'name="csrf_token" value="([^"]+)"',page[2]).group(1).decode()
        body=urlencode({'csrf_token':token}).encode()
        for origin in ('http://evil','null',''):
            self.assertEqual(req('POST','/api/v1/exports',{'origin':origin,'content-type':'application/x-www-form-urlencoded'},body)[0],403)
        for invalid in (b'',b'csrf_token=forged',body+b'&'+body,b'x'*4097):
            rejected=req('POST','/api/v1/exports',{'origin':'http://test','content-type':'application/x-www-form-urlencoded'},invalid)
            self.assertIn(rejected[0],(403,413))
        result=req('POST','/api/v1/exports?category=shirts&page_size=2',{'origin':'http://test','content-type':'application/x-www-form-urlencoded'},body)
        self.assertEqual(result[0],201)
        url=re.search(rb'href="(/api/v1/exports/[^\"]+)"',result[2]).group(1).decode()
        downloaded=req('GET',url); self.assertEqual(downloaded[0],200)
        rows=list(csv.DictReader(io.StringIO(downloaded[2].decode())))
        self.assertEqual(len(rows),15); self.assertEqual(set(rows[0]),PUBLIC_FIELDS)
        self.assertEqual(next(r['title'] for r in rows if r['id']=='2'),"'=SUM(1,2)")
        current[0]=None
        self.assertEqual(req('GET',url)[0],401)
        self.assertEqual(req('POST','/api/v1/exports',{'origin':'http://test','content-type':'application/x-www-form-urlencoded'},body)[0],401)
        current[0]=Principal('viewer',principal.scopes,frozenset({'id'}),False,principal.batches)
        self.assertEqual(req('GET',url)[0],403)
        current[0]=Principal('other',principal.scopes,PUBLIC_FIELDS,True,principal.batches)
        self.assertEqual(req('GET',url)[0],404)
