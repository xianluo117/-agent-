import copy
import json
from pathlib import Path
import tempfile
import unittest
from selection_pipeline.migration_audit import LEGACY_TABLES, make_manifest, compare_snapshots, verify_rollback
from tools.verify_migration_snapshot import main, load


def fixture():
    tables=[]
    for name in LEGACY_TABLES:
        tables.append({'instance':'synthetic-main','table':name,'columns':['id','generation','state','body'],
                       'primary_key':['id'],'rows':[{'id':'x','generation':1,'state':'unknown',
                                                   'body':' {"paid":true, "id":"frozen"} '}]})
    return {'version':1,'inventory':[{'instance':t['instance'],'table':t['table']} for t in tables],'tables':tables}

class MigrationAuditTests(unittest.TestCase):
    def test_all_26_exact_and_order_independent(self):
        a=fixture(); b=copy.deepcopy(a); b['tables'].reverse(); b['inventory'].reverse()
        self.assertEqual(len(LEGACY_TABLES),26)
        self.assertTrue(compare_snapshots(a,b)['equal'])
        self.assertEqual(make_manifest(a)['sha256'],make_manifest(b)['sha256'])
    def test_every_table_payload_or_unknown_change_fails(self):
        for i in range(26):
            with self.subTest(table=LEGACY_TABLES[i]):
                a=fixture();b=copy.deepcopy(a);b['tables'][i]['rows'][0]['state']='succeeded'
                result=compare_snapshots(a,b)
                self.assertFalse(result['equal']);self.assertEqual(result['differences'][0]['kind'],'changed')
                self.assertNotIn('paid',json.dumps(result))
    def test_frozen_body_whitespace_not_normalized(self):
        a=fixture();b=copy.deepcopy(a);b['tables'][0]['rows'][0]['body']=b['tables'][0]['rows'][0]['body'].strip()
        self.assertFalse(compare_snapshots(a,b)['equal'])
    def test_same_count_different_ids_and_types_detected(self):
        a=fixture();b=copy.deepcopy(a);b['tables'][0]['rows'][0]['id']='y'
        self.assertEqual({d['kind'] for d in compare_snapshots(a,b)['differences']},{'missing','extra'})
        b=copy.deepcopy(a);b['tables'][0]['rows'][0]['generation']='1'
        self.assertFalse(compare_snapshots(a,b)['equal'])
    def test_instance_inventory_and_empty_table_preserved(self):
        a=fixture();b=copy.deepcopy(a);b['tables'][0]['rows']=[]
        self.assertFalse(compare_snapshots(a,b)['equal'])
        b['tables'].pop()
        with self.assertRaises(ValueError):make_manifest(b)
        b=fixture();b['tables'][0]['instance']='other'
        with self.assertRaises(ValueError):make_manifest(b)
    def test_duplicates_missing_column_floats_rejected(self):
        for kind in ('duplicate','column','float'):
            a=fixture()
            if kind=='duplicate':a['tables'][0]['rows']*=2
            elif kind=='column':del a['tables'][0]['rows'][0]['body']
            else:a['tables'][0]['rows'][0]['generation']=1.0
            with self.assertRaises(ValueError):make_manifest(a)
    def test_rollback_never_authorizes_production_and_detects_lost_delta(self):
        a=fixture();b=copy.deepcopy(a)
        self.assertTrue(verify_rollback(a,b,a)['safe_frozen_rehearsal'])
        self.assertFalse(verify_rollback(a,b,a)['production_rollback_authorized'])
        b['tables'][0]['rows'][0]['generation']=2
        self.assertFalse(verify_rollback(a,b,a)['safe_frozen_rehearsal'])
    def test_inventory_version_multinstance_and_compound_keys(self):
        a=fixture()
        for version in (True,1.0):
            b=copy.deepcopy(a);b['version']=version
            with self.assertRaises(ValueError):make_manifest(b)
        b=copy.deepcopy(a);b['inventory'].pop();b['tables'].pop()
        with self.assertRaises(ValueError):make_manifest(b)
        extra=copy.deepcopy(a['tables'][0]);extra['instance']='second';extra['primary_key']=['id','generation']
        a['tables'].append(extra);a['inventory'].append({'instance':'second','table':extra['table']})
        self.assertTrue(compare_snapshots(a,copy.deepcopy(a))['equal'])
        b=copy.deepcopy(a);b['tables'][-1]['rows']*=2
        with self.assertRaises(ValueError):make_manifest(b)
        b=copy.deepcopy(a);b['tables'][0]['primary_key']=['id','generation']
        self.assertIn('schema_mismatch',{d['kind'] for d in compare_snapshots(a,b)['differences']})
        b=copy.deepcopy(a);b['tables'][0]['rows'][0]['body']={'$bytes_hex':'00ff'}
        self.assertFalse(compare_snapshots(a,b)['equal'])
    def test_cli_preserves_inputs_refuses_output_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a.json';o=Path(d)/'report.json';a.write_text(json.dumps(fixture()),encoding='utf-8')
            before=a.read_bytes();args=['--source',str(a),'--target',str(a),'--restored',str(a),'--output',str(o)]
            self.assertEqual(main(args),0);self.assertEqual(main(args),2);self.assertEqual(a.read_bytes(),before)
            a.write_text('{"version":1,"version":2}',encoding='utf-8')
            with self.assertRaises(ValueError):load(a)
