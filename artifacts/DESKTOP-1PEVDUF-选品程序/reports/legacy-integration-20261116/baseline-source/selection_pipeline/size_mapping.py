"""独立尺码派生审计；不写SKU、不选模板、不按标题自动启用滑档。"""

from copy import deepcopy
import re


class SizeMappingError(ValueError):
    def __init__(self, code, evidence):
        self.code = code
        self.evidence = deepcopy(evidence)
        super().__init__('尺码映射拒绝：' + code)


def _rank(value):
    if not isinstance(value, str):
        return None
    text = value.strip().upper()
    if text in ('S', 'M', 'L'):
        return ('S', 'M', 'L').index(text)
    match = re.fullmatch(r'(X+)(S|L)', text)
    if match:
        count = len(match[1])
        return -count if match[2] == 'S' else count + 2
    match = re.fullmatch(r'([2-9]|[1-9][0-9]+)X(S|L)', text)
    if match:
        count = int(match[1])
        return -count if match[2] == 'S' else count + 2
    return None


def _label(rank):
    if rank < 0:
        return 'XS' if rank == -1 else f'{-rank}XS'
    return ('S', 'M', 'L', 'XL')[rank] if rank <= 3 else f'{rank - 2}XL'


def derive_size_mapping(color_sizes, *, policy='preserve'):
    """由完整各色原码集合派生映射；先拒绝不一致，再执行显式策略。

    color_sizes为{颜色身份: 原码列表}。同色不能有重复或同档别名冲突；
    不同颜色允许用不同别名表达同一档位，每个来源均单独留档。
    preserve仅规范同档拼写；shift_min_to_s才允许整体下移，不补断档。
    """
    evidence = {'policy': policy, 'source_color_sizes': deepcopy(color_sizes)}
    if policy not in ('preserve', 'shift_min_to_s'):
        raise SizeMappingError('unsupported_policy', evidence)
    if (not isinstance(color_sizes, dict) or not color_sizes
            or any(not isinstance(key, str) or not key.strip() for key in color_sizes)):
        raise SizeMappingError('invalid_color_sizes', evidence)
    parsed = {}
    for color, sizes in color_sizes.items():
        if not isinstance(sizes, (list, tuple)) or not sizes:
            raise SizeMappingError('empty_or_invalid_color_sizes', dict(evidence, color=color))
        ranks = []
        for index, size in enumerate(sizes):
            rank = _rank(size)
            if rank is None:
                raise SizeMappingError('unrecognized_size', dict(evidence, color=color, index=index, raw=size))
            if rank in ranks:
                raise SizeMappingError('many_to_one_source', dict(evidence, color=color, index=index, raw=size,
                                                                 canonical=_label(rank)))
            ranks.append(rank)
        parsed[color] = ranks
    first = next(iter(parsed.values()))
    if any(set(ranks) != set(first) for ranks in parsed.values()):
        raise SizeMappingError('color_size_set_mismatch', dict(evidence, normalized_color_sizes={
            color: [_label(rank) for rank in sorted(ranks)] for color, ranks in parsed.items()}))
    ranks = sorted(first)
    shift = max(ranks[0], 0) if policy == 'shift_min_to_s' else 0
    entries = [dict(color_id=color, source_index=index, source=source,
                    canonical_source=_label(rank), source_rank=rank,
                    target=_label(rank - shift), target_rank=rank - shift)
               for color, sizes in color_sizes.items()
               for index, (source, rank) in enumerate(zip(sizes, parsed[color]))]
    return {'policy': policy, 'source_sizes': [_label(rank) for rank in ranks],
            'target_sizes': [_label(rank - shift) for rank in ranks],
            'shift': shift, 'mapping': {_label(rank): _label(rank - shift) for rank in ranks},
            'entries': entries,
            'provenance': {'rule_version': 'standard-size-derived-v1',
                           'algorithm_reference': '1688imagesearch/src/product_sku/size_range.py:5-50',
                           'color_consistency': 'equal_complete_normalized_sets',
                           'intersection_used': False, 'source_mutated': False,
                           'source_color_sizes': deepcopy(color_sizes)}}
