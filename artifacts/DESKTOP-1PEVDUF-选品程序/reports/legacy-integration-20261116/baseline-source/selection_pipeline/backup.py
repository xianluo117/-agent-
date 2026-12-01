"""官方 Drive 转换链；收据先落盘再写远端，未知结果不重复创建。"""

import hashlib
import json
import os
from pathlib import Path
import subprocess
from types import SimpleNamespace

from .feishu import Feishu


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def _text(value):
    return isinstance(value, str) and bool(value.strip())


class BitableBackup:
    def __init__(self, storage, source, name):
        self.storage = storage
        self.source = source
        self.name = name
        self.cwd = Path.cwd().resolve()
        self.key = 'bitable:' + str(source)
        fingerprint = sha256(source)
        saved = storage.backup_receipt(self.key)
        # 旧版直接导入收据不可丢弃，否则可能重复创建。
        legacy = storage.backup_receipt(str(source))
        if not saved and legacy and (legacy.get('receipt') or {}).get('kind') != 'original_file_upload':
            raise ValueError('存在旧版导入收据，需人工核对，禁止重新创建')
        self.receipt = saved['receipt'] if saved else {
            'version': 1, 'kind': 'bitable_import', 'source': str(source),
            'source_sha256': fingerprint, 'name': name, 'status': 'unknown',
            'bitable_status': 'pending', 'steps': {},
            'validation': {'fields': 'not_verified', 'rows': 'not_verified'},
        }
        if (not isinstance(self.receipt, dict) or self.receipt.get('version') != 1
                or self.receipt.get('source_sha256') != fingerprint
                or self.receipt.get('name') != name):
            raise ValueError('备份来源哈希、名称或收据不一致，禁止重新创建')
        if legacy:
            original = legacy.get('receipt') or {}
            if (original.get('kind') == 'original_file_upload'
                    and original.get('source_sha256') == fingerprint
                    and original.get('original_file_status') == 'succeeded'
                    and _text(original.get('file_token'))):
                # +import 没有复用 Drive file_token 的官方参数；只关联保真副本，不再上传一份。
                self.receipt['original_file'] = {
                    'receipt_source': str(source), 'file_token': original['file_token'],
                    'source_sha256': fingerprint, 'status': 'succeeded',
                }
        if not saved:
            storage.start_backup(self.key, name, self.receipt)
        self.executable = None

    def save(self, status='unknown', error=None):
        self.receipt['status'] = status
        self.storage.finish_backup(self.key, self.receipt, error)

    def invoke(self, args):
        if self.executable is None:
            self.executable = Feishu(SimpleNamespace(
                lark_cli_path=os.environ.get('LARK_CLI_PATH', '')))._resolve_cli()
        try:
            result = subprocess.run(
                [self.executable, 'drive', *args, '--as', 'user', '--format', 'json'],
                cwd=self.cwd, capture_output=True, text=True, encoding='utf-8',
                errors='replace', timeout=300, check=False,
            )
            output = {'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}
        except subprocess.TimeoutExpired as exc:
            output = {'returncode': None, 'timeout': True,
                      'stdout': exc.stdout or '', 'stderr': exc.stderr or ''}
        except OSError:
            output = {'returncode': None, 'launch_failed': True}
        for key in ('stdout', 'stderr'):
            if isinstance(output.get(key), bytes):
                output[key] = output[key].decode('utf-8', errors='replace')
        try:
            envelope = json.loads(output.get('stdout', '').lstrip('\ufeff'))
        except ValueError:
            envelope = {}
        envelope = envelope if isinstance(envelope, dict) else {}
        data = envelope.get('data')
        valid = (output['returncode'] == 0 and envelope.get('ok') is True
                 and isinstance(data, dict))
        return output, data if isinstance(data, dict) else {}, valid

    def stage(self, key, args, scenario=None, source_token=None, download=False):
        steps = self.receipt['steps']
        step = steps.get(key)
        if step and step.get('status') == 'succeeded':
            return step
        if step and step.get('status') == 'failed':
            raise RuntimeError('备份阶段已有失败终态，禁止自动重新创建：' + key)
        if step and not download:
            if not scenario or not _text(step.get('ticket')):
                raise RuntimeError('备份阶段结果未知且无可查询 ticket，禁止重复创建：' + key)
            args = ['+task_result', '--scenario', scenario, '--ticket', step['ticket']]
            if scenario == 'export':
                args += ['--file-token', source_token]
        if step is None:
            step = {'status': 'unknown', 'request': args}
            if source_token:
                step['source_token'] = source_token
            steps[key] = step
        # 即使进程在执行后、保存响应前退出，也不会重发创建。
        self.save(error='阶段执行中或结果未知：' + key)
        output, data, valid = self.invoke(args)
        step['last_command'] = args[0]
        step['last_output'] = output
        step['data'] = data
        if _text(data.get('ticket')):
            if step.get('ticket') and step['ticket'] != data['ticket']:
                self.save(error='查询返回不同 ticket，已阻断')
                raise RuntimeError('查询返回不同 ticket，已阻断')
            step['ticket'] = data['ticket']
        if valid and data.get('failed') is True:
            step['status'] = 'failed'
        elif valid:
            token_key = 'file_token' if scenario == 'export' else 'token'
            export_complete = (scenario == 'export' and _text(data.get('file_token'))
                               and data.get('ready') is not False
                               and data.get('timed_out') is not True)
            if download or export_complete or (data.get('ready') is True and _text(data.get(token_key))):
                step['status'] = 'succeeded'
                if not download:
                    step[token_key] = data[token_key]
                    if _text(data.get('url')):
                        step['url'] = data['url']
        self.save('failed' if step['status'] == 'failed' else 'unknown',
                  '阶段尚未确认：' + key)
        if step['status'] != 'succeeded':
            raise RuntimeError('备份阶段失败或结果未知；仅允许查询已有任务：' + key)
        return step

    def run(self):
        try:
            source_relative = self.source.relative_to(self.cwd).as_posix()
            import_path = source_relative
            if self.source.suffix.lower() == '.xls':
                sheet = self.stage('sheet_import', [
                    '+import', '--file', source_relative, '--type', 'sheet',
                    '--name', self.name + '-转换中间表',
                ], scenario='import')
                identity = hashlib.sha256(self.key.encode('utf-8')).hexdigest()[:24]
                directory = self.cwd / '.selection_pipeline' / 'backups' / identity
                directory.mkdir(parents=True, exist_ok=True)
                directory = directory.resolve()
                directory.relative_to((self.cwd / '.selection_pipeline' / 'backups').resolve())
                directory.relative_to(self.cwd)
                relative_dir = directory.relative_to(self.cwd).as_posix()
                local = directory / (self.receipt['source_sha256'] + '.xlsx')
                if local.is_symlink():
                    raise RuntimeError('转换产物不可为符号链接')
                # 固定输出位置写入收据，绝不采用远端返回的任意本地路径。
                export = self.stage('sheet_export', [
                    '+export', '--token', sheet['token'], '--doc-type', 'sheet',
                    '--file-extension', 'xlsx', '--file-name', local.name,
                    '--output-dir', relative_dir,
                ], scenario='export', source_token=sheet['token'])
                artifact = self.receipt.get('xlsx_artifact')
                if artifact:
                    if (artifact.get('path') != local.relative_to(self.cwd).as_posix()
                            or not local.is_file() or sha256(local) != artifact.get('sha256')):
                        raise RuntimeError('已登记的 XLSX 产物缺失或哈希变化，禁止重建或导入')
                else:
                    # 续查只返回 file_token，不下载；下载同一产物可安全重试，不创建远端资源。
                    if (not local.is_file() or export.get('last_command') == '+task_result'
                            or self.receipt['steps'].get('xlsx_download')):
                        self.stage('xlsx_download', [
                            '+export-download', '--file-token', export['file_token'],
                            '--file-name', local.name, '--output-dir', relative_dir, '--overwrite',
                        ], download=True)
                    if not local.is_file() or not local.stat().st_size:
                        raise RuntimeError('导出尚无有效本地产物，禁止继续导入')
                    self.receipt['xlsx_artifact'] = {
                        'path': local.relative_to(self.cwd).as_posix(), 'sha256': sha256(local),
                        'export_file_token': export['file_token'],
                    }
                    self.save(error='XLSX 产物已登记，等待导入')
                import_path = local.relative_to(self.cwd).as_posix()
            if sha256(self.source) != self.receipt['source_sha256']:
                raise RuntimeError('源文件在备份期间发生变化，已阻断')
            imported = self.stage('bitable_import', [
                '+import', '--file', import_path, '--type', 'bitable', '--name', self.name,
            ], scenario='import')
            self.receipt.update(bitable_status='imported_unverified', token=imported['token'])
            self.save('succeeded')
            return {
                'source': str(self.source), 'mode': 'bitable', 'status': 'succeeded',
                'bitable_status': 'imported_unverified', 'structured_backup_completed': False,
                'structured_import_completed': True,
                'validation': self.receipt['validation'], 'receipt': self.receipt,
                'message': '已导入多维表格；原始字段完整性及行数尚未验证，不表示已完成全量校验',
            }
        except Exception:
            failed = any(step.get('status') == 'failed' for step in self.receipt['steps'].values())
            self.save('failed' if failed else 'unknown', '备份未完成；保留分步定位，禁止重复创建')
            raise


def backup_bitable(storage, source, name):
    return BitableBackup(storage, source, name).run()
