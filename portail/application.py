from collections.abc import Callable
from dataclasses import asdict

from portail.domain import Actor, ErrorCode, PortalError, Request, Role, Status, required_text
from portail.ports import ActorDirectory, Command, RequestStore


def require_access(allowed: bool) -> None:
    if not allowed:
        raise PortalError(ErrorCode.FORBIDDEN, "Vous ne pouvez pas effectuer cette action.")


def require_request(request: Request | None) -> Request:
    if request is None:
        raise PortalError(ErrorCode.MISSING, "Demande introuvable.")
    return request


def read_status(value: object) -> Status:
    try:
        return Status(value)
    except (ValueError, TypeError) as error:
        raise PortalError(ErrorCode.INVALID, "État inconnu.") from error


def can_read(actor: Actor, request: Request) -> bool:
    if actor.team_id != request.team_id:
        return False
    if actor.role is Role.SUPERVISOR:
        return True
    if actor.role is Role.AGENT:
        return request.assignee_id == actor.id
    return request.requester_id == actor.id


def request_view(actor: Actor, request: Request) -> dict:
    result = asdict(request)
    if not (actor.staff and actor.internal_notes):
        del result["notes"]
    return result


class Portal:
    def __init__(self, store: RequestStore, directory: ActorDirectory, new_id: Callable[[], str]):
        self.store = store
        self.directory = directory
        self.new_id = new_id

    def create(self, actor: Actor, key: str, title: str, description: str) -> dict:
        require_access(actor.role is Role.EMPLOYEE)
        title = required_text(title, "Titre", 120)
        description = required_text(description, "Description", 2000)
        command = self._command(actor, key, "create", None, title, description)

        def prepare(_request):
            return lambda: Request.create(self.new_id(), actor, title, description)

        return request_view(actor, self.store.execute(command, prepare))

    def get(self, actor: Actor, request_id: str) -> dict:
        request = require_request(self.store.get(request_id))
        require_access(can_read(actor, request))
        return request_view(actor, request)

    def list(self, actor: Actor, status_value: str | None = None) -> list[dict]:
        status = None if status_value is None else read_status(status_value)
        return [
            request_view(actor, request)
            for request in self.store.list()
            if can_read(actor, request) and (status is None or request.status is status)
        ]

    def assign(self, actor: Actor, key: str, request_id: str, assignee_id: str) -> dict:
        require_access(actor.role is Role.SUPERVISOR)
        assignee_id = required_text(assignee_id, "Identifiant de l’agent", 100)
        agent = self.directory.get(assignee_id)
        if agent is None or agent.role is not Role.AGENT or agent.team_id != actor.team_id:
            raise PortalError(ErrorCode.INVALID, "Sélectionnez un identifiant d’agent valide.")
        return self._mutate(
            actor, key, request_id, "assign", assignee_id, lambda item: item.assign(assignee_id)
        )

    def change_status(self, actor: Actor, key: str, request_id: str, value: str) -> dict:
        require_access(actor.staff)
        target = read_status(value)
        allowed = {
            Role.AGENT: (Status.IN_PROGRESS, Status.RESOLVED),
            Role.SUPERVISOR: (Status.CLOSED,),
        }
        require_access(target in allowed[actor.role])
        return self._mutate(
            actor, key, request_id, "status", target, lambda item: item.change_status(target)
        )

    def add_note(self, actor: Actor, key: str, request_id: str, note: str) -> dict:
        require_access(actor.staff and actor.internal_notes)
        note = required_text(note, "Note", 2000)
        return self._mutate(
            actor, key, request_id, "notes", note, lambda item: item.add_note(actor.id, note)
        )

    def _mutate(self, actor, key, request_id, operation, argument, update):
        command = self._command(actor, key, operation, request_id, argument)

        def prepare(current):
            request = require_request(current)
            require_access(can_read(actor, request))
            return lambda: update(request)

        return request_view(actor, self.store.execute(command, prepare))

    @staticmethod
    def _command(actor, key, operation, request_id, *arguments):
        return Command(
            actor.id,
            required_text(key, "Clé d’idempotence", 128),
            operation,
            request_id,
            arguments,
        )
