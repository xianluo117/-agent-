"""环境变量与运行配置。"""

import os
import json
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit


HTTP_USER_AGENT = 'SelectionPipeline/0.1 (automated API client)'


def load_env(path='.env'):
    """加载简单的 .env；已存在的环境变量（包括空值）保持不变。"""
    source = Path(path)
    if not source.exists():
        return
    values = {}
    for line in source.read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if line.startswith('export ') or line.startswith('export\t'):
            line = line[6:].lstrip()
        name, separator, value = line.partition('=')
        name = name.strip()
        if not separator or not name.isidentifier():
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] in ('"', "'") and value[-1] == value[0]:
            value = value[1:-1]
        values[name] = value
    for name, value in values.items():
        os.environ.setdefault(name, value)


def _env(name, default=''):
    return field(default_factory=lambda: os.environ.get(name, default))


def _number(name, default, converter):
    def read():
        try:
            value = os.environ.get(name, '').strip()
            return converter(value) if value else default
        except ValueError:
            raise ValueError(f'{name} 必须是有效数字') from None
    return field(default_factory=read)


@dataclass
class Settings:
    vision_base_url: str = _env('VISION_API_BASE_URL')
    vision_api_key: str = field(
        default_factory=lambda: os.environ.get('VISION_API_KEY', ''), repr=False
    )
    vision_model: str = _env('VISION_MODEL')
    vision_concurrency: int = _number('VISION_CONCURRENCY', 4, int)
    pipeline_concurrency: int = _number('PIPELINE_CONCURRENCY', 4, int)
    sku_concurrency: int | None = _number('SKU_CONCURRENCY', None, int)
    spec_concurrency: int | None = _number('SPEC_CONCURRENCY', None, int)
    title_concurrency: int | None = _number('TITLE_CONCURRENCY', None, int)
    category_concurrency: int | None = _number('CATEGORY_CONCURRENCY', None, int)
    sku_submit_concurrency: int = _number('SKU_SUBMIT_CONCURRENCY', 1, int)
    http_workers: int = _number('HTTP_WORKERS', 32, int)
    vision_timeout: float = _number('VISION_TIMEOUT', 60, float)
    sku_poll_interval: float = _number('SKU_POLL_INTERVAL', 3, float)
    sku_max_polls: int = _number('SKU_MAX_POLLS', 200, int)
    sku_timeout: float = _number('SKU_TIMEOUT', 30, float)
    lark_cli_path: str = _env('LARK_CLI_PATH')
    raw_base_token: str = field(
        default_factory=lambda: os.environ.get('FEISHU_RAW_BASE_TOKEN', ''), repr=False
    )
    raw_table_id: str = _env('FEISHU_RAW_TABLE_ID')
    analysis_base_token: str = field(
        default_factory=lambda: os.environ.get('FEISHU_ANALYSIS_BASE_TOKEN', ''),
        repr=False,
    )
    analysis_table_id: str = _env('FEISHU_ANALYSIS_TABLE_ID')
    history_table_id: str = _env('FEISHU_HISTORY_TABLE_ID')
    # 可选 JSON 数组：table_id 字符串或含 base_token/table_id 的对象。
    analysis_shards: str = _env('FEISHU_ANALYSIS_SHARDS')
    history_shards: str = _env('FEISHU_HISTORY_SHARDS')
    feishu_sync_batch_size: int = _number('FEISHU_SYNC_BATCH_SIZE', 100, int)
    feishu_sync_flush_seconds: float = _number('FEISHU_SYNC_FLUSH_SECONDS', 60, float)
    # 用户授权的单表预算，不代表平台事实；0 仍禁止新增。
    feishu_product_capacity: int = _number('FEISHU_PRODUCT_CAPACITY', 2000, int)
    feishu_history_capacity: int = _number('FEISHU_HISTORY_CAPACITY', 2000, int)
    feishu_candidate_capacity: int = _number('FEISHU_CANDIDATE_CAPACITY', 2000, int)
    feishu_candidate_mirror: bool = field(default_factory=lambda: os.environ.get(
        'FEISHU_CANDIDATE_MIRROR', 'true').lower() not in ('0', 'false', 'no'))

    # 默认永久保留回执；只允许调整总量预算，不提供删除开关。
    feishu_receipt_max_bytes: int = _number('FEISHU_RECEIPT_MAX_BYTES', 1024 ** 3, int)

    def validate_sync(self):
        if type(self.feishu_receipt_max_bytes) is not int or self.feishu_receipt_max_bytes <= 0:
            raise ValueError('FEISHU_RECEIPT_MAX_BYTES 必须是正整数；回执默认保留')
        if type(self.feishu_sync_batch_size) is not int or self.feishu_sync_batch_size < 1:
            raise ValueError('FEISHU_SYNC_BATCH_SIZE 必须是正整数')
        if (type(self.feishu_sync_flush_seconds) not in (int, float)
                or not 0 < self.feishu_sync_flush_seconds < float('inf')):
            raise ValueError('FEISHU_SYNC_FLUSH_SECONDS 必须是有限正数')
        for name in ('feishu_product_capacity', 'feishu_history_capacity'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 0:
                raise ValueError('飞书容量必须是非负整数，0 禁止新增')
        self.shard_routes('product')
        self.shard_routes('event')

    def shard_routes(self, kind):
        value = self.analysis_shards if kind == 'product' else self.history_shards
        try:
            items = json.loads(value) if value.strip() else []
        except (ValueError, AttributeError):
            raise ValueError('飞书 shards 必须是 JSON 数组') from None
        if not isinstance(items, list):
            raise ValueError('飞书 shards 必须是 JSON 数组')
        routes = []
        for item in items:
            route = ({'table_id': item, 'base_token': self.analysis_base_token}
                     if isinstance(item, str) else dict(item) if isinstance(item, dict) else {})
            route.setdefault('base_token', self.analysis_base_token)
            if (any(not isinstance(route.get(name), str) or not route[name].strip()
                    for name in ('base_token', 'table_id'))
                    or route['base_token'] != self.analysis_base_token):
                raise ValueError('分表必须指定有效 table_id 且位于已配置的分析 Base')
            if route not in routes:
                routes.append({name: route[name] for name in ('base_token', 'table_id')})
        return routes
    keyword_table_id: str = _env('FEISHU_KEYWORD_TABLE_ID', 'tbl2sIoMU5WaHFh1')

    def __post_init__(self):
        if not self.analysis_base_token:
            self.analysis_base_token = self.raw_base_token

    @classmethod
    def from_env(cls):
        """从当前环境创建配置；读取 .env 需显式调用 load_env。"""
        return cls()

    def validate_concurrency(self):
        """仅校验并发配置：正整数无上限，阶段 None 表示继承流水线。"""
        optional = ('sku_concurrency', 'spec_concurrency',
                    'title_concurrency', 'category_concurrency')
        for name in ('pipeline_concurrency', *optional, 'sku_submit_concurrency',
                     'http_workers', 'vision_concurrency'):
            value = getattr(self, name)
            if name in optional and value is None:
                continue
            if type(value) is not int or value <= 0:
                raise ValueError(f'{name.upper()} 必须是正整数')

    def flow_limits(self):
        """校验全部并发配置并返回四阶段继承后的有效并发数。"""
        self.validate_concurrency()
        return {
            stage: (self.pipeline_concurrency if value is None else value)
            for stage in ('sku', 'spec', 'title', 'category')
            for value in (getattr(self, f'{stage}_concurrency'),)
        }

    def validate(self, require_feishu=False):
        required = {
            'VISION_API_BASE_URL': self.vision_base_url,
            'VISION_API_KEY': self.vision_api_key,
            'VISION_MODEL': self.vision_model,
        }
        if require_feishu:
            required.update({
                'FEISHU_RAW_BASE_TOKEN': self.raw_base_token,
                'FEISHU_RAW_TABLE_ID': self.raw_table_id,
                'FEISHU_ANALYSIS_BASE_TOKEN': self.analysis_base_token,
                'FEISHU_ANALYSIS_TABLE_ID': self.analysis_table_id,
                'FEISHU_HISTORY_TABLE_ID': self.history_table_id,
                'FEISHU_KEYWORD_TABLE_ID': self.keyword_table_id,
            })
        missing = [name for name, value in required.items() if not value.strip()]
        if missing:
            raise ValueError('缺少配置：' + ', '.join(missing))
        try:
            url = urlsplit(self.vision_base_url)
            port = url.port
            valid = (
                bool(url.hostname)
                and url.username is None and url.password is None
                and not url.query and not url.fragment
                and not any(c.isspace() or ord(c) < 32 for c in self.vision_base_url)
                and (url.scheme == 'https' or (
                    url.scheme == 'http'
                    and url.hostname in ('localhost', '127.0.0.1', '::1')
                ))
                and (port is None or port > 0)
            )
        except ValueError:
            valid = False
        if not valid:
            raise ValueError('VISION_API_BASE_URL 必须是无凭据、查询或片段的 HTTPS URL；HTTP 仅允许本机')
        if '\r' in self.vision_api_key or '\n' in self.vision_api_key:
            raise ValueError('VISION_API_KEY 不允许包含换行')
        self.validate_concurrency()
        if not isinstance(self.sku_max_polls, int) or self.sku_max_polls < 1:
            raise ValueError('SKU_MAX_POLLS 必须是正整数')
        if not 0 < self.vision_timeout < float('inf'):
            raise ValueError('VISION_TIMEOUT 必须是有限正数')
        if not 0 < self.sku_poll_interval < float('inf') or not 0 < self.sku_timeout < float('inf'):
            raise ValueError('SKU_POLL_INTERVAL 和 SKU_TIMEOUT 必须是有限正数')
