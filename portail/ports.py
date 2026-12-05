from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from portail.domain import Actor, Request


@dataclass(frozen=True)
class Command:
    actor_id: str
    key: str
    operation: str
    request_id: str | None
    arguments: tuple[str, ...]


class RequestStore(Protocol):
    def get(self, request_id: str) -> Request | None: ...

    def list(self) -> tuple[Request, ...]: ...

    def execute(
        self,
        command: Command,
        prepare: Callable[[Request | None], Callable[[], Request]],
    ) -> Request:
        """Authorize, replay or atomically commit a request and its command receipt."""
        ...


class ActorDirectory(Protocol):
    def get(self, actor_id: str) -> Actor | None: ...
