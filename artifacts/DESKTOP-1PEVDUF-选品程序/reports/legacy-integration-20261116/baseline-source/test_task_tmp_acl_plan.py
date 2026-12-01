"""Static contract for the scoped hardening script; never executes PowerShell/ACL."""
from pathlib import Path
import unittest

class TmpAclPlanTests(unittest.TestCase):
    def test_single_scoped_mutation_preserves_host_entries_by_construction(self):
        text=Path('tools/harden_task_tmp.ps1').read_text(encoding='utf-8')
        self.assertEqual(text.count('Set-Acl -LiteralPath'),1)
        self.assertIn('SetAccessRuleProtection($true, $true)',text)
        self.assertIn("@('S-1-5-11','S-1-5-32-545')",text)
        self.assertIn("$rule.AccessControlType -eq 'Allow'",text)
        self.assertIn("Modify, Synchronize",text)
        self.assertIn("$a.Sddl -ne $backup.sddl",text)
        self.assertIn('ReparsePoint',text)
        for forbidden in ('ExecutionPolicy','icacls','SetOwner','TakeOwnership','-Recurse'):
            self.assertNotIn(forbidden,text)
