import copy
import unittest
import tempfile
import json
from pathlib import Path
from tools.check_number_snapshot import compare, fingerprint, main
from selection_pipeline.pg_product_number import COLUMNS

class NumberSnapshotTests(unittest.TestCase):
    def test_exact_raw_fields_reorder_and_changed_number(self):
        a=[dict(zip(COLUMNS,['id','old','leaf','prefix','28.00','frozen-number','old timestamp','old date']))]
        self.assertTrue(compare(a,copy.deepcopy(a))['equal'])
        for column in COLUMNS:
            b=copy.deepcopy(a);b[0][column]+=' '
            self.assertFalse(compare(a,b)['equal'])
        self.assertFalse(compare(a,a)['database_validated'])
    def test_reorder_and_cli_errors(self):
        a=[{key:key for key in COLUMNS},{key:key+'2' for key in COLUMNS}]
        self.assertTrue(compare(a,list(reversed(a)))['equal'])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'in.json';out=Path(d)/'out.json'
            p.write_text(json.dumps(a),encoding='utf-8')
            args=['--source',str(p),'--target',str(p),'--output',str(out)]
            self.assertEqual(main(args),0);self.assertEqual(main(args),2)
            p.write_text('[{"source_key":"a","source_key":"b"}]',encoding='utf-8')
            self.assertEqual(main(args),2)
            p.write_bytes(b' '* (8*1024*1024+1));self.assertEqual(main(args),2)

    def test_duplicate_and_missing_field_rejected(self):
        row={key:key for key in COLUMNS}
        with self.assertRaises(ValueError):fingerprint([row,row])
        del row['assigned_at']
        with self.assertRaises(ValueError):fingerprint([row])
