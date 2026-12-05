from dataclasses import dataclass, field
from threading import Lock

from portail.domain import ErrorCode, PortalError, Request
from portail.ports import Command


@dataclass(frozen=True)
class Snapshot:
    requests: dict[str, Request] = field(default_factory=dict)
    receipts: dict[tuple[str, str], tuple[Command, Request]] = field(default_factory=dict)


class MemoryStore:
    def __init__(self, fail_once=False):
        self._lock = Lock()
        self._state = Snapshot()
        self._fail_once = fail_once

    def get(self, request_id):
        with self._lock:
            return self._state.requests.get(request_id)

    def list(self):
        with self._lock:
            return tuple(self._state.requests.values())

    def execute(self, command, prepare):
        with self._lock:
            state = self._state
            apply = prepare(state.requests.get(command.request_id))
            scope = (command.actor_id, command.key)
            previous = state.receipts.get(scope)
            if previous is not None:
                original, result = previous
                if original != command:
                    raise PortalError(
                        ErrorCode.DUPLICATE, "Cette clé identifie déjà une autre commande."
                    )
                return result

            result = apply()
            if self._fail_once:
                self._fail_once = False
                raise PortalError(
                    ErrorCode.UNAVAILABLE,
                    "Enregistrement indisponible. Réessayez la même commande.",
                )

            self._state = Snapshot(
                {**state.requests, result.id: result}, {**state.receipts, scope: (command, result)}
            )
            return result
