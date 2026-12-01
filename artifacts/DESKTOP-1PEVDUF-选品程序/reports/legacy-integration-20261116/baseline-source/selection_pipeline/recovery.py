"""精确白名单网络失败恢复；仅排队原远端任务，不执行网络请求。"""

import json
from pathlib import Path

from .storage import database_lock, now


def recover_connections(storage, batch_id, expected_remote_ids):
    """映射必须为本地任务ID→已核验远端ID；任一条件不符整批回滚。"""
    if not isinstance(batch_id, str) or not batch_id.strip():
        raise ValueError('必须指定来源批次')
    if (not isinstance(expected_remote_ids, dict) or not expected_remote_ids
            or any(not isinstance(value, str) or not value.strip()
                   for pair in expected_remote_ids.items() for value in pair)
            or len(set(expected_remote_ids.values())) != len(expected_remote_ids)):
        raise ValueError('必须提供非空且远端ID唯一的精确任务映射')
    db = storage.db
    if db.in_transaction:
        raise ValueError('恢复不能嵌套已有事务')
    path = next((row[2] for row in db.execute('PRAGMA database_list') if row[1] == 'main'), '')
    if not path:
        raise ValueError('恢复必须使用有确切路径的数据库')
    with database_lock(Path(path)):
        with db:
            db.execute('BEGIN IMMEDIATE')
            selected = []
            for task_id, remote_id in expected_remote_ids.items():
                row = storage._flow_row(task_id)
                if (row is None or row['batch_id'] != batch_id
                        or row['generation'] != row['current_generation']
                        or row['stage'] != 'sku' or row['status'] != 'failed'
                        or row['error'] != 'sku:connection'):
                    raise ValueError('白名单任务批次、代次、阶段或网络失败状态不符')
                checkpoint = json.loads(row['checkpoint']) if row['checkpoint'] else None
                if (not isinstance(checkpoint, dict)
                        or checkpoint.get('remote_task_id') != remote_id
                        or checkpoint.get('remote_terminal') is True
                        or checkpoint.get('remote_status') in ('failed', 'cancelled')
                        or checkpoint.get('batch_stop_reason')):
                    raise ValueError('白名单任务远端检查点不符或已有终态/停批信号')
                raw = checkpoint.get('raw_response')
                if isinstance(raw, dict) and raw.get('status') in ('failed', 'cancelled'):
                    raise ValueError('白名单任务原始响应已有失败终态')
                selected.append(row)
            for row in selected:
                db.execute("UPDATE flow_tasks SET status='pending',error=NULL,updated_at=? WHERE id=?",
                           (now(), row['id']))
                run = {'id': row['run_id'], 'product_key': row['product_key'], 'generation': row['generation']}
                storage._flow_event(run, 'retry_requested', row['id'],
                                    {'mode': 'explicit_connection_allowlist', 'checkpoint_preserved': True})
                product = db.execute('SELECT summary_json FROM flow_products WHERE id=?',
                                     (row['product_key'],)).fetchone()
                summary = json.loads(product['summary_json'])
                summary.update(state='in_progress', stage='sku', error=None, reason='', reason_codes=[])
                summary['sku'] = {'task_id': row['id'], 'outcome': 'pending',
                                  'decision': 'pending', 'reason': '', 'reason_codes': [], 'data': {}}
                db.execute('UPDATE flow_products SET summary_json=?,updated_at=? WHERE id=?',
                           (storage._json(summary), now(), row['product_key']))
                storage._flow_outbox(run, 'product')
    return {'batch_id': batch_id, 'recovered': len(selected),
            'task_ids': list(expected_remote_ids), 'checkpoint_preserved': True,
            'attempts_preserved': True, 'network_called': False,
            'resume_policy': '仅按保留的remote_task_id续查，不重新提交'}
