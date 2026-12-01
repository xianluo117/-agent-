"""首批离线预检及独立任务快照；不执行网络、颜色识别、生图或商品提交。"""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import asdict
import json
from pathlib import Path
import sqlite3

from .delivery_manifest import _assemble, _retained_sku_price, read_snapshot
from .image_delivery import DeliveryStore, digest, encoded, now, read_candidates
from .rules import build_lookup, filter_warm_variants, retained_lookup, color_size_consistency


def prepare(source_db, snapshot_db, smoke_db, prompt_dir, output_dir, shop_id, limit=200, template_http_status=None):
    output = Path(output_dir)
    if not output.parent.is_dir() or output.exists() or not 1 <= limit <= 200:
        raise ValueError('输出目录须不存在、父目录已存在，首批最多200商品')
    snapshot_id, rows, tasks = read_snapshot(snapshot_db)
    current = {p['source_platform'] + ':' + p['product_id']: p for p in read_candidates(source_db)}
    grouped = defaultdict(list)
    for task in tasks:
        grouped[task['payload']['product_key']].append(task)
    with sqlite3.connect(Path(smoke_db).resolve().as_uri() + '?mode=ro', uri=True) as db:
        db.row_factory = sqlite3.Row
        smoke = dict(db.execute("SELECT * FROM image_tasks WHERE generation_status='generated' AND upload_status='uploaded'").fetchone())
    smoke_payload = json.loads(smoke['payload_json'])
    provenance = smoke_payload['smoke_provenance']
    prompts = {
        1: (Path(prompt_dir) / '下装.txt').read_text(encoding='utf-8-sig'),
        2: (Path(prompt_dir) / '2.txt').read_text(encoding='utf-8-sig').replace('{产品类型}', '下装'),
    }
    if (digest(prompts[1]) != smoke_payload['prompt']['version']
            or digest(prompts[2]) != provenance['unused_slot23_prompt_version']):
        raise ValueError('提示词与已验收单图来源不一致')
    selected, skipped, audit = [], [], Counter()
    for row in rows:
        frozen = row['frozen']
        product = current.get(row['product_key'])
        reasons = []
        if product is None or any(product[k] != frozen[k] for k in ('generation', 'spec', 'source')):
            reasons.append('current_candidate_snapshot_mismatch')
        spec = (frozen.get('spec') or {}).get('data') or {}
        lookup = build_lookup(spec)
        filtering = filter_warm_variants(lookup)
        sizes = color_size_consistency(retained_lookup(lookup, filtering['retained_sku_ids']))
        if lookup['problems'] or filtering != spec.get('variant_filter') or sizes != spec.get('color_size_consistency'):
            reasons.append('actual_spec_rule_evidence_mismatch')
        else:
            audit['actual_spec_evidence_verified'] += 1
        _, price_issue, _ = _retained_sku_price(spec)
        if price_issue:
            reasons.append(price_issue)
        if any(t['payload'].get('blocked_data') for t in grouped[row['product_key']]):
            reasons.append('source_color_images_or_data_blocked')
        if reasons:
            skipped.append({'source_product_key': row['product_key'], 'reasons': sorted(set(reasons))})
        elif len(selected) < limit:
            selected.append(row)
    if smoke_payload['product_key'] not in {r['product_key'] for r in selected}:
        raise ValueError('首批未包含既有成功slot1，须显式核对复用范围')
    source_smoke = next(t for t in tasks if t['id'] == provenance['source_task_id'])
    if digest(source_smoke['payload']) != provenance['source_payload_digest']:
        raise ValueError('成功slot1原始冻结来源已变化')
    if not Path(smoke['artifact']).is_file() or json.loads(smoke['upload_receipt']).get('remote_id') is None:
        raise ValueError('成功slot1缺少本地产物或图床回执')
    output.mkdir()
    state = DeliveryStore(output / 'image-state.sqlite3')
    entries, classes, count_colors = [], Counter(), 0
    new_snapshot = digest({'source_snapshot': snapshot_id, 'keys': [r['product_key'] for r in selected], 'shop_id': shop_id, 'prompts': prompts})
    reused = 0
    try:
        with state.db:
            state.db.execute('INSERT INTO image_snapshots VALUES(?,?,?)', (new_snapshot, str(Path(source_db).resolve()), now()))
            for row in selected:
                key = row['product_key']
                classes[row['class']] += 1
                state.db.execute('INSERT INTO image_products VALUES(?,?,?,?,?)', (new_snapshot, key, row['class'], 1, encoded(row['frozen'])))
                updated = []
                by_color = defaultdict(dict)
                for t in grouped[key]:
                    by_color[encoded(t['payload']['color']['color_option_id'])][t['payload']['slot']] = t
                count_colors += len(by_color)
                for color_tasks in by_color.values():
                    ids = {}
                    for slot in (1, 2, 3):
                        old = color_tasks[slot]
                        if old['id'] == provenance['source_task_id']:
                            ids[slot] = smoke['id']
                        else:
                            ids[slot] = digest(['batch-preflight-v1', old['id'], digest(prompts[1 if slot == 1 else 2])])
                    for slot in (1, 2, 3):
                        old = color_tasks[slot]
                        payload = deepcopy(old['payload'])
                        payload.update(provider=smoke_payload['provider'], blocked_config=[], prompt={'text': prompts[1 if slot == 1 else 2], 'version': digest(prompts[1 if slot == 1 else 2])}, depends_on=ids[1] if slot > 1 else None)
                        if ids[slot] == smoke['id']:
                            if any(payload[k] != smoke_payload[k] for k in ('product_key', 'generation', 'color', 'original_images', 'sku_ids', 'normalized_sizes', 'prompt')):
                                raise ValueError('复用slot1业务证据不一致')
                            payload = smoke_payload
                            state.db.execute('INSERT INTO image_tasks VALUES(?,?,?,?,?,?,?,?)', (smoke['id'], encoded(payload), smoke['generation_status'], smoke['upload_status'], smoke['remote_receipt'], smoke['artifact'], smoke['upload_receipt'], now()))
                            reused += 1
                        else:
                            state.db.execute('INSERT INTO image_tasks(id,payload_json,generation_status,updated_at) VALUES(?,?,?,?)', (ids[slot], encoded(payload), 'planned', now()))
                        updated.append({'id': ids[slot], 'payload': payload, 'generation_status': 'generated' if ids[slot] == smoke['id'] else 'planned'})
                entry, reasons, context = _assemble({**row, 'snapshot_id': new_snapshot}, {(key, row['frozen']['generation']): updated}, shop_id)
                if reasons:
                    raise ValueError('首批静态清单校验失败：' + ','.join(reasons))
                entry['selection'] = asdict(entry['selection'])
                entry['template_context'] = context.as_payload()
                entries.append(entry)
    finally:
        state.close()
    plan = {'execution': 'offline_preflight_only',
            'state': 'blocked_template_http_' + str(template_http_status) if template_http_status is not None else 'template_not_checked', 'shop_id': shop_id,
            'template_check': {'method': 'GET', 'reported_http_status': template_http_status, 'matched': False},
            'source_snapshot_id': snapshot_id, 'snapshot_id': new_snapshot,
            'candidate_count': len(current), 'spec_evidence_audit': dict(audit), 'logical_batch_size': limit,
            'products': len(entries), 'classes': dict(classes), 'source_colors': count_colors,
            'total_image_slots': count_colors * 3, 'reused_generated_uploaded': reused,
            'new_generation_calls': count_colors * 3 - reused, 'new_upload_calls': count_colors * 3 - reused,
            'color_mapping_calls': len(entries), 'template_group_api_max': 100,
            'downstream_batch_count': None, 'quality_gate': '尚未验收单图细节；图床放大不代表原生细节质量',
            'skipped': skipped, 'entries': entries}
    (output / 'preflight-plan.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding='utf-8')
    return {k: v for k, v in plan.items() if k not in ('entries', 'skipped')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-db', required=True)
    parser.add_argument('--snapshot-db', required=True)
    parser.add_argument('--smoke-db', required=True)
    parser.add_argument('--prompt-dir', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--shop-id', required=True)
    parser.add_argument('--limit', type=int, default=200)
    parser.add_argument('--template-http-status', type=int, help='调用者已实际GET取得的状态；本模块不访问网络')
    args = parser.parse_args()
    print(json.dumps(prepare(**vars(args)), ensure_ascii=False))


if __name__ == '__main__':
    main()
