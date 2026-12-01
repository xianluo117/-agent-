"""Negative checks for the unchanged repository isolation runner; no real PG request."""
import socket
import sqlite3
import subprocess
import unittest

import psycopg


class IsolationChecks(unittest.TestCase):
    def test_postgres_calls_denied(self):
        for connect in (psycopg.connect, psycopg.Connection.connect, psycopg.AsyncConnection.connect):
            with self.assertRaisesRegex(RuntimeError, 'synthetic tests forbid PostgreSQL connections'):
                connect('host=127.0.0.1 port=5432 dbname=not-used')

    def test_external_dns_denied(self):
        with self.assertRaisesRegex(RuntimeError, 'forbid external DNS'):
            socket.getaddrinfo('dependency-repair-no-contact.invalid', 443)

    def test_external_connect_denied(self):
        with socket.socket() as connection:
            with self.assertRaisesRegex(RuntimeError, 'forbid non-loopback networking'):
                connection.connect(('192.0.2.1', 443))

    def test_subprocess_denied(self):
        with self.assertRaisesRegex(RuntimeError, 'forbid subprocesses'):
            subprocess.run(['not-executed-isolation-check'])

    def test_nonfixture_sqlite_denied(self):
        with self.assertRaisesRegex(RuntimeError, 'only temporary synthetic SQLite'):
            sqlite3.connect('not-created-by-dependency-repair.sqlite3')

    def test_environment_file_denied(self):
        with self.assertRaisesRegex(RuntimeError, 'forbid non-fixture environment files'):
            open('.env.dependency-repair-not-opened', 'r')
