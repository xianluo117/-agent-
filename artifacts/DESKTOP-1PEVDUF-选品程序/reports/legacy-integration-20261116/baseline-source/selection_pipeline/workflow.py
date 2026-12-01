"""独立的本地分阶段流水线；不调用网络，也不自动恢复或重试。"""

import asyncio

from .handlers import BatchStopError


STAGES = ('sku', 'spec', 'title', 'category')


async def run_flow(storage, handlers, concurrency=4, batch_id=None,
                   stage_concurrency=None):
    """按阶段独立限流、无全批屏障；处理器返回 outcome 和完整本地证据。

    stage_concurrency 为包含全部 STAGES 的正整数 dict，提供时覆盖
    concurrency；否则各阶段使用 concurrency（默认 4）。并发均无上限。
    """
    if stage_concurrency is None:
        if type(concurrency) is not int or concurrency <= 0:
            raise ValueError('concurrency 必须是正整数')
        limits = dict.fromkeys(STAGES, concurrency)
    else:
        if not isinstance(stage_concurrency, dict) or set(stage_concurrency) != set(STAGES):
            raise ValueError('stage_concurrency 必须是恰含 STAGES 全部键的 dict')
        if any(type(value) is not int or value <= 0
               for value in stage_concurrency.values()):
            raise ValueError('stage_concurrency 各阶段并发必须是正整数')
        limits = dict(stage_concurrency)
    if any(not callable(handlers.get(stage)) for stage in STAGES):
        raise ValueError('必须提供 sku/spec/title/category 四个处理器')
    counts = {'processed': 0, 'succeeded': 0, 'failed': 0,
              'review': 0, 'excluded': 0, 'candidate': 0}
    active = {}
    slots = dict.fromkeys(STAGES, 0)

    async def execute(task):
        try:
            result = await handlers[task['stage']](task, storage)
        except BatchStopError as error:
            # 停止不是商品业务失败；保留 running 和已有检查点。
            counts['stopped'] = True
            counts['stop_reason'] = error.reason
            for future in active:
                if (future is not asyncio.current_task() and not future.done()
                        and not future.cancelling()):
                    future.cancel()
            raise
        except Exception as error:
            # 只持久化异常安全类别，不保存第三方原文；取消保留 running 供恢复。
            storage.flow_finish(task, error=error)
            return False
        try:
            storage.flow_finish(task, result=result)
        except (ValueError, TypeError, OverflowError):
            storage.flow_finish(task, error='处理器结果不符合契约')
            return False
        return True

    try:
        while True:
            for stage in STAGES:
                while slots[stage] < limits[stage]:
                    task = storage.flow_claim(stage, batch_id)
                    if task is None:
                        break
                    future = asyncio.create_task(execute(task))
                    active[future] = stage
                    slots[stage] += 1
            if not active:
                break
            done, _ = await asyncio.wait(active, return_when=asyncio.FIRST_COMPLETED)
            for future in done:
                stage = active.pop(future)
                slots[stage] -= 1
                if future.cancelled():
                    continue
                try:
                    succeeded = future.result()
                except BatchStopError:
                    continue
                counts['processed'] += 1
                counts['succeeded' if succeeded else 'failed'] += 1
            if counts.get('stopped'):
                break
    finally:
        # 调度器取消或存储故障时不留下后台处理器继续写库。
        for future in active:
            if not future.done() and not future.cancelling():
                future.cancel()
        if active:
            await asyncio.gather(*active, return_exceptions=True)
    for product in storage.flow_products(batch_id):
        state = product['summary']['state']
        if state in ('review', 'excluded', 'candidate'):
            counts[state] += 1
    return counts
