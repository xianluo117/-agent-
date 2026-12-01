"""Task-only synthetic preview; no database, cookies, credentials or production auth.

Two fixed identities on two distinct loopback ports; never deploy this launcher.
Stop only this task process. Existing demo services are not used or changed.
"""
import argparse
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.read_web_demo import make_server
from selection_pipeline.read_demo import DemoRepository
from selection_pipeline.query_contracts import Principal, PUBLIC_FIELDS
from selection_pipeline.web_read import create_app


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=18768)
    args = parser.parse_args()
    servers = []
    try:
        for offset, role in enumerate(('exporter', 'viewer')):
            port = args.port + offset
            p = Principal('synthetic-' + role, frozenset({('demo-org', 'demo-shop')}),
                          PUBLIC_FIELDS if role == 'exporter' else frozenset({'id', 'title'}),
                          role == 'exporter', frozenset({'demo-batch'}))
            app = create_app(DemoRepository(), lambda request, identity=p: identity,
                             audit=lambda event: True,
                             trusted_origin=f'http://127.0.0.1:{port}', synthetic=True)
            server = make_server(app, port)
            servers.append(server)
            threading.Thread(target=server.serve_forever, daemon=True).start()
            print(f'SYNTHETIC ONLY {role}: http://127.0.0.1:{port}/products', flush=True)
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        for server in servers:
            server.shutdown()
            server.server_close()


if __name__ == '__main__':
    main()
