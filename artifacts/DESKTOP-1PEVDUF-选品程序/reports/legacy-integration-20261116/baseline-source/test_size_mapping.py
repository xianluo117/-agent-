"""独立尺码派生的离线测试，不连接生产流水线。"""

from copy import deepcopy
import unittest

from selection_pipeline.size_mapping import SizeMappingError, derive_size_mapping


class SizeMappingTests(unittest.TestCase):
    def test_real_upstream_sequences(self):
        cases = [
            (['3XL', '4XL', '5XL', '6XL'], ['S', 'M', 'L', 'XL']),
            (['L', 'XL', '2XL', '3XL', '4XL', '5XL', '6XL'],
             ['S', 'M', 'L', 'XL', '2XL', '3XL', '4XL']),
            (['S', 'M', 'L', 'XL', '2XL', '3XL', '6XL'],
             ['S', 'M', 'L', 'XL', '2XL', '3XL', '6XL']),
            (['6XL'], ['S']),
            (['2XL', 'L'], ['S', 'L']),
            (['10XL', '9XL'], ['S', 'M']),
            (['L', 'XS', 'S'], ['XS', 'S', 'L']),
            (['XXS', 'XS', 'S'], ['2XS', 'XS', 'S']),
        ]
        for source, target in cases:
            with self.subTest(source=source):
                data = {'blue': source, 'red': list(reversed(source))}
                before = deepcopy(data)
                result = derive_size_mapping(data, policy='shift_min_to_s')
                self.assertEqual(result['target_sizes'], target)
                self.assertEqual(data, before)
                self.assertEqual(len(result['entries']), len(source) * 2)
                self.assertFalse(result['provenance']['intersection_used'])

    def test_default_never_shifts_and_preserves_source_aliases(self):
        data = {'blue': [' xxl ', '3XL', '6XL'], 'red': ['2XL', 'XXXL', 'XXXXXXL']}
        result = derive_size_mapping(data)
        self.assertEqual(result['policy'], 'preserve')
        self.assertEqual(result['shift'], 0)
        self.assertEqual(result['target_sizes'], ['2XL', '3XL', '6XL'])
        self.assertEqual(result['entries'][0]['source'], ' xxl ')
        self.assertEqual(result['entries'][0]['target'], '2XL')
        self.assertEqual(result['provenance']['source_color_sizes'], data)
        result['provenance']['source_color_sizes']['blue'].clear()
        self.assertEqual(len(data['blue']), 3)

    def test_explicit_shift_mapping_and_provenance(self):
        result = derive_size_mapping({'blue': ['3XL', '6XL']}, policy='shift_min_to_s')
        self.assertEqual(result['mapping'], {'3XL': 'S', '6XL': 'XL'})
        self.assertEqual(result['shift'], 5)
        self.assertEqual([entry['source_rank'] for entry in result['entries']], [5, 8])
        self.assertEqual([entry['target_rank'] for entry in result['entries']], [0, 3])

    def test_inconsistent_colors_rejected_without_intersection(self):
        data = {'blue': ['M', 'L', '2XL'], 'red': ['L', '2XL', '3XL']}
        for policy in ('preserve', 'shift_min_to_s'):
            with self.assertRaises(SizeMappingError) as caught:
                derive_size_mapping(data, policy=policy)
            self.assertEqual(caught.exception.code, 'color_size_set_mismatch')
            self.assertEqual(caught.exception.evidence['source_color_sizes'], data)

    def test_rejects_unknown_nonstandard_and_many_to_one(self):
        for sizes, code in [(['XL(120斤)'], 'unrecognized_size'),
                            (['均码'], 'unrecognized_size'), (['38'], 'unrecognized_size'),
                            (['S/M'], 'unrecognized_size'), (['1XL'], 'unrecognized_size'),
                            (['02XL'], 'unrecognized_size'), ([None], 'unrecognized_size'),
                            (['XXL', '2XL'], 'many_to_one_source'),
                            (['S', 'S'], 'many_to_one_source'),
                            ([], 'empty_or_invalid_color_sizes')]:
            with self.subTest(sizes=sizes):
                with self.assertRaises(SizeMappingError) as caught:
                    derive_size_mapping({'blue': sizes})
                self.assertEqual(caught.exception.code, code)
                self.assertEqual(caught.exception.evidence['source_color_sizes'], {'blue': sizes})

    def test_invalid_policy_and_missing_colors(self):
        for data, policy, code in [({}, 'preserve', 'invalid_color_sizes'),
                                   ({'blue': ['L']}, 'automatic', 'unsupported_policy')]:
            with self.assertRaises(SizeMappingError) as caught:
                derive_size_mapping(data, policy=policy)
            self.assertEqual(caught.exception.code, code)


if __name__ == '__main__':
    unittest.main()
