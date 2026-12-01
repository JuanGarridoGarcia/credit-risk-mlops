"""T39.2 (its part outside Terraform): no access key exists anywhere in the infrastructure
(D-181), approved by Juan on 2026-12-01.

The rest of T39.2 is ``infra/bootstrap/tests/bootstrap.tftest.hcl``, run by ``make
infra-check`` (job ``infra``).
"""

import re
from pathlib import Path
from typing import Final

INFRA: Final = Path(__file__).parents[2] / "infra"
#: What would create or hold a long-lived credential of AWS.
KEYS: Final = re.compile(
    r'resource\s+"aws_iam_(access_key|user|user_login_profile)"|access_key\s*=|secret_key\s*='
)


# T39.2
def test_no_access_key_or_user_exists_in_the_infrastructure() -> None:
    files = sorted(INFRA.rglob("*.tf"))
    assert files, "the Terraform of infra/ is missing"
    for path in files:
        assert not KEYS.search(path.read_text()), path.relative_to(INFRA)
