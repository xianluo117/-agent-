"""Regression: unsupported local bootstrap cannot create or mutate resources."""
import contextlib
import io
import unittest
from unittest.mock import patch
from tools import run_task_pg_cluster

class TaskClusterGateTests(unittest.TestCase):
    def test_known_unsupported_bootstrap_stops_before_any_side_effect(self):
        with patch('subprocess.run') as run, patch('pathlib.Path.mkdir') as mkdir, \
             patch('pathlib.Path.write_text') as write, patch('secrets.token_urlsafe') as password:
            output=io.StringIO()
            with contextlib.redirect_stderr(output):
                result=run_task_pg_cluster.main(['--approve-task',run_task_pg_cluster.TASK])
            self.assertEqual(result,2)
            self.assertIn('BLOCKED',output.getvalue())
            for operation in (run,mkdir,write,password):operation.assert_not_called()
