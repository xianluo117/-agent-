#!/usr/bin/python3 -I
"""Fixed channel infrastructure updater. No subprocess/account tools/application reads."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

TREE = Path('/var/lib/pg-channel-a15-5a6fa776')
STAGE = Path('/var/lib/pg-channel-a23-upgrade-20261116')
HERE = Path(__file__).resolve().parent
USER = 'pgb_a15_5a6fa776'
ID = 49371
TAG = 'pg-channel-20261116-attempt15-5a6fa776'
PIN = {
    'old-wrapper.py': ('4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b', 831),
    'restricted-wrapper.py': ('50a379a28ae82501e3d8890c44f57131ab0ce431b21d28edbb6ebbe633db12a4', 7522),
    'old-receipt.json': ('86268a26e89cff4354e4bad71df2e0f8b880b0fd50f7a8868953c36063bfec39', 567),
    'new-receipt.json': ('894424a45d9e1736812017df1358c8ae31bc73311a46a575ed91e075717b7e5a', 569),
    'authorized_keys.expected': ('714b1f186601250ea46e32b3623347320bf24ccb3412081de3e7d31c488e4730', 266),
}
PAYLOADS = {'old-wrapper.py': 'IyEvdXNyL2Jpbi9weXRob24zIC1JCiIiIlJlc3RyaWN0ZWQgbG9naW4gc2hlbGwgQU5EIGZvcmNlZCBjb21tYW5kLiBObyBidXNpbmVzcyBwYXRocyBhcmUgcmVhZC4iIiIKaW1wb3J0IG9zCmltcG9ydCBzeXMKClNFTEYgPSAnL3Zhci9saWIvcGctY2hhbm5lbC1hMTUtNWE2ZmE3NzYvcmVzdHJpY3RlZC13cmFwcGVyJwojIHNzaGQgaW52b2tlcyB0aGUgY29uZmlndXJlZCBsb2dpbiBzaGVsbCB3aXRoIC1jIDxmb3JjZWQtY29tbWFuZD4uCmlmIHN5cy5hcmd2ICE9IFtTRUxGLCAnLWMnLCBTRUxGXToKICAgIHN5cy5leGl0KDEyNikKaWYgb3MuZ2V0dWlkKCkgIT0gNDkzNzEgb3Igb3MuZ2V0Z2lkKCkgIT0gNDkzNzEgb3Igb3MuZ2V0Z3JvdXBzKCkgbm90IGluIChbXSwgWzQ5MzcxXSk6CiAgICBzeXMuZXhpdCgxMjYpCmNvbW1hbmQgPSBvcy5lbnZpcm9uLmdldCgnU1NIX09SSUdJTkFMX0NPTU1BTkQnLCAnJykKb3MuZW52aXJvbi5jbGVhcigpCmlmIGNvbW1hbmQgPT0gJ2lkZW50aXR5JzoKICAgIHByaW50KCdjaGFubmVsPXBnLWNoYW5uZWwtMjAyNjExMTYtYXR0ZW1wdDE1JykKICAgIHByaW50KCd1aWQ9NDkzNzEgZ2lkPTQ5MzcxJykKICAgIHByaW50KCdob3N0bmFtZT0nICsgb3MudW5hbWUoKS5ub2RlbmFtZSkKZWxpZiBjb21tYW5kID09ICdwcm9iZSc6CiAgICBwcmludCgnY2hhbm5lbD1wZy1jaGFubmVsLTIwMjYxMTE2LWF0dGVtcHQxNSBwcm90b2NvbD0xIGlkZW50aXR5LHByb2JlIG9ubHknKQplbHNlOgogICAgIyBEbyBub3QgZWNobyBhdHRhY2tlci1jb250cm9sbGVkIGFyZ3VtZW50cyBvciBlbnZpcm9ubWVudC4KICAgIHN5cy5leGl0KDEyNikK', 'restricted-wrapper.py': 'IyEvdXNyL2Jpbi9weXRob24zIC1JCiIiIkZpeGVkIG1ldGFkYXRhLW9ubHkgaW52ZW50b3J5LCBsb2FkZWQgb25seSBieSB0cnVzdGVkIHJlc3RyaWN0ZWQgd3JhcHBlci4iIiIKaW1wb3J0IGVycm5vCmltcG9ydCBqc29uCmltcG9ydCBvcwppbXBvcnQgc2lnbmFsCmltcG9ydCBzdGF0CgpQUk9KRUNUID0gJy93d3cvd3d3cm9vdC90ZW11cHJvZHVjdGFubGF5JwojIEIgc291cmNlIGNvbmZpZy50cyBsb2NhbC1kZWZhdWx0IGNhbmRpZGF0ZXMsIE5PVCByZXNvbHZlZCBDIERBVEFfRElSLgpDQU5ESURBVEVTID0gKCdkYXRhJywgJ2RhdGEvZGF0YWJhc2UnLCAnZGF0YS9kYXRhYmFzZS90ZW11LWFuYWx5dGljcy5zcWxpdGUnLAogICAgICAgICAgICAgICdkYXRhL2ltYWdlcycsICdkYXRhL2ltcG9ydHMnLCAnZGF0YS9iYWNrdXBzJywgJ2RhdGEvdGVtcCcsCiAgICAgICAgICAgICAgJ2RhdGEvemhpaG91LWluYm91bmQtbGFiZWxzJywgJ2RhdGEvemhpaG91LWluYm91bmQtdGFza3MnKQpNQVhfSlNPTiA9IDE2Mzg0ClRJTUVPVVRfU0VDT05EUyA9IDUKCmNsYXNzIERpc2NvdmVyeUVycm9yKEV4Y2VwdGlvbik6CiAgICBkZWYgX19pbml0X18oc2VsZiwgY29kZSwgcGF0aCwgcGVybWlzc2lvbj1Ob25lKToKICAgICAgICBzZWxmLmNvZGUsIHNlbGYucGF0aCwgc2VsZi5wZXJtaXNzaW9uID0gY29kZSwgcGF0aCwgcGVybWlzc2lvbgoKY2xhc3MgRGVhZGxpbmUoRXhjZXB0aW9uKToKICAgIHBhc3MKCmRlZiBwYXJzZV9vcGVyYXRpb24odmFsdWUpOgogICAgcmV0dXJuIHZhbHVlIGlmIHZhbHVlIGluICgnaWRlbnRpdHknLCAncHJvYmUnLCAnaW52ZW50b3J5LWRpc2NvdmVyeScpIGVsc2UgTm9uZQoKZGVmIGNvbXBvbmVudHMocmVsYXRpdmUpOgogICAgIyBGaXhlZCBtZW1iZXJzaGlwIGZpcnN0OiBubyBhcmJpdHJhcnkgdXNlciBwYXRoIG9yIHByZWZpeC1iYXNlZCBjb250YWlubWVudC4KICAgIGlmIHJlbGF0aXZlIG5vdCBpbiBDQU5ESURBVEVTOgogICAgICAgIHJhaXNlIERpc2NvdmVyeUVycm9yKCdOT1RfQUxMT1dMSVNURUQnLCBQUk9KRUNUKQogICAgcGFydHMgPSByZWxhdGl2ZS5zcGxpdCgnLycpCiAgICBpZiBhbnkocCBpbiAoJycsICcuJywgJy4uJykgb3IgJy8nIGluIHAgb3IgJ1xcJyBpbiBwIGZvciBwIGluIHBhcnRzKToKICAgICAgICByYWlzZSBEaXNjb3ZlcnlFcnJvcignSU5WQUxJRF9DT01QT05FTlQnLCBQUk9KRUNUKQogICAgcmV0dXJuIHBhcnRzCgpkZWYgbWV0YWRhdGEocGF0aCwgcyk6CiAgICBraW5kID0gKCdzeW1saW5rJyBpZiBzdGF0LlNfSVNMTksocy5zdF9tb2RlKSBlbHNlICdkaXJlY3RvcnknIGlmIHN0YXQuU19JU0RJUihzLnN0X21vZGUpCiAgICAgICAgICAgIGVsc2UgJ2ZpbGUnIGlmIHN0YXQuU19JU1JFRyhzLnN0X21vZGUpIGVsc2UgJ290aGVyJykKICAgIHJldHVybiB7J3BhdGgnOiBwYXRoLCAnc3RhdHVzJzogJ1NZTUxJTktfTk9UX0ZPTExPV0VEJyBpZiBraW5kID09ICdzeW1saW5rJyBlbHNlICdNRVRBREFUQScsCiAgICAgICAgICAgICd0eXBlJzoga2luZCwgJ3VpZCc6IHMuc3RfdWlkLCAnZ2lkJzogcy5zdF9naWQsICdtb2RlJzogZm9ybWF0KHN0YXQuU19JTU9ERShzLnN0X21vZGUpLCAnMDRvJyksCiAgICAgICAgICAgICdzaXplJzogcy5zdF9zaXplfQoKZGVmIHNhbWVfaW5vZGUoYSwgYik6CiAgICByZXR1cm4gKGEuc3RfZGV2LCBhLnN0X2lubywgYS5zdF9tb2RlLCBhLnN0X3VpZCwgYS5zdF9naWQpID09IChiLnN0X2RldiwgYi5zdF9pbm8sIGIuc3RfbW9kZSwgYi5zdF91aWQsIGIuc3RfZ2lkKQoKZGVmIG1hcHBlZF9lcnJvcihleGMsIHBhdGgsIHBhcmVudCk6CiAgICBpZiBleGMuZXJybm8gPT0gZXJybm8uRU5PRU5UOiByZXR1cm4gRGlzY292ZXJ5RXJyb3IoJ0FCU0VOVCcsIHBhdGgpCiAgICBpZiBleGMuZXJybm8gaW4gKGVycm5vLkVBQ0NFUywgZXJybm8uRVBFUk0pOgogICAgICAgIHJldHVybiBEaXNjb3ZlcnlFcnJvcignUEVSTUlTU0lPTl9ERU5JRUQnLCBwYXRoLCAnc2VhcmNoIG9uICcgKyBwYXJlbnQgKyAnOyBtZXRhZGF0YSBhY2Nlc3MgdG8gZXhhY3QgZW50cnknKQogICAgaWYgZXhjLmVycm5vIGluIChlcnJuby5FTE9PUCwgZXJybm8uRU5PVERJUik6IHJldHVybiBEaXNjb3ZlcnlFcnJvcignTk9OX0RJUkVDVE9SWV9PUl9TWU1MSU5LJywgcGF0aCkKICAgIHJldHVybiBEaXNjb3ZlcnlFcnJvcignTUVUQURBVEFfSU9fRVJST1InLCBwYXRoKQoKZGVmIG9wZW5fZGlyKHBhcmVudF9mZCwgbmFtZSwgcGF0aCwgcGFyZW50X3BhdGgpOgogICAgdHJ5OgogICAgICAgIGJlZm9yZSA9IG9zLnN0YXQobmFtZSwgZGlyX2ZkPXBhcmVudF9mZCwgZm9sbG93X3N5bWxpbmtzPUZhbHNlKQogICAgICAgIGlmIHN0YXQuU19JU0xOSyhiZWZvcmUuc3RfbW9kZSk6IHJhaXNlIERpc2NvdmVyeUVycm9yKCdTWU1MSU5LX05PVF9GT0xMT1dFRCcsIHBhdGgpCiAgICAgICAgaWYgbm90IHN0YXQuU19JU0RJUihiZWZvcmUuc3RfbW9kZSk6IHJhaXNlIERpc2NvdmVyeUVycm9yKCdOT1RfRElSRUNUT1JZJywgcGF0aCkKICAgICAgICBmZCA9IG9zLm9wZW4obmFtZSwgb3MuT19QQVRIIHwgb3MuT19ESVJFQ1RPUlkgfCBvcy5PX05PRk9MTE9XIHwgb3MuT19DTE9FWEVDLCBkaXJfZmQ9cGFyZW50X2ZkKQogICAgZXhjZXB0IE9TRXJyb3IgYXMgZXhjOgogICAgICAgIHJhaXNlIG1hcHBlZF9lcnJvcihleGMsIHBhdGgsIHBhcmVudF9wYXRoKSBmcm9tIE5vbmUKICAgIHRyeToKICAgICAgICBhZnRlciA9IG9zLmZzdGF0KGZkKQogICAgICAgIGFnYWluID0gb3Muc3RhdChuYW1lLCBkaXJfZmQ9cGFyZW50X2ZkLCBmb2xsb3dfc3ltbGlua3M9RmFsc2UpCiAgICAgICAgaWYgbm90IHNhbWVfaW5vZGUoYmVmb3JlLCBhZnRlcikgb3Igbm90IHNhbWVfaW5vZGUoYWZ0ZXIsIGFnYWluKToKICAgICAgICAgICAgcmFpc2UgRGlzY292ZXJ5RXJyb3IoJ1JBQ0VfREVURUNURUQnLCBwYXRoKQogICAgICAgIHJldHVybiBmZCwgYWZ0ZXIKICAgIGV4Y2VwdCBCYXNlRXhjZXB0aW9uOgogICAgICAgIG9zLmNsb3NlKGZkKQogICAgICAgIHJhaXNlCgpkZWYgaW5zcGVjdF9jYW5kaWRhdGUocHJvamVjdF9mZCwgcmVsYXRpdmUpOgogICAgcGFydHMgPSBjb21wb25lbnRzKHJlbGF0aXZlKQogICAgZmQgPSBwcm9qZWN0X2ZkCiAgICBvcGVuZWQgPSBbXQogICAgcGFyZW50X3BhdGggPSBQUk9KRUNUCiAgICB0cnk6CiAgICAgICAgZm9yIG5hbWUgaW4gcGFydHNbOi0xXToKICAgICAgICAgICAgcGF0aCA9IHBhcmVudF9wYXRoICsgJy8nICsgbmFtZQogICAgICAgICAgICBmZCwgXyA9IG9wZW5fZGlyKGZkLCBuYW1lLCBwYXRoLCBwYXJlbnRfcGF0aCkKICAgICAgICAgICAgb3BlbmVkLmFwcGVuZChmZCkKICAgICAgICAgICAgcGFyZW50X3BhdGggPSBwYXRoCiAgICAgICAgcGF0aCA9IHBhcmVudF9wYXRoICsgJy8nICsgcGFydHNbLTFdCiAgICAgICAgdHJ5OgogICAgICAgICAgICBzID0gb3Muc3RhdChwYXJ0c1stMV0sIGRpcl9mZD1mZCwgZm9sbG93X3N5bWxpbmtzPUZhbHNlKQogICAgICAgIGV4Y2VwdCBPU0Vycm9yIGFzIGV4YzoKICAgICAgICAgICAgcmFpc2UgbWFwcGVkX2Vycm9yKGV4YywgcGF0aCwgcGFyZW50X3BhdGgpIGZyb20gTm9uZQogICAgICAgIHJldHVybiBtZXRhZGF0YShwYXRoLCBzKQogICAgZmluYWxseToKICAgICAgICBmb3IgaXRlbSBpbiByZXZlcnNlZChvcGVuZWQpOiBvcy5jbG9zZShpdGVtKQoKZGVmIGRpc2NvdmVyKCk6CiAgICByb290X2ZkID0gTm9uZQogICAgb3BlbmVkID0gW10KICAgIHJlY29yZHMgPSBbXQogICAgdHJ5OgogICAgICAgICMgTGludXggT19QQVRIIG5lZWRzIHNlYXJjaCwgbm90IGRpcmVjdG9yeSBsaXN0aW5nL3JlYWQgcGVybWlzc2lvbjsgbm8gc2NhbmRpci4KICAgICAgICByb290X2ZkID0gb3Mub3BlbignLycsIG9zLk9fUEFUSCB8IG9zLk9fRElSRUNUT1JZIHwgb3MuT19OT0ZPTExPVyB8IG9zLk9fQ0xPRVhFQykKICAgICAgICBpZiBub3Qgc3RhdC5TX0lTRElSKG9zLmZzdGF0KHJvb3RfZmQpLnN0X21vZGUpOgogICAgICAgICAgICByYWlzZSBEaXNjb3ZlcnlFcnJvcignTk9UX0RJUkVDVE9SWScsICcvJykKICAgICAgICBmZCA9IHJvb3RfZmQKICAgICAgICBwYXJlbnQgPSAnJwogICAgICAgIGZvciBuYW1lIGluICgnd3d3JywgJ3d3d3Jvb3QnLCAndGVtdXByb2R1Y3RhbmxheScpOgogICAgICAgICAgICBwYXRoID0gcGFyZW50ICsgJy8nICsgbmFtZQogICAgICAgICAgICBmZCwgcyA9IG9wZW5fZGlyKGZkLCBuYW1lLCBwYXRoLCBwYXJlbnQgb3IgJy8nKQogICAgICAgICAgICBvcGVuZWQuYXBwZW5kKGZkKQogICAgICAgICAgICBwYXJlbnQgPSBwYXRoCiAgICAgICAgcmVjb3Jkcy5hcHBlbmQobWV0YWRhdGEoUFJPSkVDVCwgcykpCiAgICAgICAgZm9yIHJlbGF0aXZlIGluIENBTkRJREFURVM6CiAgICAgICAgICAgIHRyeToKICAgICAgICAgICAgICAgIHJlY29yZHMuYXBwZW5kKGluc3BlY3RfY2FuZGlkYXRlKGZkLCByZWxhdGl2ZSkpCiAgICAgICAgICAgIGV4Y2VwdCBEaXNjb3ZlcnlFcnJvciBhcyBleGM6CiAgICAgICAgICAgICAgICByZWNvcmRzLmFwcGVuZChlcnJvcl9yZWNvcmQoZXhjKSkKICAgICAgICByZXR1cm4geydwcm90b2NvbCc6IDEsICdvcGVyYXRpb24nOiAnaW52ZW50b3J5LWRpc2NvdmVyeScsICdwcm9qZWN0JzogUFJPSkVDVCwKICAgICAgICAgICAgICAgICdydW50aW1lRGF0YURpcic6ICdVTlJFU09MVkVEX05PX0VOVl9PUl9DT05URU5UX1JFQUQnLAogICAgICAgICAgICAgICAgJ2NhbmRpZGF0ZUJhc2lzJzogJ0JfU09VUkNFX0xPQ0FMX0RFRkFVTFRfTk9UX0NfUlVOVElNRScsICdyZWNvcmRzJzogcmVjb3Jkc30KICAgIGZpbmFsbHk6CiAgICAgICAgZm9yIGl0ZW0gaW4gcmV2ZXJzZWQob3BlbmVkKTogb3MuY2xvc2UoaXRlbSkKICAgICAgICBpZiByb290X2ZkIGlzIG5vdCBOb25lOiBvcy5jbG9zZShyb290X2ZkKQoKZGVmIGVycm9yX3JlY29yZChleGMpOgogICAgcm93ID0geydwYXRoJzogZXhjLnBhdGgsICdzdGF0dXMnOiBleGMuY29kZX0KICAgIGlmIGV4Yy5wZXJtaXNzaW9uOiByb3dbJ3JlcXVpcmVkUGVybWlzc2lvbiddID0gZXhjLnBlcm1pc3Npb24KICAgIHJldHVybiByb3cKCmRlZiBlbmNvZGUocmVzdWx0KToKICAgIGVuY29kZWQgPSBqc29uLmR1bXBzKHJlc3VsdCwgZW5zdXJlX2FzY2lpPVRydWUsIHNlcGFyYXRvcnM9KCcsJywgJzonKSkgKyAnXG4nCiAgICBpZiBsZW4oZW5jb2RlZC5lbmNvZGUoJ3V0Zi04JykpID4gTUFYX0pTT046CiAgICAgICAgcmFpc2UgRGlzY292ZXJ5RXJyb3IoJ09VVFBVVF9MSU1JVCcsIFBST0pFQ1QpCiAgICByZXR1cm4gZW5jb2RlZAoKZGVmIGVtaXQoKToKICAgIGRlZiBleHBpcmVkKHNpZ251bSwgZnJhbWUpOiByYWlzZSBEZWFkbGluZSgpCiAgICBwcmV2aW91cyA9IHNpZ25hbC5zaWduYWwoc2lnbmFsLlNJR0FMUk0sIGV4cGlyZWQpCiAgICBzaWduYWwuYWxhcm0oVElNRU9VVF9TRUNPTkRTKQogICAgY29kZSA9IDAKICAgIHRyeToKICAgICAgICB0cnk6CiAgICAgICAgICAgIHJlc3VsdCA9IGRpc2NvdmVyKCkKICAgICAgICAgICAgaWYgYW55KHJbJ3N0YXR1cyddIG5vdCBpbiAoJ01FVEFEQVRBJywgJ0FCU0VOVCcpIGZvciByIGluIHJlc3VsdFsncmVjb3JkcyddKTogY29kZSA9IDIKICAgICAgICBleGNlcHQgRGlzY292ZXJ5RXJyb3IgYXMgZXhjOgogICAgICAgICAgICByZXN1bHQgPSB7J3Byb3RvY29sJzogMSwgJ29wZXJhdGlvbic6ICdpbnZlbnRvcnktZGlzY292ZXJ5JywgJ2Vycm9yJzogZXJyb3JfcmVjb3JkKGV4Yyl9CiAgICAgICAgICAgIGNvZGUgPSAyCiAgICAgICAgZXhjZXB0IERlYWRsaW5lOgogICAgICAgICAgICByZXN1bHQgPSB7J3Byb3RvY29sJzogMSwgJ29wZXJhdGlvbic6ICdpbnZlbnRvcnktZGlzY292ZXJ5JywgJ2Vycm9yJzogeydzdGF0dXMnOiAnVElNRU9VVCd9fQogICAgICAgICAgICBjb2RlID0gMTI0CiAgICAgICAgZXhjZXB0IChPU0Vycm9yLCBBdHRyaWJ1dGVFcnJvcik6CiAgICAgICAgICAgIHJlc3VsdCA9IHsncHJvdG9jb2wnOiAxLCAnb3BlcmF0aW9uJzogJ2ludmVudG9yeS1kaXNjb3ZlcnknLCAnZXJyb3InOiB7J3N0YXR1cyc6ICdQTEFURk9STV9PUl9NRVRBREFUQV9FUlJPUid9fQogICAgICAgICAgICBjb2RlID0gMgogICAgICAgIHRyeToKICAgICAgICAgICAgb3V0cHV0ID0gZW5jb2RlKHJlc3VsdCkKICAgICAgICBleGNlcHQgRGlzY292ZXJ5RXJyb3I6CiAgICAgICAgICAgIG91dHB1dCA9ICd7InByb3RvY29sIjoxLCJvcGVyYXRpb24iOiJpbnZlbnRvcnktZGlzY292ZXJ5IiwiZXJyb3IiOnsic3RhdHVzIjoiT1VUUFVUX0xJTUlUIn19XG4nCiAgICAgICAgICAgIGNvZGUgPSAyCiAgICBleGNlcHQgRGVhZGxpbmU6CiAgICAgICAgb3V0cHV0ID0gJ3sicHJvdG9jb2wiOjEsIm9wZXJhdGlvbiI6ImludmVudG9yeS1kaXNjb3ZlcnkiLCJlcnJvciI6eyJzdGF0dXMiOiJUSU1FT1VUIn19XG4nCiAgICAgICAgY29kZSA9IDEyNAogICAgZmluYWxseToKICAgICAgICBzaWduYWwuYWxhcm0oMCkKICAgICAgICBzaWduYWwuc2lnbmFsKHNpZ25hbC5TSUdBTFJNLCBwcmV2aW91cykKICAgIHByaW50KG91dHB1dCwgZW5kPScnKQogICAgcmV0dXJuIGNvZGUKCiIiIlJlc3RyaWN0ZWQgc2hlbGw6IGlkZW50aXR5L3Byb2JlIHBsdXMgZml4ZWQgbWV0YWRhdGEtb25seSBkaXNjb3Zlcnk7IG5vIGZpbGUgY29udGVudHMuIiIiCmltcG9ydCBvcwppbXBvcnQgc3lzCgpTRUxGID0gJy92YXIvbGliL3BnLWNoYW5uZWwtYTE1LTVhNmZhNzc2L3Jlc3RyaWN0ZWQtd3JhcHBlcicKIyBzc2hkIGludm9rZXMgdGhlIGNvbmZpZ3VyZWQgbG9naW4gc2hlbGwgd2l0aCAtYyA8Zm9yY2VkLWNvbW1hbmQ+LgppZiBzeXMuYXJndiAhPSBbU0VMRiwgJy1jJywgU0VMRl06CiAgICBzeXMuZXhpdCgxMjYpCmlmIG9zLmdldHVpZCgpICE9IDQ5MzcxIG9yIG9zLmdldGdpZCgpICE9IDQ5MzcxIG9yIG9zLmdldGdyb3VwcygpIG5vdCBpbiAoW10sIFs0OTM3MV0pOgogICAgc3lzLmV4aXQoMTI2KQpjb21tYW5kID0gb3MuZW52aXJvbi5nZXQoJ1NTSF9PUklHSU5BTF9DT01NQU5EJywgJycpCm9zLmVudmlyb24uY2xlYXIoKQppZiBjb21tYW5kID09ICdpZGVudGl0eSc6CiAgICBwcmludCgnY2hhbm5lbD1wZy1jaGFubmVsLTIwMjYxMTE2LWF0dGVtcHQxNScpCiAgICBwcmludCgndWlkPTQ5MzcxIGdpZD00OTM3MScpCiAgICBwcmludCgnaG9zdG5hbWU9JyArIG9zLnVuYW1lKCkubm9kZW5hbWUpCmVsaWYgY29tbWFuZCA9PSAncHJvYmUnOgogICAgcHJpbnQoJ2NoYW5uZWw9cGctY2hhbm5lbC0yMDI2MTExNi1hdHRlbXB0MTUgcHJvdG9jb2w9MSBpZGVudGl0eSxwcm9iZSBvbmx5JykKZWxpZiBjb21tYW5kID09ICdpbnZlbnRvcnktZGlzY292ZXJ5JzoKICAgIHN5cy5leGl0KGVtaXQoKSkKZWxzZToKICAgICMgRG8gbm90IGVjaG8gYXR0YWNrZXItY29udHJvbGxlZCBhcmd1bWVudHMgb3IgZW52aXJvbm1lbnQuCiAgICBzeXMuZXhpdCgxMjYpCg==', 'old-receipt.json': 'eyJkaXJlY3RvcmllcyI6IHsiLiI6IHsiZ2lkIjogMCwgIm1vZGUiOiAiMDc1NSIsICJ1aWQiOiAwfSwgIi5zc2giOiB7ImdpZCI6IDAsICJtb2RlIjogIjA3NTUiLCAidWlkIjogMH19LCAiZmlsZXMiOiB7Ii5zc2gvYXV0aG9yaXplZF9rZXlzIjogeyJieXRlcyI6IDI2NiwgImdpZCI6IDAsICJtb2RlIjogIjA2NDQiLCAic2hhMjU2IjogIjcxNGIxZjE4NjYwMTI1MGVhNDZlMzJiMzYyMzM0NzMyMGJmMjRjY2IzNDEyMDgxZGUzZTdkMzFjNDg4ZTQ3MzAiLCAidWlkIjogMH0sICJyZXN0cmljdGVkLXdyYXBwZXIiOiB7ImJ5dGVzIjogODMxLCAiZ2lkIjogMCwgIm1vZGUiOiAiMDc1NSIsICJzaGEyNTYiOiAiNGQ1NGQwMjY0OThkYTYzZDY0Nzk2ODc0YWQzMTY1YjY5NmZkOWQ5MjhlZTkwZmJjMGU1ZmZkZDA5ZmZlMWE1YiIsICJ1aWQiOiAwfX0sICJnaWQiOiA0OTM3MSwgInJlY2VpcHRNb2RlIjogIjA2MDAiLCAicmV2aXNpb24iOiAzLCAidGFnIjogInBnLWNoYW5uZWwtMjAyNjExMTYtYXR0ZW1wdDE1LTVhNmZhNzc2IiwgInVpZCI6IDQ5MzcxLCAidXNlciI6ICJwZ2JfYTE1XzVhNmZhNzc2In0K', 'new-receipt.json': 'eyJkaXJlY3RvcmllcyI6IHsiLiI6IHsiZ2lkIjogMCwgIm1vZGUiOiAiMDc1NSIsICJ1aWQiOiAwfSwgIi5zc2giOiB7ImdpZCI6IDAsICJtb2RlIjogIjA3NTUiLCAidWlkIjogMH19LCAiZmlsZXMiOiB7Ii5zc2gvYXV0aG9yaXplZF9rZXlzIjogeyJieXRlcyI6IDI2NiwgImdpZCI6IDAsICJtb2RlIjogIjA2NDQiLCAic2hhMjU2IjogIjcxNGIxZjE4NjYwMTI1MGVhNDZlMzJiMzYyMzM0NzMyMGJmMjRjY2IzNDEyMDgxZGUzZTdkMzFjNDg4ZTQ3MzAiLCAidWlkIjogMH0sICJyZXN0cmljdGVkLXdyYXBwZXIiOiB7ImJ5dGVzIjogNzUyMiwgImdpZCI6IDAsICJtb2RlIjogIjA3NTUiLCAic2hhMjU2IjogIjUwYTM3OWEyOGFlODI1MDFlM2Q4ODkwYzQ0ZjU3MTMxYWIwY2U0MzFiMjFkMjhlZGJiNmViYmU2MzNkYjEyYTQiLCAidWlkIjogMH19LCAiZ2lkIjogNDkzNzEsICJyZWNlaXB0TW9kZSI6ICIwNjAwIiwgInJldmlzaW9uIjogMjMsICJ0YWciOiAicGctY2hhbm5lbC0yMDI2MTExNi1hdHRlbXB0MTUtNWE2ZmE3NzYiLCAidWlkIjogNDkzNzEsICJ1c2VyIjogInBnYl9hMTVfNWE2ZmE3NzYifQo=', 'authorized_keys.expected': 'cmVzdHJpY3QsY29tbWFuZD0iL3Zhci9saWIvcGctY2hhbm5lbC1hMTUtNWE2ZmE3NzYvcmVzdHJpY3RlZC13cmFwcGVyIixuby1hZ2VudC1mb3J3YXJkaW5nLG5vLXBvcnQtZm9yd2FyZGluZyxuby1YMTEtZm9yd2FyZGluZyxuby1wdHksbm8tdXNlci1yYyBzc2gtZWQyNTUxOSBBQUFBQzNOemFDMWxaREkxTlRFNUFBQUFJT1IwSjd2THZJcWlRM1FhR2tkc1AxdDBrUXcrQVN6eGNQenN2Y3NEdGZRNSBwZy1jaGFubmVsLTIwMjYxMTE2LWF0dGVtcHQxNS01YTZmYTc3Ngo='}

JOURNALS = {s: (s + '\n').encode() for s in ('PREPARED', 'COMMITTED', 'ROLLBACK', 'ROLLED_BACK')}

def fail(code): raise RuntimeError(code)

def absent(path):
    try: path.lstat()
    except FileNotFoundError: return True
    return False

def directory(path, mode=None):
    s = path.lstat()
    if not stat.S_ISDIR(s.st_mode) or s.st_uid != 0 or s.st_gid != 0:
        fail('DIRECTORY_OWNER_TYPE_MISMATCH')
    if mode is not None and stat.S_IMODE(s.st_mode) != mode: fail('DIRECTORY_MODE_MISMATCH')
    if mode is None and (s.st_mode & 0o022 or s.st_mode & stat.S_ISGID): fail('UNTRUSTED_ANCESTOR')

def read_file(path, mode, expected=None):
    # Bounded infrastructure-only read after nofollow, regular/single-link checks.
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or before.st_uid != 0 or before.st_gid != 0 or stat.S_IMODE(before.st_mode) != mode:
        fail('FILE_OWNER_TYPE_MODE_LINK_MISMATCH')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    with os.fdopen(fd, 'rb') as stream:
        s = os.fstat(stream.fileno())
        if (s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid, s.st_nlink) != (before.st_dev, before.st_ino, before.st_mode, before.st_uid, before.st_gid, before.st_nlink): fail('FILE_RACE')
        data = stream.read(16385)
    if len(data) > 16384: fail('FILE_LIMIT')
    if expected is not None and data != expected: fail('FILE_BYTES_MISMATCH')
    return data

def sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try: os.fsync(fd)
    finally: os.close(fd)

def create_file(path, mode, data):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    with os.fdopen(fd, 'wb') as stream:
        s = os.fstat(stream.fileno())
        if s.st_uid != 0 or s.st_gid != 0 or s.st_nlink != 1 or not stat.S_ISREG(s.st_mode): fail('NEW_INODE_MISMATCH')
        os.fchmod(stream.fileno(), mode)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    sync_dir(path.parent)
    read_file(path, mode, data)

def inputs():
    # Embedded PUBLIC payload bytes, no caller path and no package file reads.
    import base64
    out = {}
    for name, (digest, size) in PIN.items():
        data = base64.b64decode(PAYLOADS[name], validate=True)
        if len(data) != size or hashlib.sha256(data).hexdigest() != digest: fail('PACKAGE_PIN_MISMATCH')
        out[name] = data
    return out

def account_check():
    import pwd
    import grp
    import spwd  # Fail closed if unavailable, no fallback dump or install.
    p = pwd.getpwnam(USER)
    g = grp.getgrnam(USER)
    if (p.pw_uid, p.pw_gid, p.pw_dir, p.pw_shell, p.pw_gecos) != (ID, ID, str(TREE), str(TREE / 'restricted-wrapper'), TAG): fail('ACCOUNT_MISMATCH')
    if pwd.getpwuid(ID) != p or grp.getgrgid(ID) != g or g.gr_gid != ID or g.gr_mem: fail('GROUP_MISMATCH')
    if any(USER in item.gr_mem for item in grp.getgrall()): fail('SUPPLEMENTARY_GROUP_DRIFT')
    if not spwd.getspnam(USER).sp_pwdp.startswith('!'): fail('PASSWORD_LOCK_DRIFT')

def stage_state(data):
    if absent(STAGE): return 'ABSENT'
    directory(STAGE, 0o700)
    names = {p.name for p in STAGE.iterdir()}
    required = {'old-wrapper.backup', 'old-receipt.backup', 'journal'}
    if names not in (required, required | {'journal.next'}): fail('PARTIAL_OR_FOREIGN_STAGE_PRESERVE_MANUAL_REVIEW')
    read_file(STAGE / 'old-wrapper.backup', 0o600, data['old-wrapper.py'])
    read_file(STAGE / 'old-receipt.backup', 0o600, data['old-receipt.json'])
    raw = read_file(STAGE / 'journal', 0o600)
    states = [k for k, v in JOURNALS.items() if raw == v]
    if len(states) != 1: fail('UNKNOWN_JOURNAL')
    if 'journal.next' in names:
        nxt = read_file(STAGE / 'journal.next', 0o600)
        if nxt not in JOURNALS.values(): fail('UNKNOWN_JOURNAL_TEMP')
        # R23-1: validated pending intent is NEVER a complete/admissible state.
        # Check, upgrade, rollback and recover all stop before mutation.
        print('PENDING_JOURNAL_NEXT_MANUAL_REVIEW_REQUIRED_PRESERVED', file=sys.stderr)
        fail('PENDING_JOURNAL_NEXT_MANUAL_REVIEW_REQUIRED')
    return states[0]

def tree_state(data, allow_temp=False):
    directory(TREE, 0o755)
    directory(TREE / '.ssh', 0o755)
    required = {'restricted-wrapper', 'receipt.json', '.ssh'}
    names = {p.name for p in TREE.iterdir()}
    extras = names - required
    allowed = {'.a23-wrapper.next', '.a23-receipt.next'} if allow_temp else set()
    if not required <= names or not extras <= allowed: fail('TREE_COLLISION')
    if {p.name for p in (TREE / '.ssh').iterdir()} != {'authorized_keys'}: fail('SSH_TREE_COLLISION')
    read_file(TREE / '.ssh/authorized_keys', 0o644, data['authorized_keys.expected'])
    w = read_file(TREE / 'restricted-wrapper', 0o755)
    r = read_file(TREE / 'receipt.json', 0o600)
    if w not in (data['old-wrapper.py'], data['restricted-wrapper.py']) or r not in (data['old-receipt.json'], data['new-receipt.json']): fail('FOREIGN_TREE_BYTES')
    for name in extras:
        values = (data['old-wrapper.py'], data['restricted-wrapper.py']) if name == '.a23-wrapper.next' else (data['old-receipt.json'], data['new-receipt.json'])
        if read_file(TREE / name, 0o755 if name == '.a23-wrapper.next' else 0o600) not in values: fail('FOREIGN_TEMP_BYTES')
    return ('OLD' if w == data['old-wrapper.py'] else 'NEW', 'OLD' if r == data['old-receipt.json'] else 'NEW', bool(extras))

def journal(state):
    temp = STAGE / 'journal.next'
    if not absent(temp):
        if read_file(temp, 0o600) not in JOURNALS.values(): fail('FOREIGN_JOURNAL_TEMP')
        print('PENDING_JOURNAL_NEXT_MANUAL_REVIEW_REQUIRED_PRESERVED', file=sys.stderr)
        fail('PENDING_JOURNAL_NEXT_MANUAL_REVIEW_REQUIRED')
    create_file(temp, 0o600, JOURNALS[state])
    os.replace(temp, STAGE / 'journal')
    sync_dir(STAGE)

def replace_pair(data, old):
    # Validate all existing canonical/temp bytes BEFORE replacing anything.
    tree_state(data, allow_temp=True)
    for target, tempname, mode, key in (
        ('restricted-wrapper', '.a23-wrapper.next', 0o755, 'old-wrapper.py' if old else 'restricted-wrapper.py'),
        ('receipt.json', '.a23-receipt.next', 0o600, 'old-receipt.json' if old else 'new-receipt.json')):
        temp = TREE / tempname
        if not absent(temp):
            # Already fully validated above. Never remove a partial/foreign temp.
            temp.unlink()
        create_file(temp, mode, data[key])
        os.replace(temp, TREE / target)
        sync_dir(TREE)
    expected = ('OLD', 'OLD', False) if old else ('NEW', 'NEW', False)
    if tree_state(data) != expected: fail('PAIR_POSTCONDITION')

def prepare(data):
    if not absent(STAGE): fail('STAGE_COLLISION')
    STAGE.mkdir(mode=0o700)
    directory(STAGE, 0o700)
    sync_dir(STAGE.parent)
    create_file(STAGE / 'old-wrapper.backup', 0o600, data['old-wrapper.py'])
    create_file(STAGE / 'old-receipt.backup', 0o600, data['old-receipt.json'])
    create_file(STAGE / 'journal', 0o600, JOURNALS['PREPARED'])

def restore(data):
    if stage_state(data) not in JOURNALS: fail('BACKUP_REQUIRED')
    tree_state(data, allow_temp=True)
    journal('ROLLBACK')
    replace_pair(data, old=True)
    journal('ROLLED_BACK')

def operate(mode, data, recover=False):
    state = stage_state(data)
    tree = tree_state(data, allow_temp=state != 'ABSENT')
    if mode == 'check':
        print(json.dumps({'journal': state, 'wrapper': tree[0], 'receipt': tree[1], 'temporaryFiles': tree[2],
                          'complete': (state in ('ABSENT', 'ROLLED_BACK') and tree == ('OLD','OLD',False)) or (state == 'COMMITTED' and tree == ('NEW','NEW',False))}))
        if state in ('PREPARED', 'ROLLBACK') or tree[0] != tree[1] or tree[2]: fail('PARTIAL_STATE_REQUIRES_APPROVED_ROLLBACK_RECOVERY')
        if state == 'ABSENT' and tree != ('OLD','OLD',False): fail('MISSING_BACKUP_JOURNAL')
        if state == 'COMMITTED' and tree != ('NEW','NEW',False): fail('JOURNAL_STATE_MISMATCH')
        if state == 'ROLLED_BACK' and tree != ('OLD','OLD',False): fail('JOURNAL_STATE_MISMATCH')
        return
    if mode == 'rollback':
        if state == 'ROLLED_BACK' and tree == ('OLD','OLD',False): return
        if state == 'ABSENT' and tree == ('OLD','OLD',False): return
        if recover:
            if state not in ('PREPARED', 'ROLLBACK'): fail('NOT_RECOVERABLE_JOURNAL')
        elif state != 'COMMITTED' or tree != ('NEW','NEW',False): fail('EXACT_UPGRADED_STATE_REQUIRED')
        restore(data)
        return
    if state == 'COMMITTED' and tree == ('NEW','NEW',False): return
    if state != 'ABSENT' or tree != ('OLD','OLD',False): fail('UPGRADE_REQUIRES_FRESH_OLD_STATE')
    prepare(data)  # Crash during preparation leaves stage preserved for manual review.
    try:
        replace_pair(data, old=False)
        journal('COMMITTED')
    except BaseException:
        try: restore(data)
        except BaseException:
            try: print('SECONDARY: RECOVERY_REFUSED_PRESERVE_FOR_ROOT', file=sys.stderr)
            except BaseException: pass
        raise

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('check', 'upgrade', 'rollback'))
    parser.add_argument('--required-old-receipt-sha256', required=True)
    parser.add_argument('--approved')
    parser.add_argument('--recover-partial', action='store_true')
    args = parser.parse_args()
    digest = args.required_old_receipt_sha256
    if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest): fail('REQUIRED_OLD_RECEIPT_SHA256_INVALID')
    if digest != PIN['old-receipt.json'][0]: fail('RECEIPT_CONFIRMATION_MISMATCH')
    tokens = {'upgrade':'ROOT_APPROVED_A24_UPGRADE', 'rollback':'ROOT_APPROVED_A24_ROLLBACK'}
    if args.mode != 'check' and args.approved != tokens[args.mode]: fail('APPROVAL_REQUIRED')
    if args.recover_partial and args.mode != 'rollback': fail('RECOVERY_ONLY_VIA_APPROVED_ROLLBACK')
    if os.geteuid() != 0 or os.getegid() != 0: fail('ROOT_UID_GID_REQUIRED')
    for p in (Path('/'), Path('/var'), Path('/var/lib')): directory(p)
    import fcntl
    # Stable existing parent inode, shared across calls/stage creation and never unlinked.
    lock = os.open('/var/lib', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        os.umask(0o077)
        data = inputs()
        account_check()
        operate(args.mode, data, args.recover_partial)
        print('CHECKED_' + args.mode.upper())
    finally: os.close(lock)

if __name__ == '__main__':
    try: main()
    except Exception:
        print('REFUSED: infrastructure validation/operation failed; preserve state for exact root review', file=sys.stderr)
        sys.exit(1)
