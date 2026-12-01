"""有界 asyncio 工作池，每个任务独立记录失败。"""

import asyncio

from .handlers import BatchStopError, SkuHandler, simulate


async def run(storage, stage, concurrency=1, batch_id=None, handler=None):
    if type(concurrency) is not int or concurrency < 1:
        raise ValueError('concurrency 必须是正整数')
    if handler is None:
        if stage == 'simulate':
            handler = simulate
        elif stage == 'sku':
            handler = SkuHandler()
        else:
            raise ValueError('仅支持 simulate 与 sku 阶段，业务写回尚未实现')
    counts = {'succeeded': 0, 'failed': 0}

    async def worker():
        while not counts.get('stopped'):
            task = storage.claim(stage, batch_id)
            if task is None:
                return
            try:
                result = await handler(task, storage)
                storage.finish(task['id'], result=result)
            except BatchStopError as exc:
                counts.update(stopped=True, stop_reason=exc.reason)
                for other in workers:
                    if (other is not asyncio.current_task() and not other.done()
                            and not other.cancelling()):
                        other.cancel()
                return
            except asyncio.CancelledError:
                # 保留 running 及检查点，由下次启动恢复。
                raise
            except Exception as exc:
                # 不输出任意异常正文，避免第三方异常泄漏请求密钥。
                message = str(exc) if isinstance(exc, RuntimeError) else f'任务处理失败：{type(exc).__name__}'
                storage.finish(task['id'], error=message)
                counts['failed'] += 1
            else:
                counts['succeeded'] += 1

    # 仅为现有pending任务创建工作者；配置上限不等于预分配同等数量空任务。
    pending = storage.db.execute(
        "SELECT COUNT(*) FROM tasks WHERE stage=? AND status='pending'" +
        (' AND batch_id=?' if batch_id is not None else ''),
        (stage, batch_id) if batch_id is not None else (stage,),
    ).fetchone()[0]
    workers = [asyncio.create_task(worker()) for _ in range(min(concurrency, pending))]
    try:
        results = await asyncio.gather(*workers, return_exceptions=True)
        for result in results:
            if isinstance(result, asyncio.CancelledError) and counts.get('stopped'):
                continue
            if isinstance(result, BaseException):
                raise result
    finally:
        for worker_task in workers:
            if not worker_task.done() and not worker_task.cancelling():
                worker_task.cancel()
        await asyncio.gather(*workers, return_exceptions=True)
    return counts
