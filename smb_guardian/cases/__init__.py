from smb_guardian.cases.acl import ACL_CASES
from smb_guardian.cases.core import CORE_CASES
from smb_guardian.cases.lock import LOCK_CASES
from smb_guardian.cases.streams import STREAM_CASES

ALL_CASES = [
    *CORE_CASES,
    *ACL_CASES,
    *LOCK_CASES,
    *STREAM_CASES,
]

