"""In-memory Jira simulator; never sends external requests."""
from threading import RLock


class MockJira:
    def __init__(self):
        self._lock = RLock()
        self._tasks = {}

    def create(self, bulletin: str, revision: str, requirement: str, owner: str,
               task_type: str, approved: bool) -> dict:
        if not approved or task_type not in {"REVIEW", "IMPLEMENTATION"}:
            raise ValueError("Approved review or implementation required")
        if not all(v.strip() for v in (bulletin, revision, requirement, owner)):
            raise ValueError("Missing task identity")
        key = (bulletin, revision, requirement, owner, task_type)
        with self._lock:
            if key not in self._tasks:
                self._tasks[key] = {"issue_key": f"MOCK-{len(self._tasks) + 1}",
                                    "bulletin": bulletin, "revision": revision,
                                    "requirement": requirement, "owner": owner,
                                    "task_type": task_type, "status": "OPEN", "mock": True}
            return dict(self._tasks[key])

    def list_tasks(self) -> list[dict]:
        with self._lock:
            return [dict(task) for task in self._tasks.values()]
