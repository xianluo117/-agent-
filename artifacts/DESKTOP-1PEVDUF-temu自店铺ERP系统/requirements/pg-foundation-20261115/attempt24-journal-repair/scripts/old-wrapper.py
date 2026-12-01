#!/usr/bin/python3 -I
"""Restricted login shell AND forced command. No business paths are read."""
import os
import sys

SELF = '/var/lib/pg-channel-a15-5a6fa776/restricted-wrapper'
# sshd invokes the configured login shell with -c <forced-command>.
if sys.argv != [SELF, '-c', SELF]:
    sys.exit(126)
if os.getuid() != 49371 or os.getgid() != 49371 or os.getgroups() not in ([], [49371]):
    sys.exit(126)
command = os.environ.get('SSH_ORIGINAL_COMMAND', '')
os.environ.clear()
if command == 'identity':
    print('channel=pg-channel-20261116-attempt15')
    print('uid=49371 gid=49371')
    print('hostname=' + os.uname().nodename)
elif command == 'probe':
    print('channel=pg-channel-20261116-attempt15 protocol=1 identity,probe only')
else:
    # Do not echo attacker-controlled arguments or environment.
    sys.exit(126)
