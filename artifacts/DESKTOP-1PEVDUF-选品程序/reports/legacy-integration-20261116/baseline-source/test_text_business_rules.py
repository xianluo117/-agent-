"""新业务规则离线回归，不访问网络或持久化业务库。"""

import copy
import unittest

from selection_pipeline.rules import build_lookup, filter_warm_variants, size_kind
from selection_pipeline.stages import StageHandlers, _text_category


RULES = [{'启用': True, '关键词': word, '标签维度': dim, '规则作用': '肯定',
          '匹配方式': '包含', '规则版本': 'test', '优先级': 1}
         for word, dim in [('跨境', '跨境'), ('大码', '大码')]]


def context(labels=('蓝色',), size='XL', title='女装牛仔裤'):
    raw = {'product': {'title': title, 'main_image': '禁止传递主图'},
           'specifications': [
               {'dimension_id': 'style', 'name': '颜色', 'role': 'color', 'options': [
                   {'option_id': f'o{i}', 'value': label, 'image': '禁止传递规格图'}
                   for i, label in enumerate(labels)]},
               {'dimension_id': 'size', 'name': '尺码', 'role': 'size',
                'options': [{'option_id': 'size-xl', 'value': size}]}],
           'skus': [{'sku_id': f's{i}', 'option_ids': [f'o{i}', 'size-xl']}
                    for i in range(len(labels))]}
    return {'source': {'title': title, 'main_image': '禁止传递来源图'},
            'sku': {'result': {'status': 'success', 'data': raw, 'meta': {'completeness': 'unknown'}}}}


class FakeModel:
    def __init__(self, response=None, fail=False):
        self.calls = []
        self.response = response or {'reason': '无法识别', 'evidence': [],
                                     'cross_border': None, 'plus_size': None}
        self.fail = fail

    async def ask(self, prompt, payload, **kwargs):
        self.calls.append((prompt, payload, kwargs))
        assert not kwargs
        assert '禁止传递' not in str(payload)
        if self.fail:
            raise RuntimeError('离线模拟失败')
        return copy.deepcopy(self.response)


class SizeTests(unittest.TestCase):
    def test_letter_remarks(self):
        for text in ['XL 120-130斤', 'L：身高155-165CM（109斤-120斤）',
                     '2XL', '3XL', 'XXL', 'S(建议90斤)', 'XL 推荐120斤', 'L：体重50-60kg']:
            with self.subTest(text=text):
                self.assertEqual(size_kind(text), 'letter')

    def test_unsupported_sizes(self):
        for text, kind in [('均码', 'filtered_one_size'), ('one size', 'filtered_one_size'),
                           ('28', 'filtered_numeric_size'), ('28(90-100斤)', 'filtered_numeric_size'),
                           ('165/88A', 'filtered_size_designation'),
                           ('S/M', 'filtered_combined_size'), ('2XL-3XL', 'filtered_combined_size'),
                           ('28/29', 'filtered_combined_size')]:
            with self.subTest(text=text):
                self.assertEqual(size_kind(text), kind)

    def test_categories(self):
        for title, expected in [('短裤', 'shorts'), ('超短牛仔裙', 'shorts'), ('热裤', 'shorts'),
                                ('过膝短裤', 'long_pants'), ('七分裤', 'long_pants'),
                                ('九分裤', 'long_pants'), ('牛仔裙', 'long_pants'),
                                ('裤裙', 'long_pants'), ('', 'long_pants'), ('蓝色', 'long_pants')]:
            with self.subTest(title=title):
                self.assertEqual(_text_category({'source': title})[0], expected)

    def test_warm_matrix(self):
        cases = [
            (['加绒', '蓝色'], ['s1'], ['s0'], []),
            (['加厚'], ['s0'], [], []),
            (['加厚', '蓝色'], ['s0', 's1'], [], []),
            (['常规', '加厚'], ['s0'], ['s1'], []),
            (['未注明', '常规', '加厚'], ['s0', 's1'], ['s2'], []),
            (['不加绒', '不加厚'], ['s0', 's1'], [], []),
            (['是否加绒', '加厚或常规'], ['s0', 's1'], [], ['s0', 's1']),
            (['加绒，已取消'], ['s0'], [], ['s0']),
            (['常规加绒', '加厚'], ['s1'], ['s0'], []),
            (['是否常规', '加厚'], ['s0', 's1'], [], []),
            (['非常规', '加厚'], ['s0', 's1'], [], []),
        ]
        for labels, retained, excluded, uncertain in cases:
            with self.subTest(labels=labels):
                lookup = build_lookup(context(labels)['sku']['result']['data'])
                original = copy.deepcopy(lookup)
                result = filter_warm_variants(lookup)
                self.assertEqual(result['retained_sku_ids'], retained)
                self.assertEqual([row['sku_id'] for row in result['excluded_skus']], excluded)
                self.assertEqual(result['uncertain_sku_ids'], uncertain)
                self.assertEqual(lookup, original)


class StageTests(unittest.IsolatedAsyncioTestCase):
    async def test_spec_text_and_raw_preservation(self):
        for labels, decision in [(['蓝黑常规', '黑色基础', '蓝黑加绒'], 'pass'),
                                  (['蓝色', '黑色'], 'pass'), (['长裤', '短裤'], 'exclude'),
                                  (['加绒长裤', '不加绒长裤'], 'pass'),
                                  (['七分裤', '长裤'], 'exclude'),
                                  (['加绒短裤', '长裤'], 'exclude'),
                                  (['常规', '是否加绒'], 'pass')]:
            with self.subTest(labels=labels):
                ctx = context(labels)
                original = copy.deepcopy(ctx)
                model = FakeModel()
                output = await StageHandlers(model, RULES).spec(ctx)
                self.assertEqual(output['decision'], decision)
                self.assertEqual(ctx, original)
                self.assertEqual(output['data']['specifications'], original['sku']['result']['data']['specifications'])
                self.assertFalse(model.calls)
                self.assertNotIn('image', str(output['data'].get('retained_spec', {})))

    async def test_size_decisions(self):
        for size, expected in [('XL 120-130斤', 'pass'), ('L：身高155-165CM（109斤-120斤）', 'pass'),
                               ('2XL', 'pass'), ('未知销售尺码', 'exclude'), ('均码', 'exclude'),
                               ('28', 'exclude'), ('S/M', 'exclude'), ('165/88A', 'exclude')]:
            with self.subTest(size=size):
                output = await StageHandlers(FakeModel(), RULES).spec(context(size=size))
                self.assertEqual(output['decision'], expected)
                if size == '未知销售尺码':
                    self.assertIn('size_normalization_unresolved', output['reason_codes'])

    async def test_incomplete_spec_fallback(self):
        ctx = context()
        ctx['sku']['result']['data']['skus'] = []
        result = await StageHandlers(FakeModel(), RULES).spec(ctx)
        self.assertEqual(result['decision'], 'exclude')
        self.assertIn('filtered_unverifiable_sku_association', result['reason_codes'])

    async def test_color_size_normalization_and_mismatch(self):
        cases = [
            ([['XL(建议120斤)', 'XXL', 'XXXS'], ['3XS', '2XL', 'XL']], 'pass'),
            ([['L', 'XL'], ['XL', 'L', 'XL']], 'pass'),
            ([['S', 'M', 'L'], ['S', 'M']], 'exclude'),
            ([['XXL'], ['XXXL']], 'pass'),
            ([['18XL', 'XXS'], ['2XS', '18XL']], 'exclude'),
            ([['L', '99XL']], 'pass'),
            ([['S', 'L', '3XL'], ['L', 'S', 'XS']], 'pass'),
            ([['M', 'XL', '3XL'], ['M', '3XL']], 'exclude'),
            ([['XXL', '2XL'], ['2XL']], 'pass'),
        ]
        for matrix, expected in cases:
            with self.subTest(matrix=matrix):
                ctx = context(['同名颜色'] * len(matrix))
                raw = ctx['sku']['result']['data']
                raw['specifications'][1]['options'] = []
                raw['skus'] = []
                for color_index, labels in enumerate(matrix):
                    for index, label in enumerate(labels):
                        oid = f'z{color_index}-{index}'
                        raw['specifications'][1]['options'].append({'option_id': oid, 'value': label})
                        raw['skus'].append({'sku_id': oid, 'option_ids': [f'o{color_index}', oid]})
                original = copy.deepcopy(ctx)
                output = await StageHandlers(FakeModel(), RULES).spec(ctx)
                self.assertEqual(output['decision'], expected)
                self.assertEqual(ctx, original)
                audit = output['data']['color_size_consistency']
                from selection_pipeline.rules import ALLOWED_SIZES, normalize_size
                kept = [sku for sku in raw['skus'] if normalize_size(next(
                    opt['value'] for opt in raw['specifications'][1]['options']
                    if opt['option_id'] == sku['option_ids'][1])) in ALLOWED_SIZES]
                self.assertEqual(len(audit['colors']), len({s['option_ids'][0] for s in kept}))
                self.assertEqual(len(audit['normalization']), len(kept))
                if expected == 'exclude':
                    code = 'filtered_color_size_set_mismatch' if kept else 'filtered_no_retained_skus'
                    self.assertIn(code, output['reason_codes'])
                self.assertEqual(output['data']['retained_spec']['sales_skus'], kept)
                filtering = output['data']['variant_filter']
                self.assertEqual(filtering['retained_sku_ids'], [s['sku_id'] for s in kept])
                self.assertEqual(len(filtering['size_decisions']), sum(map(len, matrix)))
                self.assertEqual(output['data']['skus'], raw['skus'])

    async def test_warm_filter_changes_actual_color_sizes(self):
        ctx = context(['蓝色', '黑色', '加绒颜色'])
        raw = ctx['sku']['result']['data']
        raw['specifications'][1]['options'].append({'option_id': 'size-l', 'value': 'L'})
        raw['specifications'].append({
            'dimension_id': 'warm', 'name': '厚度', 'options': [
                {'option_id': 'regular', 'value': '常规'}, {'option_id': 'fleece', 'value': '加绒'}]})
        raw['skus'] = [
            {'sku_id': 'blue-xl', 'option_ids': ['o0', 'size-xl', 'regular']},
            {'sku_id': 'blue-l', 'option_ids': ['o0', 'size-l', 'regular']},
            {'sku_id': 'black-xl', 'option_ids': ['o1', 'size-xl', 'regular']},
            {'sku_id': 'black-l', 'option_ids': ['o1', 'size-l', 'fleece']},
            {'sku_id': 'removed', 'option_ids': ['o2', 'size-l', 'regular']},
        ]
        output = await StageHandlers(FakeModel(), RULES).spec(ctx)
        self.assertEqual(output['decision'], 'exclude')
        audit = output['data']['color_size_consistency']
        self.assertEqual([row['color_option_id'] for row in audit['colors']], ['o0', 'o1'])
        self.assertEqual(audit['colors'][1]['normalized_sizes'], ['XL'])
        self.assertNotIn('black-l', audit['retained_sku_ids'])
        raw['skus'][1]['option_ids'][-1] = 'fleece'
        output = await StageHandlers(FakeModel(), RULES).spec(ctx)
        self.assertEqual(output['decision'], 'pass')
        self.assertEqual(len(output['data']['color_size_consistency']['colors']), 2)

    async def test_unverifiable_color_and_associations_excluded(self):
        for mode, code in [('missing', 'filtered_missing_color_dimension'),
                           ('multiple', 'filtered_multiple_color_dimensions'),
                           ('broken', 'filtered_unverifiable_sku_association')]:
            with self.subTest(mode=mode):
                ctx = context()
                raw = ctx['sku']['result']['data']
                if mode == 'missing':
                    raw['specifications'][0].pop('role')
                    raw['specifications'][0]['name'] = '款式'
                elif mode == 'multiple':
                    raw['specifications'].append({'dimension_id': 'color2', 'name': '颜色2', 'role': 'color',
                                                  'options': [{'option_id': 'c2', 'value': '蓝'}]})
                    raw['skus'][0]['option_ids'].append('c2')
                else:
                    raw['skus'][0]['option_ids'].append('不存在')
                output = await StageHandlers(FakeModel(), RULES).spec(ctx)
                self.assertEqual(output['decision'], 'exclude')
                self.assertIn(code, output['reason_codes'])

    async def test_exact_dimension_names_without_roles(self):
        ctx = context(['蓝色', '黑色'], size='XXL')
        for dimension in ctx['sku']['result']['data']['specifications']:
            dimension.pop('role')
        result = await StageHandlers(FakeModel(), RULES).spec(ctx)
        self.assertEqual(result['decision'], 'pass')
        dimensions = result['data']['dimensions']
        self.assertEqual([row['role'] for row in dimensions], ['color', 'size'])
        self.assertTrue(all(row['role_basis'] == 'exact_dimension_name' for row in dimensions))
        self.assertTrue(all(row['raw_role'] is None for row in dimensions))

    async def test_unresolved_sizes_have_distinct_reason(self):
        for size in ['0XL', '0XS', '未知尺码']:
            with self.subTest(size=size):
                result = await StageHandlers(FakeModel(), RULES).spec(context(size=size))
                self.assertEqual(result['decision'], 'exclude')
                self.assertIn('size_normalization_unresolved', result['reason_codes'])
                self.assertNotIn('filtered_color_size_set_mismatch', result['reason_codes'])
                self.assertEqual(result['data']['color_size_consistency']['status'], 'unverifiable')
        ctx = context(['蓝色', '加绒'], size='XL')
        raw = ctx['sku']['result']['data']
        raw['specifications'][1]['options'].append({'option_id': 'unknown', 'value': '未知尺码'})
        raw['skus'][1]['option_ids'][-1] = 'unknown'
        result = await StageHandlers(FakeModel(), RULES).spec(ctx)
        self.assertEqual(result['decision'], 'pass')
        self.assertEqual(result['data']['color_size_consistency']['retained_sku_ids'], ['s0'])

    async def test_original_unsupported_not_erased_by_warm_filter(self):
        for text, code in [('28', 'filtered_numeric_size'), ('均码', 'filtered_one_size'),
                           ('170/88A', 'filtered_size_designation'), ('L-XL', 'filtered_combined_size')]:
            output = await StageHandlers(FakeModel(), RULES).spec(context(['加绒'], size=text))
            self.assertIn(code, output['reason_codes'])
            self.assertEqual(output['decision'], 'exclude')

    async def test_v4_boundary_and_no_shift(self):
        from selection_pipeline.stages import RULE_VERSION
        for size in ['S', 'M', 'L', 'XL', 'XXL', '2XL', 'XS', 'XXS', '3XS', '3XL', '99XL']:
            with self.subTest(size=size):
                output = await StageHandlers(FakeModel(), RULES).spec(context(size=size))
                data = output['data']
                self.assertEqual(data['rule_version'], 'text-business-v4-s-to-2xl')
                self.assertEqual(data['variant_filter']['rule_version'], RULE_VERSION)
                allowed = size in ['S', 'M', 'L', 'XL', 'XXL', '2XL']
                self.assertEqual(output['decision'], 'pass' if allowed else 'exclude')
                decision = data['variant_filter']['size_decisions'][0]
                self.assertEqual(decision['raw'], size)
                self.assertEqual(decision['keep'], allowed)
                self.assertEqual(decision['final'], ('2XL' if size == 'XXL' else size) if allowed else None)
                self.assertEqual(len(data['variant_filter']['removed_colors']), 0 if allowed else 1)
                self.assertEqual(len(data['retained_spec']['sales_skus']), 1 if allowed else 0)
                if allowed:
                    self.assertEqual(data['retained_spec']['options'][-1]['normalized_size'], decision['final'])

    async def test_warm_and_outside_have_both_trace_reasons(self):
        output = await StageHandlers(FakeModel(), RULES).spec(context(['加绒', '蓝色'], size='3XL'))
        filtering = output['data']['variant_filter']
        self.assertEqual(filtering['retained_sku_ids'], [])
        first = next(row for row in filtering['excluded_skus'] if row['sku_id'] == 's0')
        self.assertEqual(set(first['reason_codes']), {'filtered_fleece_variant', 'filtered_size_out_of_range'})
        self.assertEqual(set(first['matched_option_ids']), {'o0', 'size-xl'})
        self.assertEqual(len(filtering['removed_colors']), 2)

    async def test_full_evidence_persists_and_summary_stays_light(self):
        from selection_pipeline.storage import Storage
        ctx = context(['蓝色', '黑色'], size='XXL(建议120斤)')
        result = await StageHandlers(FakeModel(), RULES).spec(ctx)
        store = Storage(':memory:')
        self.addCleanup(store.close)
        batch = store.flow_enqueue([{'product_id': '123'}], RULES)
        store.flow_finish(store.flow_claim('sku', batch), ctx['sku'])
        task = store.flow_claim('spec', batch)
        store.flow_finish(task, result)
        saved = store.flow_task(task['id'])['result']['data']['color_size_consistency']
        self.assertEqual(saved, result['data']['color_size_consistency'])
        self.assertEqual(saved['normalization'][0]['raw'], 'XXL(建议120斤)')
        self.assertEqual(saved['normalization'][0]['norm'], '2XL')
        summary = store.flow_products(batch)[0]['summary']['spec']['data']['color_size_consistency']
        self.assertEqual(summary['colors'][0]['normalized_sizes'], ['2XL'])
        self.assertEqual(summary['colors'][0]['color_option_id'], 'o0')
        self.assertNotIn('normalization', summary)
        self.assertNotIn('sku_ids', summary['colors'][0])
        self.assertFalse(store.flow_finish(task, result))

    async def test_all_fleece_excluded(self):
        result = await StageHandlers(FakeModel(), RULES).spec(context(['加绒']))
        self.assertEqual(result['decision'], 'exclude')
        self.assertIn('filtered_no_retained_skus', result['reason_codes'])

    async def test_title_fallback_no_images(self):
        for title in ['', '非跨境 非大码', '宽松oversize', '跨境 大码']:
            for fail in [False, True]:
                with self.subTest(title=title, fail=fail):
                    model = FakeModel(fail=fail)
                    result = await StageHandlers(model, RULES).title(context(title=title))
                    self.assertEqual(result['decision'], 'pass')
                    self.assertIsNotNone(result['data']['combination'])
                    self.assertTrue(all(type(row['value']) is bool for row in result['data']['dimensions'].values()))

    async def test_invalid_model_response_fallback(self):
        model = FakeModel(response={'reason': '错误枚举', 'evidence': [], 'cross_border': 'true'})
        result = await StageHandlers(model, RULES).title(context())
        self.assertEqual(result['decision'], 'pass')
        self.assertEqual(result['data']['combination'], '普通')

    async def test_category_uses_title_after_warm_filter(self):
        model = FakeModel()
        handlers = StageHandlers(model, RULES)
        ctx = context(['加绒', '常规'], title='过膝牛仔裤裙')
        ctx['spec'] = await handlers.spec(ctx)
        ctx['title'] = {'decision': 'review'}
        result = await handlers.category(ctx)
        self.assertEqual(result['decision'], 'pass')
        self.assertEqual(result['data']['category'], 'long_pants')
        self.assertFalse(model.calls)

    async def test_category_never_blank_even_excluded(self):
        handlers = StageHandlers(FakeModel(), RULES)
        for decision in ['pass', 'review', 'exclude']:
            ctx = context(title='')
            ctx['spec'] = {'decision': decision}
            result = await handlers.category(ctx)
            self.assertEqual(result['data']['category'], 'long_pants')
            self.assertIn('fallback_category_long_pants', result['reason_codes'])
            self.assertEqual(result['decision'], 'exclude' if decision == 'exclude' else 'pass')


if __name__ == '__main__':
    unittest.main()
