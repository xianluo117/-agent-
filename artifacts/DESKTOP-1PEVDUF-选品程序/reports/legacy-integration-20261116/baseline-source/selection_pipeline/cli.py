"""命令行入口；采集、模型执行和飞书同步均须显式调用。"""

import argparse
import asyncio
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import sys
from urllib.parse import urlsplit

from .config import Settings, load_env
from .feishu import Feishu
from .handlers import SkuHandler, backup_source
from .llm import ModelClient
from .rules import prepare_rules
from .runner import run
from .stages import StageHandlers
from .storage import Storage, database_lock
from .workflow import STAGES as FLOW_STAGES, run_flow


STAGES = ('simulate', 'sku')


def record_limit(value):
    try:
        number = int(value)
    except (ValueError, TypeError):
        raise argparse.ArgumentTypeError('limit 必须是正整数') from None
    if number < 1:
        raise argparse.ArgumentTypeError('limit 必须是正整数')
    return number


def nonempty(value):
    if not value.strip():
        raise argparse.ArgumentTypeError('参数不能为空')
    return value


class CommandParser(argparse.ArgumentParser):
    def parse_args(self, args=None, namespace=None):
        parsed = super().parse_args(args, namespace)
        if parsed.command == 'flow-import':
            if parsed.feishu and parsed.limit is None:
                self.error('--feishu 必须显式提供 --limit')
            if not parsed.feishu and parsed.limit is not None:
                self.error('--limit 仅用于 --feishu')
        if parsed.command == 'flow-sync' and parsed.drain and (not parsed.batch or parsed.watch):
            self.error('--drain 必须指定 --batch 且不能与 --watch 同用')
        return parsed


def parser():
    root = CommandParser(description='本地基础筛选流水线；采集、执行和同步相互独立')
    root.add_argument('--db', default='.selection_pipeline/state.sqlite3', help='SQLite 数据库路径')
    commands = root.add_subparsers(dest='command', required=True)
    commands.add_parser('init', help='初始化数据库，显式恢复旧任务和流水线中断任务')
    enqueue = commands.add_parser('enqueue', help='导入 JSON 对象列表，不读取或转换源表')
    enqueue.add_argument('--file', required=True)
    enqueue.add_argument('--stage', choices=STAGES, nargs='+', required=True,
                         help='各阶段独立排队，共用原始 payload，不隐含上下游依赖')
    execute = commands.add_parser('run', help='执行旧 pending 任务；并发统一读取 .env，不自动重试 failed')
    execute.add_argument('--stage', choices=STAGES, required=True)
    execute.add_argument('--batch')
    status = commands.add_parser('status', help='查看旧状态与备份 receipt')
    status.add_argument('--batch')
    retry = commands.add_parser('retry-failed', help='显式重试旧失败任务，保留远程任务 ID')
    retry.add_argument('--stage', choices=STAGES, required=True)
    retry.add_argument('--batch')
    backup = commands.add_parser('backup-source', help='xls/xlsx/csv 默认导入 bitable；xls 经官方 Sheet 转换，可按收据恢复')
    backup.add_argument('--file', required=True)
    backup.add_argument('--name', required=True)
    backup.add_argument('--mode', choices=('bitable', 'original-file'), default='bitable',
                        help='bitable 为结构化备份；original-file 仅保真上传，不生成多维表格')
    commands.add_parser('check-config', help='仅输出配置是否存在及安全数值，不访问远端')
    commands.add_parser('feishu-init', help='复用或创建飞书结果表，返回表 ID，不修改 .env')
    flow_import = commands.add_parser('flow-import', help='读取并冻结关键词规则，仅导入排队，不执行')
    source = flow_import.add_mutually_exclusive_group(required=True)
    source.add_argument('--file', help='标准来源字段的 JSON 对象列表')
    source.add_argument('--feishu', action='store_true', help='读取原始飞书表，必须显式指定 limit')
    flow_import.add_argument('--limit', type=record_limit)
    flow_run = commands.add_parser('flow-run', help='执行指定批次；并发统一读取 .env，不恢复、不重试、不自动同步')
    flow_run.add_argument('--batch', required=True, type=nonempty)
    for name in ('flow-status', 'flow-results'):
        command = commands.add_parser(name, help='只读本地状态或最新产品摘要，不访问远端')
        command.add_argument('--batch', type=nonempty)
    evidence = commands.add_parser('flow-evidence', help='读取完整本地任务证据；业务数据不可公开')
    evidence.add_argument('--task', required=True, type=nonempty)
    recover = commands.add_parser('flow-recover', help='显式恢复中断 running；须确认旧执行器已退出')
    recover.add_argument('--batch', type=nonempty)
    reassessment = commands.add_parser('flow-reassess', help='限定批次复用成功SKU创建业务重评代次，不访问远端')
    reassessment.add_argument('--batch', required=True, type=nonempty)
    reassessment.add_argument('--states', required=True, nargs='+', choices=('review', 'failed', 'candidate'))
    reassessment.add_argument('--run-local', action='store_true',
                              help='创建后仅本地执行；复用有效证据或明确文字兜底，不调用模型或采集')
    flow_retry = commands.add_parser('flow-retry', help='仅显式重试非终态技术失败，保留检查点')
    flow_retry.add_argument('--stage', choices=FLOW_STAGES)
    flow_retry.add_argument('--batch', type=nonempty)
    candidate = commands.add_parser('candidate-sync', help='仅同步当前候选镜像及软失效，不改分析结果')
    candidate.add_argument('--batch', type=nonempty)
    candidate.add_argument('--drain', action='store_true', help='按配置分批同步整个当前快照；不要求batch')
    sync = commands.add_parser('flow-sync', help='仅同步待写回项，不触发采集或模型')
    sync.add_argument('--batch', type=nonempty)
    sync.add_argument('--drain', action='store_true', help='先商品后历史，有界排空指定批次后退出')
    sync.add_argument('--watch', action='store_true', help='持续同步：满批立即写入，尾批超时刷出；Ctrl+C 停止')
    return root


def config_summary(settings):
    configured = {name: bool(getattr(settings, name).strip()) for name in (
        'vision_base_url', 'vision_api_key', 'vision_model', 'lark_cli_path',
        'raw_base_token', 'raw_table_id', 'analysis_base_token',
        'analysis_table_id', 'history_table_id', 'keyword_table_id',
    )}
    configured.update({name.lower() + '_configured': bool(os.environ.get(name, '').strip())
                       for name in ('SKU_API_BASE_URL', 'SKU_API_KEY')})
    settings.validate_concurrency()
    numbers = {name: getattr(settings, name) for name in (
        'pipeline_concurrency', 'sku_concurrency', 'spec_concurrency', 'title_concurrency',
        'category_concurrency', 'vision_concurrency', 'sku_submit_concurrency', 'http_workers')}
    for name in ('vision_timeout', 'sku_poll_interval', 'sku_max_polls', 'sku_timeout'):
        value = getattr(settings, name)
        if type(value) not in (int, float) or value <= 0 or (type(value) is float and not math.isfinite(value)):
            raise ValueError('数值配置必须为有限正数')
        if name == 'sku_max_polls' and type(value) is not int:
            raise ValueError('SKU_MAX_POLLS 必须是正整数')
        numbers[name] = value
    return {'configured': configured, 'numbers': numbers, 'effective_stage_concurrency': settings.flow_limits()}


def business_url(value):
    """只接受单一链接或完整 Markdown 链接，不按多选字段拆分业务 URL。"""
    if value is None or value == '':
        return ''
    if not isinstance(value, str):
        raise ValueError('业务链接必须是单一文本链接')
    text = value.strip()
    if not text:
        return ''
    match = re.fullmatch(r'\[[^\]\r\n]*\]\(\s*(https?://[^\s<>\[\]]+)\s*\)', text)
    if match:
        text = match.group(1)
    elif text.startswith('['):
        raise ValueError('业务链接必须是单一完整 Markdown 链接')
    parsed = urlsplit(text)
    if (parsed.scheme not in ('http', 'https') or not parsed.hostname
            or parsed.username is not None or parsed.password is not None
            or any(char.isspace() or ord(char) < 32 for char in text)
            or any(char in text for char in '<>\\')):
        raise ValueError('业务链接格式无效')
    return text


def import_records(rows, from_feishu=False):
    if not isinstance(rows, list) or not rows:
        raise ValueError('输入必须是非空 JSON 记录列表')
    records = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('每条来源记录必须是对象')
        if from_feishu:
            record = {
                'source_platform': '1688', 'product_id': row.get('商品ID'),
                'product_url': row.get('商品链接(点击下方链接可跳转)'),
                'title': row.get('商品标题', ''),
                'main_image': row.get('主图链接(点击下方链接可跳转)'),
                'source_record_id': row.get('record_id', ''),
                'source_fields': deepcopy(row),
            }
        else:
            record = deepcopy(row)
        record['product_url'] = business_url(record.get('product_url'))
        record['main_image'] = business_url(record.get('main_image'))
        platform = record.get('source_platform') or '1688'
        if platform == '1688' and not record['product_url']:
            identity = record.get('product_id')
            if (isinstance(identity, bool) or not isinstance(identity, (str, int))
                    or not re.fullmatch(r'[0-9]+', str(identity).strip())):
                raise ValueError('无链接时必须提供纯数字 1688 商品 ID')
            identity = str(identity).strip()
            record['product_url'] = 'https://detail.1688.com/offer/' + identity + '.html'
        records.append(record)
    return records


def configure_http_workers(settings):
    """替换asyncio默认线程数，避免HTTP调用被默认工作池静默限流。"""
    settings.validate_concurrency()
    asyncio.get_running_loop().set_default_executor(
        ThreadPoolExecutor(max_workers=settings.http_workers, thread_name_prefix='selection-http'))


def sku_handler(settings):
    return SkuHandler(submit_concurrency=settings.sku_submit_concurrency,
                      poll_interval=settings.sku_poll_interval,
                      max_polls=settings.sku_max_polls, timeout=settings.sku_timeout)


async def execute_legacy(storage, settings, stage, batch_id):
    configure_http_workers(settings)
    limit = settings.flow_limits()['sku'] if stage == 'sku' else settings.pipeline_concurrency
    handler = sku_handler(settings) if stage == 'sku' else None
    return await run(storage, stage, concurrency=limit, batch_id=batch_id, handler=handler)


async def execute_flow(storage, settings, batch_id):
    configure_http_workers(settings)
    # 在同一个事件循环内创建一个客户端，所有模型阶段共用其信号量。
    model = ModelClient(settings)
    sku = sku_handler(settings)

    def stage_adapter(stage):
        async def handle(task, storage):
            context = task['context']
            handlers = StageHandlers(model, context['rules'])
            return await getattr(handlers, stage)(context)
        return handle

    handlers = {'sku': sku}
    handlers.update({stage: stage_adapter(stage) for stage in ('spec', 'title', 'category')})
    return await run_flow(storage, handlers, batch_id=batch_id, stage_concurrency=settings.flow_limits())


def safe_output(value):
    """普通输出屏蔽凭据键、已配置凭据和链接；完整证据由专用命令读取。"""
    secrets = [value for name, value in os.environ.items()
               if value and any(part in name.lower() for part in
                                ('token', 'secret', 'password', 'api_key', 'apikey'))]

    def clean(item):
        if isinstance(item, dict):
            return {key: '[已隐藏]' if any(part in str(key).lower() for part in
                    ('token', 'secret', 'password', 'api_key', 'apikey', 'authorization'))
                    else clean(value) for key, value in item.items()}
        if isinstance(item, list):
            return [clean(value) for value in item]
        if isinstance(item, str):
            for secret in sorted(secrets, key=len, reverse=True):
                if len(secret) >= 8:
                    item = item.replace(secret, '[已隐藏]')
                else:
                    item = re.sub(r'(?<!\w)' + re.escape(secret) + r'(?!\w)', '[已隐藏]', item)
            item = re.sub(r'https?://\S+', '[链接已隐藏]', item, flags=re.I)
            item = re.sub(r'(?i)\bBearer\s+\S+', 'Bearer [已隐藏]', item)
            item = re.sub(
                r'(?i)([\w-]*(?:token|secret|password|api[_-]?key|authorization)[\w-]*'
                r'[\s"\x27]*[:=][\s"\x27]*)([^\s,;"\x27}]+)',
                r'\1[已隐藏]', item)
        return item

    return clean(value)


def latest_results(storage, batch_id):
    return [{key: product[key] for key in (
        'key', 'source_platform', 'product_id', 'generation', 'summary', 'updated_at', 'sync_status'
    )} for product in storage.flow_products(batch_id)]


def report_error(exc):
    # 只返回固定的本地类型，不信任第三方异常类型名或异常正文。
    if isinstance(exc, sqlite3.Error):
        kind = 'SQLiteError'
    elif isinstance(exc, ValueError):
        kind = 'ValueError'
    elif isinstance(exc, TypeError):
        kind = 'TypeError'
    elif isinstance(exc, OSError):
        kind = 'OSError'
    elif isinstance(exc, RuntimeError):
        kind = 'RuntimeError'
    else:
        kind = 'Exception'
    from .feishu import FeishuError
    if isinstance(exc, FeishuError):
        print('错误：' + Feishu(Settings())._safe_message(str(exc)), file=sys.stderr)
    else:
        print(f'错误：命令执行失败（{kind}）；第三方详情和敏感配置未输出', file=sys.stderr)


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        load_env('.env')
        if args.command in ('check-config', 'feishu-init'):
            return execute(args)
        # 同步进程独占自己的锁，不等待 flow-run 的全程执行锁；SQLite 只持短事务。
        lock_path = str(Path(args.db).resolve()) + '.sync' if args.command in ('flow-sync', 'candidate-sync') else args.db
        with database_lock(lock_path):
            return execute(args)
    except KeyboardInterrupt:
        print('执行已中断；流水线须显式使用 flow-recover 或 init 恢复 running', file=sys.stderr)
        return 130
    except Exception as exc:
        report_error(exc)
        return 1


def execute(args):
    storage = None
    try:
        if args.command == 'check-config':
            # 配置键均为布尔值，不能被普通输出的凭据键屏蔽替换。
            print(json.dumps(config_summary(Settings()), ensure_ascii=False, indent=2, allow_nan=False))
            return 0
        if args.command == 'feishu-init':
            result = Feishu(Settings()).ensure_tables()
        else:
            storage = Storage(args.db)
            # 保留旧写命令的 recover 行为，但不隐式恢复新流水线。
            recovered = 0
            if args.command in ('init', 'enqueue', 'run', 'retry-failed', 'backup-source'):
                recovered = storage.recover()
                if recovered:
                    print(f'已恢复 {recovered} 个旧中断任务；未重试 failed 任务', file=sys.stderr)
            if args.command == 'init':
                result = {'initialized': True, 'recovered': recovered,
                          'flow_recovered': storage.flow_recover()}
            elif args.command == 'enqueue':
                records = json.loads(Path(args.file).read_text(encoding='utf-8-sig'))
                result = {'batch_id': storage.enqueue(records, args.stage), 'records': len(records)}
            elif args.command == 'run':
                result = asyncio.run(execute_legacy(storage, Settings(), args.stage, args.batch))
            elif args.command == 'status':
                result = storage.status(args.batch)
            elif args.command == 'retry-failed':
                result = {'reset_to_pending': storage.retry_failed(args.stage, args.batch)}
            elif args.command == 'backup-source':
                result = backup_source(storage, args.file, args.name, args.mode)
            elif args.command == 'flow-import':
                feishu = Feishu(Settings())
                rules = deepcopy(feishu.keywords())
                prepare_rules(rules)
                rows = (feishu.source_records(args.limit) if args.feishu else
                        json.loads(Path(args.file).read_text(encoding='utf-8-sig')))
                records = import_records(rows, args.feishu)
                result = {'batch_id': storage.flow_enqueue(records, rules), 'records': len(records)}
            elif args.command == 'flow-run':
                result = asyncio.run(execute_flow(storage, Settings(), args.batch))
            elif args.command == 'flow-status':
                result = storage.flow_status(args.batch)
            elif args.command == 'flow-results':
                result = latest_results(storage, args.batch)
            elif args.command == 'flow-evidence':
                print('注意：以下是完整本地任务证据，含业务数据，不可公开。', file=sys.stderr)
                result = storage.flow_task(args.task)
            elif args.command == 'flow-recover':
                result = {'recovered': storage.flow_recover(args.batch)}
            elif args.command == 'flow-reassess':
                from .reassess import reassess, run_local_reassessment
                result = reassess(storage, args.batch, args.states)
                if args.run_local and result['batch_id']:
                    result['execution'] = asyncio.run(run_local_reassessment(storage, result['batch_id']))
            elif args.command == 'flow-retry':
                result = {'reset_to_pending': storage.flow_retry(args.stage, args.batch)}
            elif args.command == 'candidate-sync':
                from .candidate import CandidateSync
                result = CandidateSync(Feishu(Settings()), storage).snapshot(args.batch)
            elif args.command == 'flow-sync':
                result = Feishu(Settings()).sync_pending(storage, batch_id=args.batch, watch=args.watch, drain=args.drain)
            else:
                raise ValueError('未知命令')
        output = result if args.command == 'flow-evidence' else safe_output(result)
        print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))
        if args.command == 'backup-source' and result['status'] != 'succeeded':
            return 1
        if args.command in ('run', 'flow-run') and result.get('stopped'):
            return 2
        return 1 if args.command in ('run', 'flow-run') and result['failed'] else 0
    except KeyboardInterrupt:
        print('执行已中断；流水线须显式使用 flow-recover 或 init 恢复 running', file=sys.stderr)
        return 130
    except Exception as exc:
        report_error(exc)
        return 1
    finally:
        if storage is not None:
            storage.close()
