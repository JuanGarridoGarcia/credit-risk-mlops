"""Where the files of the system live: a local folder or a prefix in S3 (D-194).

The code reads and writes local files, as it always has. A location in S3 gets a local
mirror: ``pull`` brings files down before they are read, ``push`` sends them up after they
are written. With a local folder both do nothing, so nothing changes outside AWS.

Every file the system keeps is written once and never changed in place (deliveries are
rewritten with the same bytes, training sets are named by their hash, the cache of the
simulator by the hash of its source), so a file already in the mirror is never fetched
again.

``DATA_LOCATION`` (``data`` by default) is the root of every location; ``MIRROR_DIR``
(``data/mirror`` by default) is where the mirrors of S3 live. In S3 the credentials come
from the role of the task, never from the code.
"""

import os
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

#: The scheme of the remote locations the system knows.
S3: Final = "s3://"


def data_root() -> str:
    """The root of every location of the system (``DATA_LOCATION``, ``data`` if unset)."""
    return (os.environ.get("DATA_LOCATION") or "data").rstrip("/")


def location(name: str) -> str:
    """The location ``name`` under the root: ``data/landing`` or ``s3://bucket/x/landing``."""
    return f"{data_root()}/{name}"


def is_remote(where: str | os.PathLike[str]) -> bool:
    """Whether ``where`` is in S3 rather than on the local disk."""
    return str(where).startswith(S3)


def _filesystem() -> Any:  # pragma: no cover - exercised against S3 (T40)
    import s3fs

    # The endpoint comes from AWS_ENDPOINT_URL_S3 when set (the tests' local S3).
    return s3fs.S3FileSystem(
        endpoint_url=os.environ.get("AWS_ENDPOINT_URL_S3") or None,
        use_listings_cache=False,
    )


@dataclass(frozen=True)
class Mirror:
    """A location, and the local folder where the code reads and writes its files."""

    where: str

    @property
    def remote(self) -> bool:
        return is_remote(self.where)

    @property
    def local(self) -> Path:
        """The folder itself, or for S3 its mirror under ``MIRROR_DIR``."""
        if not self.remote:
            return Path(self.where)
        mirrors = Path(os.environ.get("MIRROR_DIR") or "data/mirror")
        return mirrors / self.where.removeprefix(S3).strip("/")

    def uri(self, relative: str) -> str:
        """Where file ``relative`` lives: a local path or an ``s3://`` address."""
        return str(self.local / relative) if not self.remote else f"{self._key(relative)}"

    def _key(self, relative: str) -> str:
        return f"{self.where.rstrip('/')}/{relative.lstrip('/')}"

    def _relative(self, path: Path) -> str:
        try:
            return path.resolve().relative_to(self.local.resolve()).as_posix()
        except ValueError as error:
            raise ValueError(f"{path} is not in the mirror {self.local}") from error

    def push(self, paths: Iterable[Path]) -> int:
        """Send local files of the mirror up to S3; return how many. Locally, nothing."""
        if not self.remote:
            return 0
        fs, sent = _filesystem(), 0
        for path in paths:
            fs.put_file(str(path), self._key(self._relative(path)))
            sent += 1
        return sent

    def exists(self, relative: str) -> bool:
        """Whether file ``relative`` exists, in the mirror or in S3."""
        if (self.local / relative).is_file():
            return True
        return self.remote and bool(_filesystem().exists(self._key(relative)))

    def pull(self, relative: str) -> bool:
        """Bring file ``relative`` into the mirror if it is not there; return whether it
        exists. Locally, whether the file exists."""
        target = self.local / relative
        if target.is_file() or not self.remote:
            return target.is_file()
        fs = _filesystem()
        key = self._key(relative)
        if not fs.exists(key):
            return False
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(f".{target.name}.part")
        fs.get_file(key, str(partial))
        partial.replace(target)  # atomic: a reader never sees half a file
        return True

    def pull_all(self, prefix: str = "") -> int:
        """Bring every file under ``prefix`` that is not in the mirror; return how many."""
        if not self.remote:
            return 0
        fs = _filesystem()
        root = self._key(prefix).rstrip("/")
        if not fs.exists(root):
            return 0
        bare = self.where.removeprefix(S3).rstrip("/")
        fetched = 0
        for key in sorted(fs.find(root)):
            relative = key.removeprefix(bare).lstrip("/")
            if not (self.local / relative).is_file():
                self.pull(relative)
                fetched += 1
        return fetched
