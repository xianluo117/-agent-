"""从已有图片快照只读组装内存交付清单；不重冻、不执行图片或商品POST。"""

import argparse
import asyncio
from collections import Counter, defaultdict
from contextlib import closing
from copy import deepcopy
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import sqlite3
from dataclasses import asdict

from .autoexcel import AutoexcelClient, AutoexcelSettings, ProductContext, Selection, model_selector


def read_snapshot(path, snapshot_id=None):
    uri = Path(path).resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA query_only=ON')
        db.execute('BEGIN')
        names = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if names != {'image_snapshots', 'image_products', 'image_tasks'}:
            raise ValueError('需要独立图片状态快照库')
        ids = [r[0] for r in db.execute('SELECT id FROM image_snapshots ORDER BY id')]
        if snapshot_id is None:
            if len(ids) != 1:
                raise ValueError('多个快照必须显式指定snapshot_id')
            snapshot_id = ids[0]
        if snapshot_id not in ids:
            raise ValueError('快照不存在')
        products = [dict(r) for r in db.execute('SELECT * FROM image_products WHERE snapshot_id=? ORDER BY product_key', (snapshot_id,))]
        tasks = []
        for row in db.execute('SELECT id,payload_json,generation_status FROM image_tasks ORDER BY id'):
            task = dict(row)
            task['payload'] = json.loads(task.pop('payload_json'))
            if not task['payload'].get('retry_attempt'):
                tasks.append(task)
        for product in products:
            product['frozen'] = json.loads(product.pop('frozen_json'))
    return snapshot_id, products, tasks


def read_palette(path):
    """只读真实每行一色字典或注入JSON数组，不导入参考工程或猜测颜色。"""
    source = Path(path)
    text = source.read_text(encoding='utf-8-sig')
    value = json.loads(text) if source.suffix.lower() == '.json' else [line.strip() for line in text.splitlines() if line.strip()]
    if not isinstance(value, list) or not value or any(not isinstance(v, str) or not v.strip() for v in value):
        raise ValueError('标准色字典须为非空字符串数组')
    if len(set(value)) != len(value):
        raise ValueError('标准色字典存在重复项')
    return tuple(value)


def _single_text(records, keys):
    values = {str(record[key]).strip() for record in records if isinstance(record, dict)
              for key in keys if isinstance(record.get(key), (str, int)) and not isinstance(record.get(key), bool)
              and str(record[key]).strip()}
    return next(iter(values)) if len(values) == 1 else None


def _price(records):
    # 仅明确单值原采购价；通用price、区间价、阶梯价、零售价均不推断含义。
    values = []
    for record in records:
        if not isinstance(record, dict):
            continue
        for key in ('originalPrice', 'original_price', 'purchase_price', '采购价'):
            if key not in record:
                continue
            value = record[key]
            if isinstance(value, bool) or not re.fullmatch(r'\d+(?:\.\d{1,6})?', str(value)):
                return None
            try:
                number = Decimal(str(value))
                if not number.is_finite() or number <= 0:
                    return None
            except InvalidOperation:
                return None
            values.append(number)
    if not values or len(set(values)) != 1:
        return None
    return format(values[0], 'f')


def _source_spu(source, records, product_key):
    supplier_keys = ('spu', 'article_number', '货号')
    spu = _single_text(records, supplier_keys)
    if spu:
        return spu, 'supplier_article_number'
    if any(record.get(key) not in (None, '') for record in records if isinstance(record, dict)
           for key in supplier_keys):
        return None, None
    platform, product_id = source.get('source_platform'), source.get('product_id')
    if (not isinstance(platform, str) or not isinstance(product_id, str)
            or not re.fullmatch(r'[A-Za-z0-9_]+', platform)
            or not re.fullmatch(r'[A-Za-z0-9_]+', product_id)
            or product_key != platform + ':' + product_id):
        return None, None
    # 独立前缀不匹配下游价格编码正则；身份不依赖报价、颜色或冻结代次。
    return 'INT-' + platform + '-' + product_id, 'internal_source_product'


def _retained_sku_price(spec):
    colors = (spec.get('color_size_consistency') or {}).get('colors') or []
    ids = [sku_id for color in colors if isinstance(color, dict) for sku_id in color.get('sku_ids', [])]
    retained = (spec.get('retained_spec') or {}).get('sales_skus') or []
    retained_ids = [sku.get('sku_id') for sku in retained if isinstance(sku, dict)]
    skus = spec.get('skus') or []
    evidence = {'currency': 'CNY', 'semantics': 'retained_sku_quote_not_final_settlement',
                'policy': 'max_retained_sku_quote', 'quotes': []}
    if (not ids or any(not isinstance(i, str) or not i.strip() for i in ids) or len(set(ids)) != len(ids)
            or len(retained_ids) != len(retained)
            or any(not isinstance(i, str) or not i.strip() for i in retained_ids)
            or len(set(retained_ids)) != len(retained_ids)
            or set(ids) != set(retained_ids)):
        return None, 'retained_sku_price_identity', evidence
    lookup = defaultdict(list)
    for sku in skus:
        if isinstance(sku, dict) and isinstance(sku.get('sku_id'), str):
            lookup[sku['sku_id']].append(sku)
    values = []
    issues = []
    for sku_id in ids:
        matches = lookup.get(sku_id, [])
        if len(matches) != 1:
            issues.append('retained_sku_price_identity')
            continue
        quote = matches[0].get('price')
        evidence['quotes'].append({'sku_id': sku_id, 'price': deepcopy(quote)})
        if not isinstance(quote, dict) or quote.get('status') != 'available':
            issues.append('retained_sku_price_unavailable')
            continue
        if quote.get('currency') != 'CNY':
            issues.append('retained_sku_price_currency')
            continue
        if (quote.get('basis') not in ('detail_html_sku_original_quote_without_promotion', 'detail_html_sku_discount_quote')
                or not isinstance(quote.get('source'), str) or not quote['source'].strip()):
            issues.append('retained_sku_price_semantics')
            continue
        number = _price([{'originalPrice': quote.get('amount')}])
        if number is None:
            issues.append('retained_sku_price_unavailable')
        else:
            values.append(Decimal(number))
    if issues:
        return None, sorted(set(issues))[0], evidence
    minimum, maximum = min(values), max(values)
    evidence.update(min_amount=format(minimum, 'f'), max_amount=format(maximum, 'f'),
                    price_difference=format(maximum - minimum, 'f'),
                    selected_sku_ids=[sku_id for sku_id, value in zip(ids, values) if value == maximum])
    return format(maximum, 'f'), None, evidence


def _identity(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


ELASTICITY_VALUES = frozenset(('中弹', '微弹', '高弹', '无弹'))


def prepare_elasticity(product, fields, evidence=()):
    """仅在模板明确以面料表示弹性时应用用户默认；返回派生副本及独立依据。"""
    result = deepcopy(product)
    definitions = [f for f in fields if f.get('name') == '面料']
    if len(definitions) != 1 or set(definitions[0].get('options') or ()) != ELASTICITY_VALUES:
        return result, None
    attributes = result.setdefault('attributes', {})
    value = attributes.get('面料')
    if isinstance(value, str) and value in ELASTICITY_VALUES:
        return result, {'field': '面料', 'value': value, 'basis': 'retained_explicit_value'}
    explicit = [e for e in evidence if isinstance(e.get('value'), str) and e['value'] in ELASTICITY_VALUES]
    values = {e['value'] for e in explicit}
    if len(values) > 1:
        raise ValueError('面料弹性明确证据冲突，不应用默认')
    chosen = next(iter(values)) if values else '无弹'
    attributes['面料'] = chosen
    audit = {'field': '面料', 'value': chosen,
             'basis': 'explicit_source_evidence' if values else 'user_default_not_measured',
             'input_value': deepcopy(value), 'evidence': deepcopy(explicit)}
    if value not in (None, ''):
        audit['warning'] = 'unrecognized_input_not_explicit_evidence'
    return result, audit


def _assemble(row, tasks, shop_id=None):
    frozen = row['frozen']
    source = frozen.get('source') or {}
    spec = (frozen.get('spec') or {}).get('data') or {}
    records = [source, source.get('source_fields') or {}, spec]
    reasons = []
    spu, identity_kind = _source_spu(source, records, row['product_key'])
    price = _price(records)
    if not spu:
        reasons.append('missing_source_spu')
    raw_prices = {key: record[key] for record in records if isinstance(record, dict)
                  for key in ('代发价', '批发价') if key in record}
    has_sku_quotes = 'skus' in spec or 'retained_spec' in spec
    if has_sku_quotes:
        sku_price, price_issue, evidence = _retained_sku_price(spec)
        raw_prices['retained_sku_quotes'] = evidence
        # 保留SKU实时报价优先于SPU旧汇总价；报价损坏时也不回退旧价。
        price = sku_price
        if price_issue:
            reasons.append(price_issue)
    elif price is None:
        reasons.append('purchase_price_semantics_unmapped' if raw_prices else 'missing_unambiguous_original_price')
    if spu and price and not has_sku_quotes:
        encoded = re.fullmatch(r'[A-Za-z]+(\d+(?:\.\d{1,6})?)-(?:[A-Za-z]+|[23]XLY)\d+', spu, re.I)
        if encoded and Decimal(encoded.group(1)) != Decimal(price):
            reasons.append('spu_price_conflict')
    title = _single_text([source, source.get('source_fields') or {}], ('title', 'original_title', '商品标题', '标题'))
    if not title:
        reasons.append('missing_original_title')
    colors = (spec.get('color_size_consistency') or {}).get('colors') or []
    color_ids = [c.get('color_option_id') for c in colors if isinstance(c, dict)]
    keys = [_identity(v) for v in color_ids]
    if not keys or None in color_ids or len(set(keys)) != len(keys) or len(color_ids) != len(colors):
        reasons.append('source_color_identity')
    normalized = [c.get('normalized_sizes') for c in colors if isinstance(c, dict)]
    sizes = normalized[0] if normalized else None
    if (not isinstance(sizes, list) or not sizes or any(not isinstance(s, str) or not s.strip() for s in sizes)
            or len(set(sizes)) != len(sizes) or any(value != sizes for value in normalized)):
        reasons.append('inconsistent_complete_sizes')
    owner = (row['product_key'], frozen.get('generation'))
    selected = tasks.get(owner, [])
    grouped = defaultdict(dict)
    for task in selected:
        payload = task['payload']
        color_key = _identity((payload.get('color') or {}).get('color_option_id'))
        slot = payload.get('slot')
        if slot not in (1, 2, 3) or slot in grouped[color_key]:
            reasons.append('task_slot_identity')
        grouped[color_key][slot] = task
        if payload.get('normalized_sizes') != sizes:
            reasons.append('frozen_sizes_mismatch')
        if payload.get('blocked_config'):
            reasons.append('frozen_config_blocked')
        if payload.get('blocked_data'):
            reasons.append('frozen_data_blocked')
        elif task.get('generation_status') == 'blocked' and not payload.get('blocked_config'):
            reasons.append('frozen_task_blocked')
    if set(grouped) != set(keys):
        reasons.append('incomplete_source_colors')
    for slots in grouped.values():
        if set(slots) != {1, 2, 3}:
            reasons.append('incomplete_three_slots')
            continue
        if any(slots[s]['payload'].get('depends_on') != slots[1]['id'] for s in (2, 3)):
            reasons.append('task_dependency')
        if not slots[1]['payload'].get('original_images'):
            reasons.append('missing_original_images')
    if frozen.get('blocked_data'):
        reasons.append('frozen_data_blocked')
    entry = {'snapshot_id': row['snapshot_id'], 'source_product_key': row['product_key'],
             'generation': frozen.get('generation'), 'source_color_ids': deepcopy(color_ids),
             'task_ids': [grouped[key][slot]['id'] for key in keys if key in grouped
                          for slot in (1, 2, 3) if slot in grouped[key]],
             'product': {'spu': spu, 'title': title, 'originalPrice': price, 'sizes': deepcopy(sizes)},
             'identity_kind': identity_kind,
             'identity_evidence': {'source_platform': source.get('source_platform'), 'product_id': source.get('product_id')},
             'price_evidence': deepcopy(raw_prices),
             'selection': Selection('not_ready', 'selector_not_configured')}
    context = None
    if not reasons:
        title_summary = (frozen.get('summary') or {}).get('title') or {}
        tags = (title_summary.get('data') or title_summary).get('dimensions') or {}
        try:
            context = ProductContext(title, row['class'], tuple(sizes),
                                     (tags.get('cross_border') or {}).get('value') is True,
                                     (tags.get('plus_size') or {}).get('value') is True,
                                     shop_id if shop_id is not None else (
                                         source.get('shop_id') if isinstance(source.get('shop_id'), str) else None))
        except (ValueError, TypeError):
            reasons.append('invalid_product_context')
    return entry, sorted(set(reasons)), context


async def build_manifest(path, *, snapshot_id=None, template_adapter=None, selector=None, palette=(), shop_id=None, product_keys=None, adapt_concurrency=1):
    """返回含Selection实例的内存结构；调用者可直接把entries传给DeliveryRunner.run。"""
    snapshot_id, rows, tasks = read_snapshot(path, snapshot_id)
    if product_keys is not None:
        rows = [row for row in rows if row['product_key'] in product_keys]
    entries, reports, counts = [], [], Counter()
    seen_spus = Counter()
    task_index = defaultdict(list)
    for task in tasks:
        payload = task['payload']
        task_index[(payload.get('product_key'), payload.get('generation'))].append(task)
    assembled = [_assemble(row, task_index, shop_id) for row in rows]
    for entry, _, _ in assembled:
        if entry['product']['spu']:
            seen_spus[entry['product']['spu']] += 1
    if type(adapt_concurrency) is not int or adapt_concurrency < 1:
        raise ValueError('模板适配并发须为正整数')
    adapted = {}
    gate = asyncio.Semaphore(adapt_concurrency)
    async def adapt_one(entry, reasons, context):
        if reasons or not palette or template_adapter is None or selector is None or seen_spus[entry['product']['spu']] > 1:
            return
        async with gate:
            try:
                adapted[id(entry)] = await template_adapter.adapt(context, selector)
            except Exception as error:
                adapted[id(entry)] = error
    await asyncio.gather(*(adapt_one(*value) for value in assembled))
    for entry, reasons, context in assembled:
        if entry['product']['spu'] and seen_spus[entry['product']['spu']] > 1:
            reasons.append('duplicate_source_spu')
        if not palette:
            reasons.append('standard_palette_missing')
        if not reasons and template_adapter is not None and selector is not None:
            try:
                selection = adapted[id(entry)]
                if isinstance(selection, Exception):
                    raise selection
                if not isinstance(selection, Selection) or selection.state != 'ready':
                    reasons.append('template_not_ready')
                else:
                    matches = [c for c in selection.candidates if c.template_id == selection.template_id and c.eligible]
                    if (len(matches) != 1 or matches[0].evidence.get('product') != context.as_payload()
                            or matches[0].template.get('contractFingerprint') != selection.contract_fingerprint
                            or matches[0].template.get('version') != selection.template_version):
                        reasons.append('template_evidence_mismatch')
                    else:
                        frozen = next(r['frozen'] for r in rows if r['product_key'] == entry['source_product_key'])
                        source = frozen.get('source') or {}
                        spec = (frozen.get('spec') or {}).get('data') or {}
                        evidence = []
                        for path, record in (('frozen.source', source),
                                             ('frozen.source.source_fields', source.get('source_fields') or {}),
                                             ('frozen.spec.data', spec)):
                            for section in ('attributes', 'properties'):
                                value = (record.get(section) or {}).get('面料')
                                if isinstance(value, str) and value in ELASTICITY_VALUES:
                                    evidence.append({'path': path + '.' + section + '.面料', 'value': value})
                        for value in set(re.findall('中弹|微弹|高弹|无弹', entry['product']['title'])):
                            evidence.append({'path': 'product.title', 'value': value})
                        fields = matches[0].template.get('parsed', {}).get('contract', {}).get('fields', [])
                        entry['product'], audit = prepare_elasticity(entry['product'], fields, evidence)
                        if audit:
                            entry['attribute_preparation'] = {'面料': audit}
                        entry['selection'] = selection
            except Exception:
                reasons.append('template_selection_incomplete')
        elif not reasons:
            reasons.append('template_selector_not_configured')
        if reasons:
            counts.update(set(reasons))
            reports.append({'source_product_key': entry['source_product_key'], 'generation': entry['generation'],
                            'state': 'not_ready', 'reasons': sorted(set(reasons)),
                            'identity_kind': entry['identity_kind'],
                            'identity_evidence': deepcopy(entry['identity_evidence']),
                            'price_evidence': deepcopy(entry['price_evidence'])})
        else:
            entries.append(entry)
    return {'snapshot_id': snapshot_id, 'entries': entries, 'reports': reports,
            'summary': {'products': len(rows), 'ready': len(entries), 'not_ready': len(reports),
                        'missing_price': counts['missing_unambiguous_original_price'] + counts['retained_sku_price_unavailable'],
                        'purchase_price_semantics_unmapped': counts['purchase_price_semantics_unmapped'],
                        'blockers': dict(counts)}, 'palette': tuple(palette)}


def persist_entries(result, path):
    """仅持久化全部真实就绪的清单；阻塞时不创建伪执行文件。"""
    if not result['entries'] or result['reports']:
        return {'state': 'blocked', 'reason': 'manifest_not_fully_ready'}
    values = []
    for entry in result['entries']:
        selection = entry.get('selection')
        if not isinstance(selection, Selection) or selection.state != 'ready':
            return {'state': 'blocked', 'reason': 'template_not_ready'}
        values.append({**entry, 'selection': asdict(selection)})
    target = Path(path)
    with target.open('x', encoding='utf-8') as stream:
        json.dump(values, stream, ensure_ascii=False, indent=2)
    return {'state': 'saved', 'products': len(values)}


async def _cli(args):
    palette = read_palette(args.palette) if args.palette else ()
    options = {'snapshot_id': args.snapshot_id, 'palette': palette}
    if args.select_templates:
        if not args.load_env or not args.env_file:
            raise ValueError('真实模板选择必须显式--load-env并指定--env-file')
        from .config import Settings, load_env
        from .llm import ModelClient
        load_env(args.env_file)
        import os
        options['shop_id'] = args.shop_id or os.environ.get('AUTOEXCEL_SHOP_ID')
        if not options['shop_id']:
            raise ValueError('真实模板选择必须明确店铺ID')
        async with AutoexcelClient(AutoexcelSettings.from_env()) as adapter:
            result = await build_manifest(args.state_db, template_adapter=adapter,
                                          selector=model_selector(ModelClient(Settings())), **options)
    else:
        result = await build_manifest(args.state_db, **options)
    if args.output_entries:
        result['entries_export'] = persist_entries(result, args.output_entries)
    # 不把dataclass、商品source或图片URL当作可JSON输出；CLI仅输出汇总。
    return {'execution': 'template_selection_only' if args.select_templates else 'read_only_plan',
            'snapshot_id': result['snapshot_id'], 'summary': result['summary'],
            'entries_export': result.get('entries_export')}


def main(argv=None):
    parser = argparse.ArgumentParser(description='从已有冻结快照自动组装内部交付清单，默认只读')
    parser.add_argument('command', nargs='?', default='plan', choices=['plan'])
    parser.add_argument('--state-db', required=True)
    parser.add_argument('--snapshot-id')
    parser.add_argument('--shop-id')
    parser.add_argument('--output-entries')
    parser.add_argument('--palette')
    parser.add_argument('--select-templates', action='store_true')
    parser.add_argument('--load-env', action='store_true')
    parser.add_argument('--env-file')
    args = parser.parse_args(argv)
    try:
        result = asyncio.run(_cli(args))
    except Exception:
        result = {'state': 'not_ready', 'reason': 'snapshot_or_configuration_not_ready'}
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
