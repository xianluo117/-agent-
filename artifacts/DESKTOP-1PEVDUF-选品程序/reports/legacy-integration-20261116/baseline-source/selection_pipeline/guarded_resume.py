"""主进程托管的安全续跑：先原ID对账，再运行待处理任务。"""

import argparse
import asyncio
import json
import os

from .cli import configure_http_workers, execute_flow, sku_handler
from .config import Settings, load_env
from .handlers import BatchStopError
from .storage import Storage, database_lock


async def reconcile_running(storage, handler, batch):
    rows = storage.db.execute(
        "SELECT t.id FROM flow_tasks t JOIN flow_runs r ON r.id=t.run_id "
        "JOIN flow_products p ON p.id=r.product_key "
        "WHERE t.status='running' AND t.stage='sku' AND r.generation=p.generation "
        "AND r.batch_id=?", (batch,)).fetchall()
    tasks = [storage.flow_task(row['id']) for row in rows]
    unknown = 0
    deferred = []
    for task in tasks:
        cp = task.get('checkpoint') or {}
        remote_id = cp.get('remote_task_id')
        if (isinstance(remote_id, bool) or not isinstance(remote_id, (str, int))
                or not str(remote_id).strip()):
            unknown += 1
            item = {'task_id': task['id'], 'remote_id': None,
                    'reason': 'missing_remote_id_no_post'}
            deferred.append(item)
            print(json.dumps({'event': 'deferred', **item}, ensure_ascii=False), flush=True)
            continue
        task['payload'] = task['source']
        try:
            result = await handler(task, storage)
        except BatchStopError:
            raise
        except Exception as error:
            saved = storage.flow_task(task['id']).get('checkpoint') or {}
            if not saved.get('remote_terminal'):
                item = {'task_id': task['id'], 'remote_id': str(remote_id),
                        'reason': Storage._flow_error('sku', error)}
                deferred.append(item)
                print(json.dumps({'event': 'deferred', **item}, ensure_ascii=False), flush=True)
                continue
            storage.flow_finish(task, error=error)
        else:
            storage.flow_finish(task, result=result)
        print(json.dumps({'event': 'reconciled', 'task_id': task['id'],
                          'remote_id': task['checkpoint']['remote_task_id']}, ensure_ascii=False), flush=True)
    return {'reconciled': len(tasks) - len(deferred), 'unknown_running': unknown,
            'deferred': deferred}


class GuardedStorage:
    def __init__(self, storage, failure_limit=8):
        self.storage = storage
        self.failure_limit = failure_limit
        self.consecutive_failures = 0
        self.guard_stopped = False

    def __getattr__(self, name):
        return getattr(self.storage, name)

    def flow_claim(self, stage, batch_id=None):
        if self.guard_stopped and stage == 'sku':
            return None
        return self.storage.flow_claim(stage, batch_id)

    def flow_finish(self, task, result=None, error=None):
        finished = self.storage.flow_finish(task, result=result, error=error)
        if finished and task['stage'] == 'sku':
            self.consecutive_failures = self.consecutive_failures + 1 if error is not None else 0
            if self.consecutive_failures >= self.failure_limit:
                self.guard_stopped = True
            print(json.dumps({'event': 'sku_finished', 'task_id': task['id'],
                              'success': error is None, 'consecutive_failures': self.consecutive_failures,
                              'guard_stopped': self.guard_stopped}, ensure_ascii=False), flush=True)
        return finished


async def resume(storage, settings, batch, failure_limit=8):
    configure_http_workers(settings)
    reconciliation = await reconcile_running(storage, sku_handler(settings), batch)
    guarded = GuardedStorage(storage, failure_limit)
    result = await execute_flow(guarded, settings, batch)
    result.update(**reconciliation, guard_stopped=guarded.guard_stopped)
    return result


def main():
    parser = argparse.ArgumentParser(description='先原ID对账、再带连续失败保护续跑；须由主线程托管后台进程')
    parser.add_argument('--db', required=True)
    parser.add_argument('--batch', required=True)
    parser.add_argument('--failure-limit', type=int, default=8)
    args = parser.parse_args()
    if args.failure_limit < 1:
        parser.error('连续失败阈值必须为正整数')
    load_env()
    with database_lock(args.db):
        storage = Storage(args.db)
        print(json.dumps({'event': 'started', 'pid': os.getpid(), 'batch': args.batch}, ensure_ascii=False), flush=True)
        result = asyncio.run(resume(storage, Settings.from_env(), args.batch, args.failure_limit))
        print(json.dumps(result, ensure_ascii=False), flush=True)
    return 2 if result.get('stopped') or result.get('guard_stopped') else 0


if __name__ == '__main__':
    raise SystemExit(main())
