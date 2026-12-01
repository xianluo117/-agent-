"""飞书 CLI 同步适配器；实例化不执行命令，所有远端操作由调用方显式触发。"""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from datetime import datetime, timezone
import threading
from uuid import uuid4


SIZE_FIELDS = [
    {'name': name, 'type': 'text'} for name in
    ('原始尺码（按颜色）', '保留尺码（按颜色）', '尺码证据')
]


PRODUCT_FIELDS = [
    {'name': name, 'type': 'text'} for name in (
        '产品键', '商品ID', '来源平台', '商品链接', '原标题', '原始记录ID',
        '主图链接', '最近批次', '规则版本', '采集完整性',
        '本期状态', '当前阶段', '原因码', '说明', '跨境标签', '大码标签',
        '标题组合', '产品分类', '尺码问题', 'SKU快照', '运行版本', '更新时间',
        '侵权检查', '人工决定', '人工备注',
    )
] + SIZE_FIELDS
HISTORY_FIELDS = [
    {'name': name, 'type': 'text'} for name in (
        '事件ID', '产品键', '商品ID', '批次', '阶段', '状态', '判断', '说明',
        '证据', '输入版本', '尝试次数', '发生时间',
    )
]


class FeishuError(RuntimeError):
    """不包含原始 stdout、stderr 或命令参数的安全错误。"""


def _text(value):
    if value is None:
        return ''
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def _fields(row):
    return row['fields'] if isinstance(row.get('fields'), dict) else row


class Feishu:
    def __init__(self, settings):
        self.settings = settings
        self.cwd = Path.cwd().resolve()
        self.timeout = getattr(settings, 'lark_cli_timeout', 120)
        self.analysis_table_id = getattr(settings, 'analysis_table_id', '')
        self.history_table_id = getattr(settings, 'history_table_id', '')
        self._cli = None
        self._storage = None
        self._unknown_tables = set()
        self._receipt_directory = None

    def _resolve_cli(self):
        configured = str(getattr(self.settings, 'lark_cli_path', '') or '')
        # 旧配置默认值 lark 不是该 CLI 的可靠名称，不据此猜测可执行文件。
        if configured and configured != 'lark':
            candidate = Path(configured).expanduser()
            if candidate.is_file():
                return str(candidate.resolve())
            found = shutil.which(configured)
            if found:
                return found
            raise FeishuError('配置的飞书 CLI 不存在')
        found = shutil.which('lark-cli')
        if found:
            return found
        if os.name == 'nt':
            bundled = Path.home() / '.workbuddy/binaries/node/cli-connector-packages/node_modules/@larksuite/cli/bin/lark-cli.exe'
            if bundled.is_file():
                return str(bundled)
        raise FeishuError('未找到飞书命令程序，请设置 LARK_CLI_PATH')

    def _safe_message(self, message):
        text = str(message)
        for name, value in vars(self.settings).items() if hasattr(self.settings, '__dict__') else ():
            if any(part in name.lower() for part in ('token', 'secret', 'password', 'api_key')):
                if isinstance(value, str) and value:
                    text = text.replace(value, '[已隐藏]')
        text = re.sub(r'https?://\S+', '[链接已隐藏]', text, flags=re.I)
        text = re.sub(r'(?i)\bBearer\s+\S+', 'Bearer [已隐藏]', text)
        text = re.sub(
            r'(?i)([\w-]*(?:token|secret|password|api[_-]?key|authorization)[\w-]*'
            r'[\s\"\x27]*[:=][\s\"\x27]*)([^\s,;\"\x27}]+)',
            r'\1[已隐藏]', text,
        )
        text = re.sub(r'\b[A-Za-z0-9_-]{24,}\b', '[已隐藏]', text)
        return ' '.join(text.split())[:240]

    def run(self, args):
        """以 argv 调用 CLI，仅接受 ok=true 信封并返回 data，不自动重试。"""
        if self._cli is None:
            self._cli = self._resolve_cli()
        try:
            result = subprocess.run(
                [self._cli, *map(str, args)], cwd=self.cwd,
                capture_output=True, encoding='utf-8', errors='replace',
                timeout=self.timeout, shell=False,
            )
        except subprocess.TimeoutExpired:
            raise FeishuError('飞书 CLI 超时；写入结果可能未知，请读回核对后再同步') from None
        except OSError:
            raise FeishuError('无法启动飞书 CLI') from None
        envelopes = []
        for output in (result.stdout, result.stderr):
            try:
                envelope = json.loads(output.lstrip('\ufeff'))
            except (ValueError, AttributeError):
                continue
            if isinstance(envelope, dict):
                envelopes.append(envelope)
        if result.returncode == 0:
            for envelope in envelopes[:1]:
                if envelope.get('ok') is True:
                    return envelope.get('data')
                # NDJSON 导出直接返回 manifest，不包裹 ok/data 信封。
                if envelope.get('manifest_version') == 'v1' and envelope.get('format') == 'ndjson':
                    return envelope
        for envelope in envelopes:
            error = envelope.get('error')
            if isinstance(error, dict) and error.get('message'):
                message = self._safe_message(error['message'])
                raise FeishuError('飞书 CLI 失败：' + (message or '请求未成功'))
        raise FeishuError('飞书 CLI 未返回有效成功信封（退出码 %s）' % result.returncode)

    def _args(self, command, base_token=None, table_id=None):
        token = base_token or getattr(self.settings, 'analysis_base_token', '')
        if not token:
            raise FeishuError('缺少 Base token')
        args = ['base', command, '--base-token', token, '--as', 'user']
        if table_id:
            args.extend(['--table-id', table_id])
        return args

    def _artifact_dir(self):
        # 回执含业务数据，仅保留本地；每个实例独立目录，绝不清理历史文件。
        if self._receipt_directory is None:
            root = self.cwd / '.selection_pipeline' / 'sync-receipts'
            root.mkdir(parents=True, exist_ok=True)
            path = root / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S') + '-' + uuid4().hex)
            path.mkdir(mode=0o700)
            self._receipt_directory = path
        return self._receipt_directory

    @staticmethod
    def _receipt_bytes(root):
        # 跨实例累计请求 JSON、导出 NDJSON 及其 manifest，不计同目录的数据库备份。
        return sum(path.stat().st_size for path in root.rglob('feishu-*')
                   if path.is_file() and path.suffix in ('.json', '.ndjson'))

    def _receipt_path(self, suffix, reserve_bytes=0):
        directory = self._artifact_dir()
        used = self._receipt_bytes(directory.parent)
        budget = getattr(self.settings, 'feishu_receipt_max_bytes', 1024 ** 3)
        if type(budget) is not int or budget <= 0 or used + reserve_bytes > budget:
            raise FeishuError('本地回执总量达到写前预算，停止同步并保留 outbox；不清理旧文件'
                              f'（回执已用={used} 字节，预算={budget} 字节，预留={reserve_bytes} 字节）')
        path = directory / ('feishu-' + uuid4().hex + suffix)
        if path.exists() or path.with_suffix('.manifest.json').exists():
            raise FeishuError('回执文件名冲突，拒绝复用残留文件')
        return path

    def _json_run(self, args, value, flag='--json'):
        payload = json.dumps(value, ensure_ascii=False)
        path = self._receipt_path('.json', len(payload.encode('utf-8')))
        with path.open('x', encoding='utf-8') as stream:
            stream.write(payload)
        relative = path.relative_to(self.cwd).as_posix()
        return self.run([*args, flag, '@' + relative])

    @staticmethod
    def _items(data, key):
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            items = data.get(key, data.get('items', []))
            if isinstance(items, list):
                return items
        raise FeishuError('飞书 CLI 列表响应格式无效')

    def read_records(self, table_id, fields, base_token=None, limit=None):
        """最小字段投影；仅使用 manifest.next_offset 翻页，不把页数当行数。"""
        fields = list(fields)
        if not table_id or not fields:
            raise ValueError('table_id 与 fields 不能为空')
        if limit is not None and (isinstance(limit, bool) or not isinstance(limit, int) or limit < 0):
            raise ValueError('limit 必须是非负整数或 None')
        rows, offset = [], 0
        while limit is None or len(rows) < limit:
            size = min(2000, limit - len(rows)) if limit is not None else 2000
            path = self._receipt_path('.ndjson', 16 * 1024 ** 2)
            args = self._args('+record-list', base_token, table_id)
            for field in fields:
                args.extend(['--field-id', field])
            args.extend(['--limit', size, '--offset', offset, '--format', 'ndjson',
                         '--output', path.relative_to(self.cwd).as_posix()])
            try:
                manifest = self.run(args)
                if not isinstance(manifest, dict):
                    raise FeishuError('缺少记录导出 manifest')
                count = manifest.get('records_count')
                page_count = manifest.get('page_count')
                more = manifest.get('has_more')
                if (type(count) is not int or count < 0 or type(page_count) is not int
                        or page_count < 0 or type(more) is not bool):
                    raise FeishuError('记录导出 manifest 分页字段无效')
                try:
                    with path.open(encoding='utf-8-sig') as stream:
                        page = [json.loads(line) for line in stream if line.strip()]
                except (OSError, ValueError):
                    raise FeishuError('无法读取有效 NDJSON 记录文件') from None
                if len(page) != count or any(not isinstance(row, dict) for row in page):
                    raise FeishuError('NDJSON 记录与 manifest 不一致')
                rows.extend(page[:size])
                if not more:
                    break
                next_offset = manifest.get('next_offset')
                if not count or type(next_offset) is not int or next_offset <= offset:
                    raise FeishuError('分页未推进，拒绝返回不完整结果')
                offset = next_offset
            except OSError:
                raise FeishuError('无法保留本地读取回执，停止同步') from None
        return rows

    def _schema_names(self, table_id, base_token):
        data = self.run(self._args('+field-list', base_token, table_id))
        items = self._items(data, 'fields')
        names = [item['name'] for item in items if isinstance(item, dict) and item.get('name')]
        if not names:
            raise FeishuError('无法取得真实字段名')
        # 候选镜像也通过此入口核验schema；只增补已识别机器表的三列。
        if (base_token == getattr(self.settings, 'analysis_base_token', None)
                and {'产品键', 'SKU快照', '原始记录ID'}.issubset(names)):
            missing = [field for field in SIZE_FIELDS if field['name'] not in names]
            if missing:
                marker = 'size-fields-v1:' + table_id
                if ((base_token, marker) in self._unknown_tables or
                        (self._storage and self._storage.table_creation_pending(base_token, marker))):
                    raise FeishuError('尺码字段创建结果未知；请先核对字段，禁止重复创建')
                self._unknown_tables.add((base_token, marker))
                if self._storage:
                    self._storage.start_table_creation(base_token, marker)
                self._json_run(self._args('+field-create', base_token, table_id), missing)
                for attempt in range(3):
                    if attempt:
                        threading.Event().wait(attempt)
                    data = self.run(self._args('+field-list', base_token, table_id))
                    names = [item['name'] for item in self._items(data, 'fields')
                             if isinstance(item, dict) and item.get('name')]
                    if all(field['name'] in names for field in SIZE_FIELDS):
                        break
                else:
                    raise FeishuError('新增尺码字段读回不一致；只重读，不重发创建')
        return names

    def keywords(self):
        """读取关键词表真实全部字段（现有八列）及系统 record_id，不猜列名。"""
        table = self.settings.keyword_table_id
        base = self.settings.raw_base_token
        rows = self.read_records(table, self._schema_names(table, base), base)
        return [dict(_fields(row), record_id=row['record_id']) for row in rows]

    def source_records(self, limit=None):
        """读取已核对的商品身份、标题和图文链接，不拉取无关的原始业务字段。"""
        table = self.settings.raw_table_id
        base = self.settings.raw_base_token
        fields = ['商品ID', '商品标题', '商品链接(点击下方链接可跳转)',
                  '主图链接(点击下方链接可跳转)']
        names = self._schema_names(table, base)
        if any(field not in names for field in fields):
            raise FeishuError('原始表字段已变化，请先核对商品字段映射')
        return self.read_records(table, fields, base, limit)

    def ensure_tables(self):
        """复用或创建总库及历史；已有机器表仅增补尺码证据列。"""
        data = self.run(self._args('+table-list'))
        tables = self._items(data, 'tables')
        if isinstance(data, dict) and data.get('has_more'):
            raise FeishuError('表清单不完整，拒绝创建以免重复')
        resolved = {}
        for attr, name, fields in (
            ('analysis_table_id', '产品总库', PRODUCT_FIELDS),
            ('history_table_id', '运行明细历史', HISTORY_FIELDS),
        ):
            configured = getattr(self, attr)
            if configured:
                table_id = configured
            else:
                matches = [table for table in tables if table.get('name') == name]
                if len(matches) > 1:
                    raise FeishuError('存在多个同名表，请显式配置 ' + attr)
                if matches:
                    table_id = matches[0].get('table_id', matches[0].get('id'))
                else:
                    # 首列即主字段；字段 JSON 使用文档中的 name/type 结构。
                    base = self.settings.analysis_base_token
                    if ((base, name) in self._unknown_tables or
                            (self._storage and self._storage.table_creation_pending(base, name))):
                        raise FeishuError('建表结果未知且尚未按名称找回，禁止重复创建')
                    self._unknown_tables.add((base, name))
                    if self._storage:
                        self._storage.start_table_creation(base, name)
                    try:
                        created = self._json_run(
                            [*self._args('+table-create'), '--name', name], fields, '--fields',
                        )
                    except FeishuError:
                        created = None
                    table_id = created.get('table_id', created.get('id')) if isinstance(created, dict) else None
                    if not table_id:
                        # 部分 CLI 版本创建成功只返回异步回执；重新列真实表，不重复创建。
                        refreshed = self._table_list()
                        found = [table for table in refreshed if table.get('name') == name]
                        if len(found) == 1:
                            table_id = found[0].get('table_id', found[0].get('id'))
            if not table_id:
                raise FeishuError('无法取得目标表 ID：' + name)
            names = self._schema_names(table_id, self.settings.analysis_base_token)
            if any(field['name'] not in names for field in fields):
                raise FeishuError('目标表缺少所需字段，请核对：' + name)
            setattr(self, attr, table_id)
            resolved[attr] = table_id
        return resolved

    def _require_table(self, attr):
        table_id = getattr(self, attr)
        if not table_id:
            raise FeishuError('请先调用 ensure_tables 或配置 ' + attr)
        return table_id

    def _remote_index(self, table_id, field, base_token=None):
        index = {}
        for row in self.read_records(table_id, [field], base_token):
            key = _text(_fields(row).get(field))
            record_id = row.get('record_id')
            if not key or not record_id:
                raise FeishuError('远端幂等键或 record_id 缺失，拒绝写入')
            if key in index:
                raise FeishuError('远端幂等键重复，拒绝写入')
            index[key] = record_id
        return index

    def _create(self, table_id, records, base_token=None):
        data = self._json_run(self._args('+record-batch-create', base_token, table_id),
                              {'create_records': records})
        ids = data.get('record_id_list') if isinstance(data, dict) else None
        if (not isinstance(ids, list) or len(ids) != len(records)
                or any(not isinstance(record_id, str) or not record_id for record_id in ids)
                or len(set(ids)) != len(ids)):
            raise FeishuError('新增返回 ID 不完整；请读回幂等键后再同步')
        return ids

    @staticmethod
    def _product_fields(product):
        summary = product.get('summary') or {}
        source = _fields(product.get('source') or {})
        title = (summary.get('title') or {}).get('data') or {}
        spec = (summary.get('spec') or {}).get('data') or {}
        category = (summary.get('category') or {}).get('data') or {}
        dimensions = title.get('dimensions') or {}
        # 温厚范围使用现有说明/规则版本字段，不新增业务表或写原始备份。
        filtering = spec.get('variant_filter') or {}
        notice = summary.get('reason') or ''
        versions = list(summary.get('rule_versions') or [])
        if filtering.get('rule_version'):
            notice += ('；规格范围：原销售%s，保留%s，温厚剔除%s，含混待核%s；'
                       '未标注不等于已证实无绒/未加厚，完整ID见规格任务%s' % (
                           filtering.get('original_sales_sku_count'), filtering.get('retained_sku_count'),
                           filtering.get('excluded_sku_count'), filtering.get('uncertain_sku_count'),
                           (summary.get('spec') or {}).get('task_id', '')))
            versions = list(dict.fromkeys(versions + [filtering['rule_version']]))
        # 原始字段未知时不猜测中文列名，只读取主程序可显式归一化的键。
        values = {
            '产品键': product['key'], '商品ID': product.get('product_id'),
            '来源平台': source.get('source_platform', product['key'].partition(':')[0]),
            '商品链接': source.get('product_url'), '原标题': source.get('title'),
            '原始记录ID': source.get('source_record_id'), '主图链接': source.get('main_image'),
            '最近批次': summary.get('batch_id'), '规则版本': versions,
            '采集完整性': summary.get('completeness'),
            '本期状态': {'candidate': '基础筛选候选（未做侵权审核）', 'excluded': '已排除',
                         'review': '待复核', 'failed': '技术失败', 'in_progress': '处理中'}.get(
                             summary.get('state'), summary.get('state')),
            '当前阶段': summary.get('stage'),
            '原因码': summary.get('reason_codes'), '说明': notice,
            '跨境标签': (dimensions.get('cross_border') or {}).get('value'),
            '大码标签': (dimensions.get('plus_size') or {}).get('value'),
            '标题组合': title.get('combination'),
            '产品分类': {'long_pants': '长裤', 'shorts': '短裤', 'other': '其他',
                         'unknown': '不确定'}.get(category.get('category'), category.get('category')),
            '尺码问题': spec.get('unsupported_sizes'), 'SKU快照': summary.get('sku_task_ref'),
            '运行版本': product.get('generation'), '更新时间': product.get('updated_at'),
        }
        evidence = product.get('size_evidence') or {
            'status': 'missing', 'reason_codes': ['missing_current_sku_evidence']}
        values['尺码证据'] = evidence
        # 缺证据时省略尺码列，避免清空已有记录；证据列明确本次不可验证。
        if evidence.get('status') == 'verified':
            values['原始尺码（按颜色）'] = evidence['colors']
            if 'retained_colors' in evidence:
                values['保留尺码（按颜色）'] = evidence['retained_colors']
        # 人工决定和人工备注永不进入机器更新；侵权字段仅在新增时写范围声明。
        return {key: _text(value) for key, value in values.items()}

    def _table_list(self):
        data = self.run(self._args('+table-list'))
        if isinstance(data, dict) and data.get('has_more'):
            raise FeishuError('表清单不完整，拒绝创建以免重复')
        return self._items(data, 'tables')

    def _shard_prefix(self, kind):
        attr = 'analysis_table_id' if kind == 'product' else 'history_table_id'
        return ('产品总库' if kind == 'product' else '运行明细历史') + '__' + self._require_table(attr) + '__分表_'

    def _shard_tables(self, kind):
        attr = 'analysis_table_id' if kind == 'product' else 'history_table_id'
        base = self.settings.analysis_base_token
        tables = [self._require_table(attr)]
        tables.extend(route['table_id'] for route in self.settings.shard_routes(kind))
        prefix = self._shard_prefix(kind)
        listed = self._table_list()
        names = {}
        for row in listed:
            name = row.get('name', '')
            if name.startswith(prefix) and re.fullmatch(r'[0-9]{4,}', name[len(prefix):]):
                names.setdefault(name, []).append(row.get('table_id', row.get('id')))
        for name in sorted(names):
            if len(names[name]) != 1 or not names[name][0]:
                raise FeishuError('分表名称不唯一或 ID 缺失，拒绝写入')
            tables.append(names[name][0])
        if self._storage:
            tables.extend(self._storage.remote_tables(kind, base))
        tables = list(dict.fromkeys(tables))
        fields = PRODUCT_FIELDS if kind == 'product' else HISTORY_FIELDS
        for table in tables:
            names = self._schema_names(table, base)
            if any(field['name'] not in names for field in fields):
                raise FeishuError('分表缺少所需字段，拒绝写入')
        return tables

    def _new_shard(self, kind, tables):
        prefix = self._shard_prefix(kind)
        listed = self._table_list()
        number = 1
        while True:
            name = prefix + '%04d' % number
            found = [row for row in listed if row.get('name') == name]
            if len(found) > 1:
                raise FeishuError('分表名称不唯一，拒绝创建')
            if found:
                table = found[0].get('table_id', found[0].get('id'))
                if table and table not in tables:
                    break
                number += 1
                continue
            base = self.settings.analysis_base_token
            if ((base, name) in self._unknown_tables or
                    (self._storage and self._storage.table_creation_pending(base, name))):
                raise FeishuError('分表创建结果未知且按名称尚未找回，禁止重复创建')
            self._unknown_tables.add((base, name))
            if self._storage:
                self._storage.start_table_creation(base, name)
            try:
                self._json_run([*self._args('+table-create'), '--name', name],
                               PRODUCT_FIELDS if kind == 'product' else HISTORY_FIELDS, '--fields')
            except FeishuError:
                # 超时或错误回执均可能已经创建；只按名称找回，不重发创建。
                pass
            found = [row for row in self._table_list() if row.get('name') == name]
            if len(found) != 1:
                raise FeishuError('分表创建结果未知；需按名称找回，禁止重复创建')
            table = found[0].get('table_id', found[0].get('id'))
            break
        if not table:
            raise FeishuError('无法取得分表 ID')
        fields = PRODUCT_FIELDS if kind == 'product' else HISTORY_FIELDS
        names = self._schema_names(table, self.settings.analysis_base_token)
        if any(field['name'] not in names for field in fields):
            raise FeishuError('新分表字段不完整，拒绝写入')
        return table

    def _all_routes(self, kind):
        tables = self._shard_tables(kind)
        routes, counts = {}, {}
        field = '产品键' if kind == 'product' else '事件ID'
        for table in tables:
            index = self._remote_index(table, field)
            counts[table] = len(index)
            for key, record_id in index.items():
                if key in routes:
                    raise FeishuError('跨分表幂等键重复，拒绝写入')
                routes[key] = {'base_token': self.settings.analysis_base_token,
                               'table_id': table, 'record_id': record_id}
        return routes, counts

    def _allocate(self, kind, pending, counts):
        capacity = getattr(self.settings, 'feishu_product_capacity' if kind == 'product'
                           else 'feishu_history_capacity', 2000)
        if pending:
            self._check_capacity(kind, 0, 1)
        while pending:
            table = next((table for table, count in counts.items() if count < capacity), None)
            if table is None:
                table = self._new_shard(kind, counts)
                counts[table] = len(self._remote_index(table, '产品键' if kind == 'product' else '事件ID'))
                if counts[table] >= capacity:
                    continue
            size = min(200, capacity - counts[table], len(pending))
            batch, pending = pending[:size], pending[size:]
            yield table, batch
            counts[table] += size

    def sync_products(self, products, route_lookup=None, route_save=None):
        """返回 {产品键: record_id}；lookup 兼容旧 ID 或完整路由，save 保留旧签名。"""
        if not products:
            return {}
        table = self._require_table('analysis_table_id')
        products_by_key = {}
        for product in products:
            key = product.get('key')
            if not isinstance(key, str) or not key:
                raise ValueError('产品 key 必须是非空字符串')
            products_by_key[key] = product
        remote, counts = self._all_routes('product')
        routes, creates, updates = {}, [], {}
        for key, product in products_by_key.items():
            known = route_lookup(key) if route_lookup else None
            actual = remote.get(key)
            if isinstance(known, str):
                known = {'base_token': self.settings.analysis_base_token,
                         'table_id': table, 'record_id': known}
            if known and known != actual:
                raise FeishuError('产品路由与远端幂等键不一致，拒绝覆盖')
            if actual:
                routes[key] = actual
                updates.setdefault(actual['table_id'], []).append(
                    (actual['record_id'], self._product_fields(product)))
            else:
                creates.append(product)
        for target, records in updates.items():
            for start in range(0, len(records), 200):
                batch = dict(records[start:start + 200])
                receipt = self._json_run(self._args('+record-batch-update', table_id=target),
                                         {'update_records': batch})
                if isinstance(receipt, dict) and (receipt.get('ignored_fields') or receipt.get('failed_records')):
                    raise FeishuError('部分更新字段未确认，保留待同步项')
                self._verify_updates(target, batch)
        for target, batch in self._allocate('product', creates, counts):
            records = [dict(self._product_fields(product), 侵权检查='暂缓／未评估') for product in batch]
            ids = self._create(target, records)
            self._verify_updates(target, dict(zip(ids, records)))
            for product, record_id in zip(batch, ids):
                routes[product['key']] = {'base_token': self.settings.analysis_base_token,
                                          'table_id': target, 'record_id': record_id}
                if route_save:
                    route_save(product['key'], record_id)
                if self._storage:
                    self._storage.save_remote_route('product', product['key'], routes[product['key']])
        if self._storage:
            for key, route in routes.items():
                self._storage.save_remote_route('product', key, route)
        return {key: route['record_id'] for key, route in routes.items()}

    def _verify_updates(self, table, expected):
        args = self._args('+record-get', table_id=table)
        for record_id in expected:
            args.extend(['--record-id', record_id])
        for field in dict.fromkeys(field for fields in expected.values() for field in fields):
            args.extend(['--field-id', field])
        try:
            for attempt in range(3):
                # 异步写入可能暂不可见；仅重读，不重发写入或放宽字段比较。
                if attempt:
                    threading.Event().wait(attempt)
                path = self._receipt_path('.ndjson', 16 * 1024 ** 2)
                manifest = self.run([*args, '--format', 'ndjson', '--output',
                                     path.relative_to(self.cwd).as_posix()])
                with path.open(encoding='utf-8-sig') as stream:
                    rows = [json.loads(line) for line in stream if line.strip()]
                if (not isinstance(manifest, dict)
                        or type(manifest.get('records_count')) is not int
                        or manifest['records_count'] != len(rows)
                        or any(not isinstance(row, dict)
                               or not isinstance(row.get('record_id'), str)
                               or not row['record_id'] for row in rows)):
                    raise FeishuError('更新读回文件无效，保留待同步项')
                actual = {row['record_id']: _fields(row) for row in rows}
                if len(actual) != len(rows):
                    raise FeishuError('更新读回记录重复，保留待同步项')
                if (set(actual) == set(expected)
                        and all(field in actual[rid] and _text(actual[rid][field]) == _text(value)
                                for rid, fields in expected.items() for field, value in fields.items())):
                    return
            raise FeishuError('更新读回未完全一致，保留待同步项；不重跑采集和模型')
        except (OSError, ValueError):
            raise FeishuError('更新读回文件无效，保留待同步项') from None

    def _check_capacity(self, kind, existing, additional):
        attr = 'feishu_product_capacity' if kind == 'product' else 'feishu_history_capacity'
        capacity = getattr(self.settings, attr, 0)
        if additional and (type(capacity) is not int or capacity <= 0 or existing + additional > capacity):
            raise FeishuError('新增超过用户配置的单表容量预算；请配置 ' + attr.upper() + '，禁止超容量强写')

    def sync_pending(self, storage, batch_id=None, watch=False, stop_event=None, clock=None, drain=False):
        """单次最多 X 商品及 X 事件；watch 满批即刷，尾批按最老待同步项计时。"""
        self.settings.validate_sync()
        if drain and (watch or not batch_id):
            raise ValueError('drain 必须指定 batch 且不能与 watch 同用')
        self._storage = storage
        storage.migrate_remote_routes(self.settings.analysis_base_token, self.analysis_table_id)
        size = self.settings.feishu_sync_batch_size
        flush = self.settings.feishu_sync_flush_seconds
        stop_event = stop_event or threading.Event()
        clock = clock or (lambda: datetime.now(timezone.utc))
        counts = {'products': 0, 'events': 0, 'outbox_confirmed': 0}
        while not stop_event.is_set():
            snapshot = storage.sync_snapshot(batch_id, size)
            if drain and not any(snapshot.values()):
                break
            worked = False
            # 指定批次有界排空：先完成全部商品，再按最老顺序排空历史，不回到全局队列。
            kinds = ('products',) if drain and snapshot['products'] else ('products', 'events')
            for kind in kinds:
                items = snapshot[kind]
                if not items:
                    continue
                oldest = min(item['queued_at'] if kind == 'products' else item['created_at']
                             for item in items)
                age = (clock() - datetime.fromisoformat(oldest)).total_seconds()
                if watch and len(items) < size and age < flush:
                    continue
                if kind == 'products':
                    known = {item['key']: storage.remote_route('product', item['key'])
                             or item['remote_record_id'] for item in items}
                    routes = self.sync_products(items, route_lookup=known.get)
                    if getattr(self.settings, 'feishu_candidate_mirror', False):
                        from .candidate import CandidateSync
                        CandidateSync(self, storage).sync(items)
                    for item in items:
                        for outbox_id in item['outbox_ids']:
                            counts['outbox_confirmed'] += storage.mark_synced(outbox_id, routes[item['key']])
                else:
                    self.sync_history([item['event'] for item in items])
                    for item in items:
                        counts['outbox_confirmed'] += storage.mark_synced(item['id'])
                counts[kind] += len(items)
                if watch or drain:
                    print(json.dumps({'sync_batch': kind, 'batch_count': len(items),
                                      'total': counts[kind], 'outbox_confirmed': counts['outbox_confirmed']},
                                     ensure_ascii=False), flush=True)
                worked = True
            if not watch and not drain:
                break
            if not worked:
                stop_event.wait(min(1.0, flush))
        return counts

    def sync_history(self, events):
        """按事件 ID 读回去重，只新增，返回 {事件ID: record_id}。"""
        if not events:
            return {}
        table = self._require_table('history_table_id')
        unique = {}
        for event in events:
            key = _text(event.get('id'))
            if not key:
                raise ValueError('事件 id 不能为空')
            unique[key] = event
        remote, counts = self._all_routes('event')
        if self._storage:
            for key in unique:
                known = self._storage.remote_route('event', key)
                if known and known != remote.get(key):
                    raise FeishuError('事件路由与远端幂等键不一致，拒绝写入')
        routes = {key: remote[key] for key in unique if key in remote}
        pending = [(key, event) for key, event in unique.items() if key not in remote]
        mapping = (
            ('事件ID', 'id'), ('产品键', 'product_key'), ('商品ID', 'product_id'),
            ('批次', 'batch_id'), ('阶段', 'stage'), ('状态', 'status'),
            ('判断', 'decision'), ('说明', 'reason'), ('证据', 'evidence'),
            ('输入版本', 'generation'), ('尝试次数', 'attempts'), ('发生时间', 'created_at'),
        )
        existing = {}
        for key, route in routes.items():
            existing.setdefault(route['table_id'], []).append(
                (route['record_id'], {field: _text(unique[key].get(source)) for field, source in mapping}))
        for target, records in existing.items():
            for start in range(0, len(records), 200):
                self._verify_updates(target, dict(records[start:start + 200]))
        for target, batch in self._allocate('event', pending, counts):
            records = [{field: _text(event.get(key)) for field, key in mapping}
                       for _, event in batch]
            ids = self._create(target, records)
            self._verify_updates(target, dict(zip(ids, records)))
            for (key, _), record_id in zip(batch, ids):
                routes[key] = {'base_token': self.settings.analysis_base_token,
                               'table_id': target, 'record_id': record_id}
                if self._storage:
                    self._storage.save_remote_route('event', key, routes[key])
        if self._storage:
            for key, route in routes.items():
                self._storage.save_remote_route('event', key, route)
        return {key: route['record_id'] for key, route in routes.items()}
