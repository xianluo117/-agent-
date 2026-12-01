"""仅一款一色slot1验收，隔离状态库，不提交下游商品。"""

import argparse
import asyncio
from copy import deepcopy
import io
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from .config import load_env
from .delivery_manifest import read_snapshot, _retained_sku_price
from .image_delivery import DeliveryStore, digest, encoded, now
from .image_executor import Blocked, HttpTransport, ImageExecutor, safe_url


def runtime_environment(env):
    result = dict(env)
    for name in ('IMAGEHOST_BASE_URL', 'IMAGEHOST_USERNAME', 'IMAGEHOST_PASSWORD'):
        value = result.get(name)
        if not isinstance(value, str) or not value.strip():
            raise Blocked('本项目图床配置缺失：' + name)
        result[name] = value.strip()
    base = result['IMAGEHOST_BASE_URL']
    safe_url(base)
    if urlsplit(base).query or any(c.isspace() or ord(c) < 32 for c in base):
        raise Blocked('图床基础地址不能包含查询参数或空白字符')
    result['IMAGE_DELIVERY_GENERATION_CONCURRENCY'] = '1'
    result['IMAGE_DELIVERY_UPLOAD_CONCURRENCY'] = '1'
    return result


def select_source(snapshot_path):
    snapshot_id, rows, tasks = read_snapshot(snapshot_path)
    for row in rows:
        frozen = row['frozen']
        spec = (frozen.get('spec') or {}).get('data') or {}
        price, issue, evidence = _retained_sku_price(spec)
        if issue or frozen.get('blocked_data'):
            continue
        candidates = [t for t in tasks if t['payload'].get('product_key') == row['product_key']
                      and t['payload'].get('generation') == frozen.get('generation')
                      and t['payload'].get('slot') == 1 and not t['payload'].get('blocked_data')
                      and t['payload'].get('original_images')]
        if not candidates:
            continue
        candidate = sorted(candidates, key=lambda t: t['id'])[0]
        payload = candidate['payload']
        color = payload['color']
        colors = (spec.get('color_size_consistency') or {}).get('colors') or []
        if color not in colors or not payload.get('sku_ids') or not payload.get('normalized_sizes'):
            continue
        options = [o for o in spec.get('options', []) if o.get('option_id') == color.get('color_option_id')]
        if len(options) != 1 or options[0] != payload.get('original_option'):
            continue
        return snapshot_id, row, candidate, {'amount': price, 'evidence': evidence}
    raise Blocked('原快照无同价SKU且颜色原图完整的未阻塞slot1')


def prepare(snapshot_path, output_dir, prompt_dir):
    output = Path(output_dir)
    if not output.parent.is_dir() or output.exists():
        raise Blocked('独立smoke目录必须不存在且父目录已存在')
    prompt_dir = Path(prompt_dir)
    prompt = (prompt_dir / '下装.txt').read_text(encoding='utf-8-sig')
    second = (prompt_dir / '2.txt').read_text(encoding='utf-8-sig').replace('{产品类型}', '下装')
    if not prompt.strip() or not second.strip():
        raise Blocked('参考提示词为空')
    snapshot_id, row, source_task, price = select_source(snapshot_path)
    payload = deepcopy(source_task['payload'])
    if payload.get('blocked_data'):
        raise Blocked('不能绕过原冻结数据阻塞')
    payload.update(provider='legacy', prompt={'text': prompt, 'version': digest(prompt)}, blocked_config=[])
    payload['smoke_provenance'] = {'snapshot_id': snapshot_id, 'source_task_id': source_task['id'],
        'source_snapshot_path': str(Path(snapshot_path).resolve()), 'source_product_key': row['product_key'],
        'generation': payload['generation'], 'color_option_id': payload['color']['color_option_id'],
        'source_payload_digest': digest(source_task['payload']), 'price': price,
        'unused_slot23_prompt_version': digest(second)}
    task_id = digest(['single-slot1-smoke', source_task['id'], payload])
    output.mkdir()
    store = DeliveryStore(output / 'smoke-state.sqlite3')
    try:
        with store.db:
            store.db.execute('INSERT INTO image_snapshots VALUES(?,?,?)',
                             (snapshot_id, str(Path(snapshot_path).resolve()), now()))
            store.db.execute('INSERT INTO image_products VALUES(?,?,?,?,?)',
                             (snapshot_id, row['product_key'], row['class'], row['batch_number'], encoded(row['frozen'])))
            store.db.execute('INSERT INTO image_tasks(id,payload_json,generation_status,updated_at) VALUES(?,?,?,?)',
                             (task_id, encoded(payload), 'planned', now()))
    finally:
        store.close()
    return task_id


class SingleAttemptTransport(HttpTransport):
    def __init__(self):
        self.counts = {'generation': 0, 'upload': 0}
        self.response_shape = None
        self.cache = {}

    def request(self, method, url, headers, body, timeout, limit):
        kind = ('generation' if url.endswith('/images/edits') else
                'upload' if url.endswith('/api/images/upload') else None)
        if method == 'POST' and kind:
            if self.counts[kind]:
                raise Blocked('单张验收禁止重复POST')
            self.counts[kind] += 1
        if method == 'GET' and url in self.cache:
            return self.cache[url]
        response = super().request(method, url, headers, body, timeout, limit)
        if method == 'GET' and response.status == 200:
            self.cache[url] = response
        if method == 'POST' and kind == 'generation':
            shape = {'http_status': response.status,
                     'request_id_header_present': any(k.lower() == 'x-request-id' for k in response.headers)}
            try:
                value = json.loads(response.body)
                allowed = ('id', 'data', 'error', 'created', 'request_id', 'status', 'usage')
                shape['fields'] = {k: type(value[k]).__name__ for k in allowed if isinstance(value, dict) and k in value}
                data = value.get('data') if isinstance(value, dict) else None
                if isinstance(data, list):
                    shape['data_count'] = len(data)
                    if data and isinstance(data[0], dict):
                        shape['image_fields'] = {k: type(data[0][k]).__name__ for k in
                                                 ('url', 'b64_json', 'revised_prompt') if k in data[0]}
            except (ValueError, TypeError):
                shape['json'] = False
            self.response_shape = shape
        return response


async def execute(output_dir, env):
    output = Path(output_dir)
    store = DeliveryStore(output / 'smoke-state.sqlite3')
    transport = SingleAttemptTransport()
    executor = ImageExecutor(store, output, env, transport)
    result = {'scope': 'one_product_one_color_slot1', 'configuration_input_protocol_validated': False}
    try:
        ids = [r[0] for r in store.db.execute('SELECT id FROM image_tasks')]
        if len(ids) != 1:
            raise Blocked('单张验收状态库必须恰好一个任务')
        task_id = ids[0]
        task = store.task(task_id)
        payload = task['payload']
        if payload.get('slot') != 1 or payload.get('blocked_data') or payload.get('blocked_config'):
            raise Blocked('单张验收任务输入仍受阻塞')
        executor._provider(payload)
        # 下载并实际解码全部原色参考图，在唯一付费POST之前完成协议校验。
        for url in payload['original_images']:
            await executor._download(url)
        result.update(configuration_input_protocol_validated=True, task_id=task_id,
                      product_key=payload['product_key'], generation=payload['generation'],
                      color_option_id=payload['color']['color_option_id'])
        await executor.generate(task_id)
        artifact = store.task(task_id)['artifact']
        from PIL import Image
        with Image.open(artifact) as image:
            result['generated_dimensions'] = list(image.size)
        result['artifact'] = artifact
        result['request_receipt_saved'] = bool(store.task(task_id)['remote_receipt'])
        await executor.upload(task_id)
        receipt = json.loads(store.task(task_id)['upload_receipt'])
        data, mime = await executor._download(receipt['url'], pool=executor.upload_pool)
        with Image.open(io.BytesIO(data)) as image:
            result['uploaded_dimensions'] = list(image.size)
        result.update(state='verified', upload_get_verified=True, upload_mime=mime,
                      final_url_saved_in_state_db=True)
    except Exception as error:
        result.update(state='not_ready', error_type=type(error).__name__)
        if isinstance(error, Blocked):
            result['reason'] = str(error)
        result['generation_response_shape'] = transport.response_shape
    finally:
        result['business_post_counts'] = transport.counts
        result['state_db'] = str((output / 'smoke-state.sqlite3').resolve())
        result['executor_receipts'] = str((output / 'image-executor-receipts.sqlite3').resolve())
        executor.close()
        store.close()
    report = output / 'smoke-result.json'
    if report.exists():
        raise Blocked('禁止覆盖已有smoke结果')
    report.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    return result


def main():
    parser = argparse.ArgumentParser(description='单款单色slot1真实验收，绝不批量或提交商品')
    parser.add_argument('--snapshot', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--prompt-dir', required=True)
    parser.add_argument('--env-file', default=str(Path(__file__).resolve().parents[1] / '.env'),
                        help='本项目配置文件，默认使用项目根目录 .env')
    parser.add_argument('--execute-one', action='store_true')
    args = parser.parse_args()
    load_env(args.env_file)
    env = runtime_environment(os.environ)
    if env.get('IMAGE_DELIVERY_GENERATION_ENABLED') != 'true':
        raise Blocked('真实生图未显式启用')
    task_id = prepare(args.snapshot, args.output_dir, args.prompt_dir)
    if args.execute_one:
        print(json.dumps(asyncio.run(execute(args.output_dir, env)), ensure_ascii=False))
    else:
        print(json.dumps({'state': 'prepared_only', 'task_id': task_id}, ensure_ascii=False))


if __name__ == '__main__':
    main()
