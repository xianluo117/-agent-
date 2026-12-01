"""Offline safety gates only: never execute live validation during discovery."""
import contextlib
import io
import traceback
import unittest
from unittest.mock import patch, MagicMock, call

from tools import validate_pg_live as live


def approved():
    return ['--execute', '--approve-task', live.TASK, '--host', live.HOST,
            '--port', str(live.PORT), '--database', live.DATABASE,
            '--owner-role', live.OWNER, '--reader-role', live.READER,
            '--confirm', live.CONFIRM]


class LiveGateTests(unittest.TestCase):
    def call(self, args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            result = live.main(args)
        return result, output.getvalue()

    def test_default_and_explicit_plan_do_not_import_connect_or_prompt(self):
        with patch.object(live, 'execute') as execute, patch.object(live.getpass, 'getpass') as password:
            for args in ([], ['--plan'], ['--plan', '--host', 'untrusted']):
                result, output = self.call(args)
                self.assertEqual(result, 0)
                self.assertIn('PLAN ONLY', output)
            execute.assert_not_called()
            password.assert_not_called()

    def test_each_missing_or_wrong_authorization_field_blocks_execution(self):
        with patch.object(live, 'execute') as execute, patch.object(live.getpass, 'getpass') as password:
            args = approved()
            for index in range(1, len(args), 2):
                for replacement in ([], [args[index], 'wrong-secret']):
                    candidate = args[:index] + replacement + args[index + 2:]
                    result, output = self.call(candidate)
                    self.assertEqual(result, 1)
                    self.assertNotIn('wrong-secret', output)
            execute.assert_not_called()
            password.assert_not_called()

    def test_ambient_pg_names_rejected_before_prompt_or_engine(self):
        for name in ('PGSERVICE','PGPASSFILE','PGSSLKEY','pgservicefile'):
            with patch.dict(live.os.environ,{name:'do-not-read-secret-value'},clear=True), \
                    patch.object(live,'password_url') as password, patch('sqlalchemy.create_engine') as create:
                with self.assertRaises(live.GateError):
                    live.execute(live.parser().parse_args(approved()))
                password.assert_not_called(); create.assert_not_called()
        self.assertEqual(live.CONNECTION_QUERY['sslmode'],'disable')
        self.assertEqual(live.CONNECTION_QUERY['gssencmode'],'disable')

    def test_direct_execute_unapproved_does_not_connect(self):
        with patch('sqlalchemy.create_engine') as create, patch.object(live, 'password_url') as password:
            with self.assertRaises(live.GateError):
                live.execute(live.parser().parse_args([]))
            create.assert_not_called()
            password.assert_not_called()

    def test_execute_only_passes_exact_gate_and_redacts_driver_error(self):
        with patch.object(live, 'execute', side_effect=RuntimeError('postgresql://user:secret@host')) as execute:
            result, output = self.call(approved())
            self.assertEqual(result, 1)
            self.assertNotIn('secret@', output)
            execute.assert_called_once()

    def test_unknown_arguments_and_conflicting_modes_are_redacted(self):
        for args in (['--password=secret'], ['--port', 'secret'], ['--plan', '--execute']):
            result, output = self.call(args)
            self.assertEqual(result, 1)
            self.assertNotIn('secret', output)

    def test_url_validation_rejects_arbitrary_target_and_settings(self):
        from sqlalchemy.engine import URL
        base = URL.create('postgresql+psycopg', username=live.OWNER, password='synthetic',
            host=live.HOST, port=live.PORT, database=live.DATABASE,
            query=live.CONNECTION_QUERY)
        self.assertEqual(live.validate_url(base, live.OWNER), base)
        for changes in ({'host': 'localhost'}, {'host': 'remote.invalid'}, {'port': 5432},
                        {'database': 'postgres'}, {'username': 'postgres'}, {'password': ''},
                        {'drivername': 'postgresql'}, {'query': {}},
                        {'query': {'service': 'secret'}}):
            with self.subTest(changes=changes), self.assertRaises(live.GateError):
                live.validate_url(base.set(**changes), live.OWNER)

    def test_password_is_secure_prompt_only_and_empty_rejected(self):
        with patch.object(live.getpass, 'getpass', return_value='synthetic') as prompt:
            url = live.password_url(live.READER)
            self.assertEqual(url.username, live.READER)
            prompt.assert_called_once_with(live.READER + ' password: ')
        with patch.object(live.getpass, 'getpass', return_value=''):
            with self.assertRaises(live.GateError):
                live.password_url(live.READER)

    def test_provider_is_not_called_until_every_authorization_field_passes(self):
        provider = MagicMock(return_value='synthetic')
        argv = approved()
        candidates = [[], ['--plan']]
        for index in range(1, len(argv), 2):
            candidates.append(argv[:index] + argv[index + 2:])
            replacement = '1' if argv[index] == '--port' else 'wrong'
            candidates.append(argv[:index + 1] + [replacement] + argv[index + 2:])
        with patch.dict(live.os.environ, {}, clear=True), patch('sqlalchemy.create_engine') as create:
            for candidate in candidates:
                with self.subTest(candidate=candidate), self.assertRaises(live.GateError):
                    live.execute(live.parser().parse_args(candidate), credential_provider=provider)
            provider.assert_not_called()
            create.assert_not_called()

    def test_plan_never_requests_injected_credentials(self):
        provider = MagicMock(return_value='synthetic')
        execute = live.execute
        with patch.object(live, 'execute', side_effect=lambda args: execute(args, provider)) as run:
            for argv in ([], ['--plan']):
                result, output = self.call(argv)
                self.assertEqual(result, 0)
                self.assertIn('PLAN ONLY', output)
            run.assert_not_called()
            provider.assert_not_called()

    def test_ambient_guard_precedes_injected_provider(self):
        provider = MagicMock(return_value='synthetic')
        for name in ('PGSERVICE', 'PGPASSFILE', 'PGPASSWORD', 'pgservicefile'):
            with patch.dict(live.os.environ, {name: 'secret'}, clear=True), \
                    patch('sqlalchemy.create_engine') as create:
                with self.assertRaises(live.GateError):
                    live.execute(live.parser().parse_args(approved()), provider)
                with self.assertRaises(live.GateError):
                    live.password_url(live.OWNER, provider)
                provider.assert_not_called()
                create.assert_not_called()

    def test_provider_receives_exact_roles_without_prompt_or_persistence(self):
        provider = MagicMock(side_effect=['owner-synthetic', 'reader-synthetic'])
        args = live.parser().parse_args(approved())
        original_args = vars(args).copy()
        original_globals = vars(live).copy()
        with patch.dict(live.os.environ, {}, clear=True), \
                patch.object(live.getpass, 'getpass') as prompt, \
                patch('builtins.open') as opened, \
                patch('pathlib.Path.write_text') as write_text, \
                patch('pathlib.Path.write_bytes') as write_bytes, \
                patch('sqlalchemy.create_engine', side_effect=RuntimeError('offline stop')) as create:
            with self.assertRaisesRegex(RuntimeError, 'offline stop'):
                live.execute(args, credential_provider=provider)
            self.assertEqual(provider.call_args_list, [call(live.OWNER), call(live.READER)])
            self.assertEqual(create.call_args.args[0].password, 'owner-synthetic')
            prompt.assert_not_called()
            opened.assert_not_called()
            write_text.assert_not_called()
            write_bytes.assert_not_called()
            self.assertEqual(dict(live.os.environ), {})
        self.assertEqual(vars(args), original_args)
        self.assertEqual(vars(live), original_globals)

    def test_provider_rejects_invalid_roles_and_passwords_without_repr(self):
        class Secret:
            def __str__(self):
                raise AssertionError('must not stringify secret')

            def __repr__(self):
                raise AssertionError('must not represent secret')

        with patch.dict(live.os.environ, {}, clear=True):
            provider = MagicMock(return_value='synthetic')
            with self.assertRaises(live.GateError):
                live.password_url('postgres', provider)
            provider.assert_not_called()
            for value in (None, '', b'secret', 123, Secret()):
                with self.assertRaises(live.GateError):
                    live.password_url(live.OWNER, lambda role: value)

    def test_provider_exceptions_are_redacted_for_direct_and_cli_callers(self):
        execute = live.execute
        for error in (RuntimeError('provider-secret'), KeyboardInterrupt('provider-secret'),
                      SystemExit('provider-secret')):
            provider = MagicMock(side_effect=error)
            with patch.dict(live.os.environ, {}, clear=True), patch('sqlalchemy.create_engine') as create:
                try:
                    execute(live.parser().parse_args(approved()), provider)
                except live.GateError:
                    rendered = traceback.format_exc()
                else:
                    self.fail('provider error was not rejected')
                self.assertNotIn('provider-secret', rendered)
                with patch.object(live, 'execute', side_effect=lambda args: execute(args, provider)):
                    result, output = self.call(approved())
                self.assertEqual(result, 1)
                self.assertNotIn('provider-secret', output)
                create.assert_not_called()

    def test_absence_rejects_existing_schema_or_version(self):
        for values in ([True], [False, True]):
            conn = MagicMock()
            conn.scalar.side_effect = values
            with self.assertRaises(live.GateError):
                live.absent(conn)

    def test_identity_rejects_privileged_roles_and_wrong_database(self):
        conn = MagicMock()
        conn.execute.return_value.one.return_value = (live.DATABASE, live.OWNER, live.OWNER)
        conn.execute.return_value.all.return_value = [(live.OWNER, True, False, False, False, False),
                                                     (live.READER, False, False, False, False, False)]
        with self.assertRaises(live.GateError):
            live.identity(conn, live.OWNER)
        conn.execute.return_value.one.return_value = ('other', live.OWNER, live.OWNER)
        with self.assertRaises(live.GateError):
            live.identity(conn, live.OWNER)

    def test_identity_requires_pg16_or_pg18_no_memberships_and_no_reader_create_temp(self):
        def connection():
            conn = MagicMock()
            conn.execute.return_value.one.return_value = (live.DATABASE, live.OWNER, live.OWNER)
            conn.execute.return_value.all.return_value = [
                (live.OWNER, False, False, False, False, False),
                (live.READER, False, False, False, False, False)]
            conn.exec_driver_sql.return_value.scalar.return_value = '160006'
            conn.scalar.side_effect = [False, False]
            return conn
        for version in ('160000', '160006', '180000', '180007'):
            with self.subTest(accepted_version=version):
                conn = connection()
                conn.exec_driver_sql.return_value.scalar.return_value = version
                live.identity(conn, live.OWNER)
        for version in ('150999', '170000', '170007', '190000', '190007'):
            with self.subTest(rejected_version=version):
                conn = connection()
                conn.exec_driver_sql.return_value.scalar.return_value = version
                with self.assertRaises(live.GateError):
                    live.identity(conn, live.OWNER)
        for flags in ([True], [False, True]):
            conn = connection()
            conn.scalar.side_effect = flags
            with self.assertRaises(live.GateError):
                live.identity(conn, live.OWNER)

    def test_cleanup_guard_requires_exact_marker_and_owner(self):
        for row in ((live.OWNER, 'other-token'), ('postgres', 'token')):
            conn = MagicMock()
            conn.execute.return_value.one.return_value = row
            with patch.object(live, 'identity'), self.assertRaises(live.GateError):
                live.ownership(conn, 'token', schema=False)

    def test_cleanup_rejects_unowned_business_revision(self):
        conn = MagicMock()
        conn.execute.return_value.one.return_value = (live.OWNER, 'token')
        conn.exec_driver_sql.return_value.scalars.return_value = ['0002_product_numbers']
        with patch.object(live, 'identity'), self.assertRaises(live.GateError):
            live.ownership(conn, 'token', schema=True)

    def test_migration_uses_existing_online_script_and_injected_config(self):
        from sqlalchemy.engine import URL
        url = URL.create('postgresql+psycopg', username=live.OWNER, password='synthetic',
                         host=live.HOST, port=live.PORT, database=live.DATABASE,
                         query=live.CONNECTION_QUERY)
        with patch('alembic.command.upgrade') as upgrade:
            live.migrate(url, 'up')
        cfg, target = upgrade.call_args.args
        self.assertIsNone(cfg.config_file_name)
        self.assertTrue(cfg.attributes['allow_online'])
        self.assertEqual(cfg.attributes['url'], url)
        self.assertEqual(target, '0001_read_projection')


if __name__ == '__main__':
    unittest.main()
