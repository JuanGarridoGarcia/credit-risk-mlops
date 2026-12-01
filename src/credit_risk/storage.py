"""Where training set versions are stored (D-059).

A version is a folder named by its content hash, holding its files. Folders are written
once and never overwritten: a new folder is filled under a temporary name and renamed in
one step, so a reader never sees half a version. The local store is a folder; in AWS the
versions live in S3 behind the same interface (D-194), each with a mark written last, so a
reader never sees half a version there either.
"""

import shutil
import uuid
from collections.abc import Mapping
from pathlib import Path
from typing import Final, Protocol

from credit_risk.files import Mirror

#: Written in S3 after every file of a version: without it, the version does not exist.
COMPLETE: Final = "_complete"


class StoreError(RuntimeError):
    """A version cannot be saved or read as asked."""


class Store(Protocol):
    """What the snapshot code needs from a store."""

    def has(self, version: str) -> bool:
        """Whether the folder of ``version`` exists."""
        ...

    def save(self, version: str, files: Mapping[str, Path]) -> None:
        """Move ``files`` (name -> local file) into a new version."""
        ...

    def location(self, version: str) -> str:
        """Where the version lives, as recorded in its manifest."""
        ...

    def local(self, version: str, name: str) -> Path:
        """A local path to read file ``name`` of ``version``."""
        ...


class LocalStore:
    """Versions as folders under ``root`` (``data/training_sets`` by default)."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def _folder(self, version: str) -> Path:
        if not version.isalnum():
            raise StoreError(f"invalid version {version!r}")
        return self.root / version

    def has(self, version: str) -> bool:
        return self._folder(version).is_dir()

    def save(self, version: str, files: Mapping[str, Path]) -> None:
        target = self._folder(version)
        if target.exists():
            raise StoreError(f"{target} already exists; a version is never overwritten")
        self.root.mkdir(parents=True, exist_ok=True)
        staging = self.root / f".tmp-{uuid.uuid4().hex}"
        staging.mkdir()
        try:
            for name, source in files.items():
                shutil.move(source, staging / name)
            staging.rename(target)
        except BaseException:
            shutil.rmtree(staging, ignore_errors=True)
            raise

    def location(self, version: str) -> str:
        return str(self._folder(version))

    def local(self, version: str, name: str) -> Path:
        path = self._folder(version) / name
        if not path.is_file():
            raise StoreError(f"{path} is missing")
        return path


class MirroredStore:
    """Versions kept in S3, read and written through a local mirror (D-194)."""

    def __init__(self, mirror: Mirror) -> None:
        self.mirror = mirror
        self.inner = LocalStore(mirror.local)

    def has(self, version: str) -> bool:
        return self.mirror.exists(f"{self.inner._folder(version).name}/{COMPLETE}")

    def save(self, version: str, files: Mapping[str, Path]) -> None:
        if self.has(version):
            raise StoreError(
                f"{self.location(version)} already exists; a version is never overwritten"
            )
        names = sorted(files)
        if not self.inner.has(version):  # a mirror left by a save that did not finish
            self.inner.save(version, files)
        folder = self.inner._folder(version)
        self.mirror.push(folder / name for name in names)
        mark = folder / COMPLETE
        mark.write_text("\n".join(names) + "\n")
        self.mirror.push([mark])

    def location(self, version: str) -> str:
        return self.mirror.uri(self.inner._folder(version).name)

    def local(self, version: str, name: str) -> Path:
        self.mirror.pull(f"{self.inner._folder(version).name}/{name}")
        return self.inner.local(version, name)


def store_for(where: str) -> Store:
    """The store of a location: a folder, or a prefix in S3 (D-194)."""
    mirror = Mirror(where)
    return MirroredStore(mirror) if mirror.remote else LocalStore(mirror.local)
