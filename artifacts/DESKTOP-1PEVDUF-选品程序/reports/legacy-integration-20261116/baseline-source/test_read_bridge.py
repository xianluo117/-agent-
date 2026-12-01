"""Actual loopback HTTP tests for the synthetic stdlib bridge (no credentials)."""
import socket
import threading
import time
import unittest

from tools.read_web_demo import make_server


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.servers = []
        self.clients = []
        self.calls = []

    def tearDown(self):
        for client in self.clients:
            client.close()
        for server, thread in self.servers:
            server.shutdown()
            server.server_close()
            thread.join(2)
            self.assertFalse(thread.is_alive())
            self.assertEqual(self.workers(server), [])

    async def app(self, scope, receive, send):
        self.calls.append(await receive())
        await send({'type': 'http.response.start', 'status': 200, 'headers': []})
        await send({'type': 'http.response.body', 'body': b'healthy'})

    def start(self, **kwargs):
        server = make_server(self.app, **kwargs)
        thread = threading.Thread(target=server.serve_forever,
                                  kwargs={'poll_interval': .01})
        thread.start()
        self.servers.append((server, thread))
        return server

    def connect(self, server):
        client = socket.create_connection(server.server_address, timeout=1)
        self.clients.append(client)
        return client

    def workers(self, server):
        with server._workers_lock:
            return list(server._workers.items())

    def wait_for(self, condition, timeout=1.5):
        end = time.monotonic() + timeout
        while not condition():
            if time.monotonic() >= end:
                self.fail('condition did not become true before timeout')
            threading.Event().wait(.005)

    def healthy(self, server):
        client = self.connect(server)
        start = time.monotonic()
        client.sendall(b'GET / HTTP/1.0\r\nHost: localhost\r\n\r\n')
        chunks = []
        while True:
            chunk = client.recv(4096)
            if not chunk:
                break
            chunks.append(chunk)
        self.assertIn(b'200 OK', b''.join(chunks))
        self.assertTrue(b''.join(chunks).endswith(b'healthy'))
        self.assertLess(time.monotonic() - start, .8)
        client.close()

    def assert_closed(self, client):
        client.settimeout(.5)
        try:
            self.assertEqual(client.recv(4096), b'')
        except (ConnectionResetError, ConnectionAbortedError):
            pass

    def test_idle_preconnect_and_partial_header_do_not_block_healthy(self):
        server = self.start(max_connections=3, idle_timeout=1, request_timeout=2)
        self.connect(server)  # Accepted TCP preconnect with no HTTP bytes.
        partial = self.connect(server)
        partial.sendall(b'GET / HTTP/1.0\r\nHost:')
        self.wait_for(lambda: len(self.workers(server)) == 2)
        self.healthy(server)

    def test_partial_body_does_not_block_healthy(self):
        server = self.start(max_connections=2, idle_timeout=1, request_timeout=2)
        slow = self.connect(server)
        slow.sendall(b'POST / HTTP/1.0\r\nContent-Length: 10\r\n\r\nx')
        self.wait_for(lambda: len(self.workers(server)) == 1)
        self.healthy(server)
        self.assertEqual(len(self.calls), 1)

    def test_admission_bound_rejects_excess_without_queued_workers(self):
        server = self.start(max_connections=2, idle_timeout=2, request_timeout=3)
        first, second = self.connect(server), self.connect(server)
        self.wait_for(lambda: len(self.workers(server)) == 2)
        for _ in range(12):
            extra = self.connect(server)
            self.assert_closed(extra)
            self.assertEqual(len(self.workers(server)), 2)
        first.close()
        self.wait_for(lambda: len(self.workers(server)) == 1)
        self.healthy(server)
        second.close()

    def test_idle_timeout_reclaims_capacity(self):
        server = self.start(max_connections=1, idle_timeout=.15, request_timeout=1)
        idle = self.connect(server)
        self.wait_for(lambda: len(self.workers(server)) == 1)
        self.wait_for(lambda: not self.workers(server))
        self.assert_closed(idle)
        self.healthy(server)

    def test_absolute_deadline_defeats_header_and_body_drip(self):
        for prefix in (b'GET / HTTP/1.0\r\nX-Slow: ',
                       b'POST / HTTP/1.0\r\nContent-Length: 8192\r\n\r\n'):
            with self.subTest(prefix=prefix):
                server = self.start(max_connections=2, idle_timeout=.25, request_timeout=.5)
                slow = self.connect(server)
                slow.sendall(prefix)
                self.wait_for(lambda: len(self.workers(server)) == 1)
                worker = self.workers(server)[0][0]
                start = time.monotonic()
                while worker.is_alive() and time.monotonic() - start < 1.2:
                    try:
                        slow.sendall(b'x')
                    except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
                        break
                    self.healthy(server)
                    threading.Event().wait(.04)  # Well below idle timeout.
                worker.join(.3)
                self.assertFalse(worker.is_alive())
                self.assertLess(time.monotonic() - start, 1)
                self.assert_closed(slow)
                self.healthy(server)

    def test_shutdown_closes_live_sockets_and_joins_workers(self):
        server = self.start(max_connections=3, idle_timeout=30, request_timeout=60)
        clients = [self.connect(server) for _ in range(3)]
        clients[1].sendall(b'GET / HTTP/1.0\r\nX:')
        clients[2].sendall(b'POST / HTTP/1.0\r\nContent-Length: 100\r\n\r\nx')
        self.wait_for(lambda: len(self.workers(server)) == 3)
        workers = self.workers(server)
        start = time.monotonic()
        server.shutdown()
        self.assertLess(time.monotonic() - start, 1)
        for worker, connection in workers:
            self.assertFalse(worker.is_alive())
            self.assertEqual(connection.fileno(), -1)
        for client in clients:
            self.assert_closed(client)
        server.server_close()
        server.server_close()  # Close is idempotent.
        self.assertEqual(server.socket.fileno(), -1)

    def test_server_close_alone_releases_workers(self):
        server = self.start(idle_timeout=30, request_timeout=60)
        client = self.connect(server)
        self.wait_for(lambda: len(self.workers(server)) == 1)
        workers = self.workers(server)
        server.server_close()
        self.assert_closed(client)
        self.assertTrue(all(not worker.is_alive() for worker, _ in workers))

    def test_short_body_never_dispatches_application(self):
        server = self.start()
        client = self.connect(server)
        client.sendall(b'POST / HTTP/1.0\r\nContent-Length: 8\r\n\r\nx')
        client.shutdown(socket.SHUT_WR)
        self.assert_closed(client)
        self.assertEqual(self.calls, [])

    def test_uncooperative_app_shutdown_is_bounded_and_reported(self):
        entered, release = threading.Event(), threading.Event()

        async def blocked_app(scope, receive, send):
            entered.set()
            release.wait(3)
            await self.app(scope, receive, send)

        server = make_server(blocked_app, request_timeout=.2)
        thread = threading.Thread(target=server.serve_forever,
                                  kwargs={'poll_interval': .01})
        thread.start()
        self.servers.append((server, thread))
        client = self.connect(server)
        client.sendall(b'GET / HTTP/1.0\r\n\r\n')
        self.assertTrue(entered.wait(1))
        workers = self.workers(server)
        try:
            start = time.monotonic()
            server.shutdown()
            self.assertLess(time.monotonic() - start, .8)
            self.assertEqual(server.lingering_workers, 1)
            self.assertTrue(workers[0][0].daemon)
            self.assertEqual(workers[0][1].fileno(), -1)
            self.assert_closed(client)
        finally:
            release.set()
            workers[0][0].join(1)
        self.assertEqual(server.lingering_workers, 0)

    def test_invalid_bounds_rejected(self):
        for kwargs in ({'max_connections': 0}, {'max_connections': 65}, {'max_connections': 1.5},
                       {'max_connections': True}, {'idle_timeout': 0},
                       {'request_timeout': -1}, {'request_timeout': float('inf')},
                       {'idle_timeout': float('nan')}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                make_server(self.app, **kwargs)


if __name__ == '__main__':
    unittest.main()
