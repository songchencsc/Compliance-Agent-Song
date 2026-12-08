"""Process-local immutable routing releases; synthetic prototype only."""
from threading import RLock

from src.config import Release


class ReleaseStore:
    def __init__(self, initial: Release):
        self._lock = RLock()
        self._releases = {initial.version: initial}
        self._active = initial.version

    def current(self) -> Release:
        with self._lock:
            return self._releases[self._active]

    def resolve(self, version: str | None = None) -> Release:
        with self._lock:
            key = self._active if version is None else version
            if key not in self._releases:
                raise ValueError("Unknown release")
            return self._releases[key]

    def publish(self, release: Release, approved: bool) -> Release:
        if not approved:
            raise ValueError("Explicit demo approval required")
        with self._lock:
            if release.version in self._releases:
                raise ValueError("Release version already exists")
            self._releases[release.version] = release
            self._active = release.version
            return release

    def rollback(self, version: str, approved: bool) -> Release:
        if not approved:
            raise ValueError("Explicit demo approval required")
        with self._lock:
            if version not in self._releases:
                raise ValueError("Unknown release")
            self._active = version
            return self._releases[version]
