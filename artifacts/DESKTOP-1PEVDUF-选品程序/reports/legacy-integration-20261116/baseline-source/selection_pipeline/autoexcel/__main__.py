"""完全离线的查询/选择 dry-run；不加载 .env、不创建真实模型客户端。"""

import argparse
import asyncio
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
import json
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from .adapter import AutoexcelClient, AutoexcelSettings, select_template, Requirements


def main(argv=None):
    parser = argparse.ArgumentParser(description='autoexcel 离线模板 dry-run，不接业务库或网络')
    parser.add_argument('command', choices=('query', 'select'))
    parser.add_argument('--snapshot', required=True, help='JSON：items 列表与 details（以模板ID为键）')
    parser.add_argument('--shop-id', required=True)
    parser.add_argument('--category', required=True)
    parser.add_argument('--sizes', required=True, nargs='+', help='完整商品尺码，不会裁剪')
    parser.add_argument('--file-name')
    parser.add_argument('--choice', help='仅模拟模型选择的模板ID，不是真实模型输出')
    args = parser.parse_args(argv)

    async def execute(snapshot):
        asyncio.get_running_loop().set_default_executor(
            ThreadPoolExecutor(max_workers=4, thread_name_prefix='selection-http'))

        def transport(request, timeout):
            url = urlsplit(request.full_url)
            if url.path == '/api/v1/templates':
                query = parse_qs(url.query, keep_blank_values=True)
                items = [item for item in snapshot['items']
                         if item.get('status') == 'enabled'
                         and item.get('shopId') == query['shopId'][0]
                         and query.get('fileName', [''])[0].lower() in item['fileName'].lower()]
                return json.dumps({'items': items, 'total': len(items)}).encode()
            return json.dumps(snapshot['details'][unquote(url.path.rsplit('/', 1)[1])]).encode()

        client = AutoexcelClient(AutoexcelSettings('http://localhost/api/v1', 'offline', retries=0), transport)
        candidates = await client.discover(Requirements(args.shop_id, args.category, tuple(args.sizes)),
                                           file_name=args.file_name)
        if args.command == 'query':
            return {'dry_run': True, 'candidates': [asdict(c) for c in candidates]}

        async def fake_selector(payload):
            return {'status': 'matched', 'templateId': args.choice}

        selection = await select_template(candidates, fake_selector if args.choice else None)
        return {'dry_run': True, 'simulated_selection': bool(args.choice), **asdict(selection)}

    try:
        snapshot = json.loads(Path(args.snapshot).read_text(encoding='utf-8-sig'))
        output = asyncio.run(execute(snapshot))
    except Exception:
        # 仅主线程统一输出；不回显快照、路径、凭据或第三方异常。
        parser.exit(2, 'autoexcel dry-run 失败；请检查参数及快照结构（详情已隐藏）\n')
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
