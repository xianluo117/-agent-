"""本期基础筛选的纯函数；不执行采集、换码或侵权判断。"""

import re
import unicodedata
from copy import deepcopy


BUSINESS_RULE_VERSION = 'text-business-v4-s-to-2xl'
ALLOWED_SIZES = ('S', 'M', 'L', 'XL', '2XL')


POSITIVE_WORDS = {
    'cross_border': ('跨境', '外贸', '欧美', '出口', 'cross-border', 'cross border'),
    'plus_size': ('大码', '胖妹妹', '加肥加大', 'plus size', 'plus-size'),
}


def normalize(value):
    return unicodedata.normalize('NFKC', str(value)).strip().lower()


def is_weak_positive(value):
    """纯宽松版型描述不能作为标签肯定证据。"""
    text = re.sub(r'宽松|oversize|版型', '', normalize(value))
    return not text or not re.search(r'\w', text)


def size_kind(value):
    """只识别主销售尺码；None 表示未知，letter 表示可识别字母码。"""
    text = normalize(value)
    if re.fullmatch(r'(均码|均号|一码通用|通用码|one\s*size|free\s*size)(?:\s*[（(].*[）)])?', text):
        return 'filtered_one_size'
    remark = r'(?:\s*\([^()]*\)|\s*(?:备注|建议|适合|推荐)\s*.*)?'
    if re.fullmatch(r'\d+(?:\.\d+)?(?:码|号)?' + remark, text):
        return 'filtered_numeric_size'
    if re.fullmatch(r'\d{3}\s*/\s*\d{2,3}\s*[a-cy]?(?:码)?' + remark, text):
        return 'filtered_size_designation'
    letter = r'(?:\d+x[ls]|x+l|x+s|s|m|l)'
    if re.fullmatch(r'\d+(?:码|号)?(?:\s*[/\-~至]\s*\d+(?:码|号)?)+' + remark, text):
        return 'filtered_combined_size'
    if re.fullmatch(letter + r'(?:码)?(?:\s*[/\-~至]\s*' + letter + r'(?:码)?)+' + remark, text):
        return 'filtered_combined_size'
    if re.fullmatch(letter + r'(?:码)?(?:\s*\([^()]*\)|\s*(?:备注|建议|适合|推荐)\s*.*)?', text):
        return 'letter'
    # 字母主码后的身高、体重为备注，不将其中数字误认成主销售码。
    if re.fullmatch(letter + r'(?:码)?\s*[:：]?\s*(?:(?:身高|体重|建议|适合|推荐)\s*)?'
                    r'\d+(?:\.\d+)?\s*(?:[-~至]\s*\d+(?:\.\d+)?)?\s*'
                    r'(?:斤|公斤|kg|cm|厘米)(?:\s*\([^()]*\))?', text):
        return 'letter'
    return None


def normalize_size(value):
    """沿用主销售尺码识别规则，备注不参与集合比较，不限制尺码上限。"""
    if size_kind(value) != 'letter':
        return None
    main = re.match(r'(?:\d+x[ls]|x+l|x+s|s|m|l)', normalize(value)).group()
    if main in ('s', 'm', 'l'):
        return main.upper()
    numeric = re.fullmatch(r'(\d+)x([ls])', main)
    count = int(numeric.group(1)) if numeric else len(main) - 1
    if count < 1:
        return None
    suffix = numeric.group(2) if numeric else main[-1]
    return ('X' if count == 1 else str(count) + 'X') + suffix.upper()


def color_size_consistency(lookup):
    """仅按最终保留 SKU 的真实颜色选项 ID 比较，不取交集、不补码。"""
    colors = [dim for dim in lookup['dimensions'] if dim['role'] == 'color']
    sizes = [dim for dim in lookup['dimensions'] if dim['is_size']]
    codes = []
    if lookup['problems']:
        codes.append('filtered_unverifiable_sku_association')
    if not colors:
        codes.append('filtered_missing_color_dimension')
    elif len(colors) != 1:
        codes.append('filtered_multiple_color_dimensions')
    if len(sizes) != 1:
        codes.append('filtered_ambiguous_size_dimension')
    if not lookup['sales_skus']:
        codes.append('filtered_no_retained_skus')
    result = {'rule_version': 'color-size-set-v1', 'status': 'unverifiable',
              'basis': '温厚及范围外字母码剔除后按真实color选项ID分组；仅比较完整规范尺码集合，不取交集、不补码、不滑档',
              'color_dimension_ids': [dim['dimension_id'] for dim in colors],
              'size_dimension_ids': [dim['dimension_id'] for dim in sizes],
              'retained_sku_ids': [sku['sku_id'] for sku in lookup['sales_skus']],
              'normalization': [], 'colors': [], 'union_sizes': [], 'differences': [],
              'reason_codes': codes}
    groups = {}
    for sku in lookup['sales_skus']:
        options = [lookup['options'][oid] for oid in sku['option_ids']]
        size_options = [opt for opt in options if opt['is_size']]
        color_options = [opt for opt in options if opt['dimension_id'] in result['color_dimension_ids']]
        for option in size_options:
            norm = normalize_size(option['label'])
            result['normalization'].append({
                'sku_id': sku['sku_id'], 'size_dimension_id': option['dimension_id'],
                'size_option_id': option['option_id'], 'raw': option['label'], 'norm': norm,
                'color_option_ids': [opt['option_id'] for opt in color_options]})
            if norm is None and 'size_normalization_unresolved' not in codes:
                codes.append('size_normalization_unresolved')
        if len(colors) != 1 or len(sizes) != 1 or len(size_options) != 1 or len(color_options) != 1:
            continue
        color, size = color_options[0], size_options[0]
        group = groups.setdefault(color['option_id'], {
            'color_option_id': color['option_id'], 'color_dimension_id': color['dimension_id'],
            'color_label': color['label'], 'sku_ids': [], 'size_option_ids': [], 'normalized_sizes': []})
        group['sku_ids'].append(sku['sku_id'])
        if size['option_id'] not in group['size_option_ids']:
            group['size_option_ids'].append(size['option_id'])
        norm = normalize_size(size['label'])
        if norm is not None:
            group['normalized_sizes'].append(norm)
    for group in groups.values():
        group['normalized_sizes'] = sorted(set(group['normalized_sizes']))
    result['colors'] = list(groups.values())
    union = set().union(*(set(group['normalized_sizes']) for group in groups.values()))
    result['union_sizes'] = sorted(union)
    if codes:
        return result
    sets = [set(group['normalized_sizes']) for group in groups.values()]
    common = set.intersection(*sets)
    if any(value != sets[0] for value in sets[1:]):
        result['status'] = 'mismatch'
        codes.append('filtered_color_size_set_mismatch')
        result['differences'] = [
            {'color_option_id': group['color_option_id'],
             'missing_sizes': sorted(union - set(group['normalized_sizes'])),
             'additional_sizes': sorted(set(group['normalized_sizes']) - common)}
            for group in groups.values()]
    else:
        result['status'] = 'same'
    return result


def is_note(value):
    return bool(re.search(r'勿拍|别拍|请勿下单|不要下单|仅供参考|说明项|联系客服|不发货', str(value)))


def _identifier(row, key):
    value = row.get(key, row.get('id'))
    return value if isinstance(value, (str, int)) and not isinstance(value, bool) and str(value).strip() else None


def _label(row):
    for key in ('name', 'label', 'value', 'dimension_name', 'option_name'):
        value = row.get(key)
        if isinstance(value, str) and value.strip():
            return value
    return ''


def build_lookup(data):
    """按原始 ID 建关联；所有原始维度、选项和 SKU 另行原样保留。"""
    problems, dimensions, options, sales, notes = [], [], {}, [], []
    raw = data.get('specifications')
    if isinstance(raw, dict):
        raw = raw.get('dimensions')
    if not isinstance(raw, list) or not raw:
        raw = []
        problems.append('missing_specifications')
    dim_ids = set()
    for dimension in raw:
        if not isinstance(dimension, dict):
            problems.append('invalid_dimension')
            continue
        did = _identifier(dimension, 'dimension_id')
        name = _label(dimension)
        if did is None or did in dim_ids or not name:
            problems.append('invalid_dimension')
            continue
        dim_ids.add(did)
        raw_role = dimension.get('role')
        role = normalize(raw_role) if raw_role is not None else ''
        role_basis = 'explicit_role' if role else 'unresolved'
        if not role:
            role = {'颜色': 'color', '尺码': 'size'}.get(normalize(name), '')
            if role:
                role_basis = 'exact_dimension_name'
        is_size = role == 'size'
        dimensions.append({'dimension_id': did, 'name': name, 'role': role,
                           'raw_role': deepcopy(raw_role), 'role_basis': role_basis, 'is_size': is_size})
        opts = dimension.get('options')
        if not isinstance(opts, list) or not opts:
            problems.append('missing_options')
            continue
        for option in opts:
            if not isinstance(option, dict):
                problems.append('invalid_option')
                continue
            oid = _identifier(option, 'option_id')
            label = option.get('value') if 'value' in option else _label(option)
            if not isinstance(label, str):
                label = ''
            if oid is None or oid in options or not label.strip():
                problems.append('invalid_option')
                continue
            if option.get('dimension_id', did) != did:
                problems.append('invalid_option_dimension')
                continue
            options[oid] = {'option_id': oid, 'dimension_id': did, 'label': label,
                            'is_size': is_size, 'raw': deepcopy(option), 'sku_ids': []}
    raw_skus = data.get('skus')
    if not isinstance(raw_skus, list) or not raw_skus:
        problems.append('missing_skus')
        raw_skus = []
    sku_ids = set()
    for sku in raw_skus:
        if not isinstance(sku, dict):
            problems.append('invalid_sku')
            continue
        sid = _identifier(sku, 'sku_id')
        refs = sku.get('option_ids')
        if sid is None or sid in sku_ids:
            problems.append('invalid_sku_id')
            continue
        sku_ids.add(sid)
        if (not isinstance(refs, list) or not refs
                or any(not isinstance(ref, (str, int)) or isinstance(ref, bool) for ref in refs)):
            problems.append('invalid_sku_references')
            continue
        if len(set(refs)) != len(refs) or any(ref not in options for ref in refs):
            problems.append('broken_sku_references')
            continue
        associated = [options[ref] for ref in refs]
        if {opt['dimension_id'] for opt in associated} != dim_ids or len(associated) != len(dim_ids):
            problems.append('incomplete_sku_dimensions')
            continue
        entry = {'sku_id': sid, 'option_ids': list(refs)}
        if any(is_note(opt['label']) for opt in associated):
            notes.append(entry)
            continue
        sales.append(entry)
        for opt in associated:
            opt['sku_ids'].append(sid)
    if not sales:
        problems.append('no_valid_sales_skus')
    if not any(dim['is_size'] for dim in dimensions):
        problems.append('missing_size_dimension')
    return {'dimensions': dimensions, 'options': options, 'sales_skus': sales,
            'note_skus': notes, 'problems': list(dict.fromkeys(problems))}


def filter_warm_variants(lookup):
    """仅用真实销售文字：剔加绒；明确常规与加厚共存时剔加厚。"""
    features = (('加绒', '绒', 'fleece'), ('加厚', '厚', 'thick'))

    def classify(label):
        text = re.sub(r'\s+', '', unicodedata.normalize('NFKC', label)).lower()
        evidence = []
        feature_states = {}
        for word, related, code in features:
            states = []
            for clause in re.split(r'但是|但|而且|并且|以及|[，,;；。]', text):
                if related not in clause:
                    continue
                pattern = r'(?:不是|不|非|未|无)?' + word
                matches = list(re.finditer(pattern, clause))
                remainder = re.sub(pattern, '', clause)
                # 其他特征的否定不应干扰当前特征，例如“不加绒但加厚”。
                for other, _, _ in features:
                    if other != word:
                        remainder = re.sub(r'(?:不是|不|非|未|无)?' + other, '', remainder)
                ambiguous = (not matches or related in remainder
                             or bool(re.search(r'[?？/／、]|是否|可|或|任选|选配|按需|支持|定制|不一定|未必|不确定|待确认|待定|疑似|可能|视情况|另加|另拍|需加|取消了?|改为|改成|去掉|去除|撤销', clause))
                             or bool(re.search(r'不|非|未|无|没|否|别|勿', remainder)))
                kinds = {'negative' if match.group() != word else 'exclude' for match in matches}
                if ambiguous or len(kinds) != 1:
                    states.append('uncertain')
                else:
                    states.append(kinds.pop())
            if not states:
                continue
            state = states[0] if len(set(states)) == 1 else 'uncertain'
            # 取消/改款可跨标点回指前项，不能把“加绒，已取消”当明确肯定。
            if re.search(r'取消了?|改为|改成|去掉|去除|撤销', text):
                state = 'uncertain'
            reason = ('filtered' if state == 'exclude' else state) + '_' + code + '_variant'
            evidence.append((state, reason))
            feature_states[code] = state
        if not evidence:
            return None
        status = ('exclude' if any(state == 'exclude' for state, _ in evidence)
                  else 'uncertain' if any(state == 'uncertain' for state, _ in evidence)
                  else 'negative')
        return status, [reason for _, reason in evidence], feature_states

    sales = lookup['sales_skus']
    referenced = {}
    for sku in sales:
        for oid in sku['option_ids']:
            referenced.setdefault(oid, []).append(sku['sku_id'])
    option_matches, by_option = [], {}
    for oid, option in lookup['options'].items():
        if oid not in referenced or is_note(option['label']):
            continue
        match = classify(option['label'])
        if match is None:
            continue
        status, reasons, feature_states = match
        entry = {'dimension_id': option['dimension_id'], 'option_id': oid,
                 'label': option['label'], 'sku_ids': list(referenced[oid]),
                 'status': status, 'reason_codes': reasons, 'feature_states': feature_states}
        option_matches.append(entry)
        by_option[oid] = entry
    retained, excluded, uncertain = [], [], []
    regular_skus = []
    for sku in sales:
        labels = [lookup['options'][oid]['label'] for oid in sku['option_ids']]
        states = [by_option[oid]['feature_states'] for oid in sku['option_ids'] if oid in by_option]
        if (any(re.search(r'常规|标准厚度|普通厚度|(?:不|非|未|无)加厚', label)
                and not re.search(r'非常规|不是常规|不属.*常规|是否|可能|待定|待确认|不确定|[?？/／]|或|任选', label)
                for label in labels)
                and not any(state.get('fleece') in ('exclude', 'uncertain')
                            or state.get('thick') in ('exclude', 'uncertain') for state in states)):
            regular_skus.append(sku['sku_id'])
    for sku in sales:
        matches = [by_option[oid] for oid in sku['option_ids'] if oid in by_option]
        sku_feature_states = {}
        for _, _, code in features:
            states = {match['feature_states'][code] for match in matches
                      if code in match['feature_states']}
            if states:
                sku_feature_states[code] = next(iter(states)) if len(states) == 1 else 'uncertain'
        excluded_features = {code for code, state in sku_feature_states.items()
                             if state == 'exclude' and (code == 'fleece' or regular_skus)}
        if excluded_features:
            excluded_matches = [match for match in matches if any(
                match['feature_states'].get(code) == 'exclude' for code in excluded_features)]
            excluded.append({'sku_id': sku['sku_id'], 'option_ids': list(sku['option_ids']),
                             'matched_option_ids': [match['option_id'] for match in excluded_matches],
                             'reason_codes': list(dict.fromkeys(
                                 reason for match in excluded_matches for reason in match['reason_codes']
                                 if reason in {'filtered_' + code + '_variant' for code in excluded_features}))})
        else:
            retained.append(sku['sku_id'])
            if 'uncertain' in sku_feature_states.values():
                uncertain.append(sku['sku_id'])
    return {'rule_version': 'text-business-v2',
            'basis': '仅按真实销售文字；加绒剔除，明确常规与加厚共存才剔加厚；未注明不是明确常规',
            'regular_sku_ids': regular_skus,
            'reason_codes': ['fallback_uncertain_warm_retained'] if uncertain else [],
            'original_sales_sku_count': len(sales), 'retained_sku_ids': retained,
            'excluded_skus': excluded, 'uncertain_sku_ids': uncertain,
            'option_matches': option_matches}


def filter_size_variants(lookup, warm_filter):
    """范围过滤只授权明确字母码；未知及原有不支持码仍交由原规则排除。"""
    result = deepcopy(warm_filter)
    result['rule_version'] = BUSINESS_RULE_VERSION
    result['warm_rule_version'] = warm_filter['rule_version']
    result['basis'] += '；仅保留原档S/M/L/XL/2XL，XXL规范2XL，不滑档、不换码'
    result['allowed_sizes'] = list(ALLOWED_SIZES)
    result['size_decisions'] = []
    warm_ids = set(warm_filter['retained_sku_ids'])
    excluded = {row['sku_id']: row for row in result['excluded_skus']}
    for sku in lookup['sales_skus']:
        matches = []
        for oid in sku['option_ids']:
            option = lookup['options'][oid]
            if not option['is_size']:
                continue
            norm = normalize_size(option['label'])
            outside = norm is not None and norm not in ALLOWED_SIZES
            if outside:
                matches.append(oid)
            result['size_decisions'].append({
                'sku_id': sku['sku_id'], 'size_dimension_id': option['dimension_id'],
                'size_option_id': oid, 'raw': option['label'], 'extracted': norm,
                'keep': sku['sku_id'] in warm_ids and norm in ALLOWED_SIZES,
                'final': norm if sku['sku_id'] in warm_ids and not outside else None,
                'code': 'out_of_range' if outside else (
                    'warm_excluded' if sku['sku_id'] not in warm_ids else
                    'kept' if norm is not None else 'unresolved')})
        if matches:
            entry = excluded.setdefault(sku['sku_id'], {
                'sku_id': sku['sku_id'], 'option_ids': list(sku['option_ids']),
                'matched_option_ids': [], 'reason_codes': []})
            entry['matched_option_ids'] = list(dict.fromkeys(entry['matched_option_ids'] + matches))
            entry['reason_codes'] = list(dict.fromkeys(entry['reason_codes'] + ['filtered_size_out_of_range']))
    result['excluded_skus'] = list(excluded.values())
    result['retained_sku_ids'] = [sid for sid in warm_filter['retained_sku_ids'] if sid not in excluded]
    result['uncertain_sku_ids'] = [sid for sid in result['uncertain_sku_ids'] if sid in result['retained_sku_ids']]
    result['reason_codes'] = ['fallback_uncertain_warm_retained'] if result['uncertain_sku_ids'] else []
    retained = set(result['retained_sku_ids'])
    color_dims = {dim['dimension_id'] for dim in lookup['dimensions'] if dim['role'] == 'color'}
    result['removed_colors'] = [
        {'color_option_id': oid, 'color_dimension_id': opt['dimension_id'],
         'color_label': opt['label'], 'sku_ids': list(opt['sku_ids']),
         'reason_code': 'filtered_color_no_retained_skus'}
        for oid, opt in lookup['options'].items()
        if opt['dimension_id'] in color_dims and opt['sku_ids'] and not retained.intersection(opt['sku_ids'])]
    return result


def retained_lookup(lookup, retained_sku_ids):
    """在调用方确认原关联完整后，深拷贝并裁剪销售 SKU 及其选项。"""
    result = deepcopy(lookup)
    retained = set(retained_sku_ids)
    result['sales_skus'] = [sku for sku in result['sales_skus'] if sku['sku_id'] in retained]
    actual_ids = {sku['sku_id'] for sku in result['sales_skus']}
    referenced = {oid for sku in result['sales_skus'] for oid in sku['option_ids']}
    result['options'] = {oid: option for oid, option in result['options'].items() if oid in referenced}
    for option in result['options'].values():
        option['sku_ids'] = [sid for sid in option['sku_ids'] if sid in actual_ids]
    result['note_skus'] = []
    result['problems'] = []
    return result


def _enabled(value):
    return value is True or (isinstance(value, (str, int)) and normalize(value) in ('1', 'true', '启用', '是'))


def prepare_rules(rows):
    if not isinstance(rows, list) or not rows:
        raise RuntimeError('标题规则配置为空')
    prepared = []
    dimension_names = {'跨境': 'cross_border', 'title_cross_border': 'cross_border',
                       'cross_border': 'cross_border', '大码': 'plus_size',
                       'title_plus_size': 'plus_size', 'plus_size': 'plus_size'}
    effects = {'肯定': 'positive', '肯定词': 'positive', '肯定标签': 'positive', 'positive': 'positive',
               '非充分': 'hint', '非充分线索': 'hint', '非充分大码线索': 'hint', '非充分线索词': 'hint', 'hint': 'hint',
               '否定': 'negative', '否定词': 'negative', 'negative': 'negative',
               '冲突': 'conflict', 'conflict': 'conflict'}
    modes = {'包含': 'contains', '包含匹配': 'contains', '文本包含': 'contains',
             '不区分大小写包含': 'contains', 'contains': 'contains',
             '精确': 'exact', '精确匹配': 'exact', 'exact': 'exact',
             '正则': 'regex', '正则匹配': 'regex', 'regex': 'regex'}
    for row in rows:
        if not isinstance(row, dict):
            raise RuntimeError('标题规则配置格式错误')
        if not _enabled(row.get('启用')):
            continue
        keyword = row.get('关键词')
        dim = dimension_names.get(row.get('标签维度'))
        effect = effects.get(row.get('规则作用'))
        mode = modes.get(row.get('匹配方式'))
        version = row.get('规则版本')
        if not isinstance(keyword, str) or not keyword.strip() or not dim or not effect or not mode or not version:
            raise RuntimeError('标题规则配置缺少有效字段')
        try:
            priority = int(row.get('优先级'))
            pattern = re.compile(keyword, re.I) if mode == 'regex' else None
        except (ValueError, TypeError, re.error, OverflowError):
            raise RuntimeError('标题规则匹配配置无效') from None
        prepared.append({'keyword': keyword, 'dimension': dim, 'effect': effect, 'mode': mode,
                         'priority': priority, 'version': deepcopy(version),
                         'record_id': row.get('record_id'), 'pattern': pattern})
    if {rule['dimension'] for rule in prepared} != {'cross_border', 'plus_size'}:
        raise RuntimeError('标题规则未配置两个标签维度')
    return sorted(prepared, key=lambda rule: rule['priority'], reverse=True)


def match_titles(titles, rules):
    result = {}
    for dim in ('cross_border', 'plus_size'):
        matches, blocked = [], False
        for source, title in titles.items():
            text = normalize(title)
            for rule in rules:
                if rule['dimension'] != dim:
                    continue
                keyword = normalize(rule['keyword'])
                if rule['mode'] == 'regex':
                    found = list(rule['pattern'].finditer(title))
                    spans = [(match.start(), match.end(), match.group()) for match in found]
                elif rule['mode'] == 'exact':
                    spans = [(0, len(text), text)] if keyword == text else []
                else:
                    spans = [(match.start(), match.end(), match.group())
                             for match in re.finditer(re.escape(keyword), text)]
                for start, end, quote in spans:
                    negated = bool(re.search(r'(?:非|不含|不是|并非|不做|非做|不适合|不属于|不是做|非属|不支持|不适用|不提供|不含有|非适用)\s*$', text[max(0, start - 8):start]))
                    effect = rule['effect']
                    if negated or effect in ('negative', 'conflict'):
                        blocked = True
                    # 宽松等弱线索不能因配置为肯定词就升级成充分证据。
                    strong = bool(quote.strip()) and not is_weak_positive(quote)
                    matches.append({'title_source': source, 'keyword': rule['keyword'], 'quote': quote,
                                    'effect': effect, 'negated': negated, 'strong': strong,
                                    'record_id': rule['record_id'], 'version': rule['version']})
        for source, title in titles.items():
            for word in POSITIVE_WORDS[dim]:
                if re.search(r'(?:非|不是|并非|不含|不做|不适合|不属于|不支持|不适用|不提供|不含有)\s*' + re.escape(word), normalize(title)):
                    blocked = True
                    matches.append({'title_source': source, 'keyword': word, 'quote': title,
                                    'effect': 'negative_context', 'negated': True, 'strong': True,
                                    'record_id': None, 'version': None})
        positive = any(item['effect'] == 'positive' and item['strong'] and not item['negated'] for item in matches)
        result[dim] = {'value': True if positive and not blocked else None,
                       'source': 'conflict' if blocked else ('rule' if positive else 'unresolved'),
                       'matched': matches, 'versions': list(dict.fromkeys(str(rule['version']) for rule in rules if rule['dimension'] == dim))}
    return result
