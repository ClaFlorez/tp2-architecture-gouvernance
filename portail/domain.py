from dataclasses import dataclass, replace
from enum import StrEnum


class ErrorCode(StrEnum):
    INVALID = "INVALID_INPUT"
    FORBIDDEN = "FORBIDDEN"
    MISSING = "REQUEST_NOT_FOUND"
    TRANSITION = "INVALID_TRANSITION"
    DUPLICATE = "IDEMPOTENCY_CONFLICT"
    UNAVAILABLE = "DEPENDENCY_UNAVAILABLE"


class PortalError(Exception):
    def __init__(self, code: ErrorCode, message: str):
        super().__init__(message)
        self.code = code


class Status(StrEnum):
    NEW = "NEW"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class Role(StrEnum):
    EMPLOYEE = "EMPLOYEE"
    AGENT = "AGENT"
    SUPERVISOR = "SUPERVISOR"


@dataclass(frozen=True)
class Actor:
    id: str
    role: Role
    team_id: str
    internal_notes: bool = False

    @property
    def staff(self) -> bool:
        return self.role in (Role.AGENT, Role.SUPERVISOR)


@dataclass(frozen=True)
class Note:
    author_id: str
    text: str


def required_text(value: object, label: str, limit: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value.strip()) > limit:
        raise PortalError(ErrorCode.INVALID, f"{label} requis (maximum {limit} caractères).")
    return value.strip()


@dataclass(frozen=True)
class Request:
    id: str
    requester_id: str
    team_id: str
    title: str
    description: str
    status: Status = Status.NEW
    assignee_id: str | None = None
    notes: tuple[Note, ...] = ()

    @classmethod
    def create(cls, request_id: str, actor: Actor, title: str, description: str):
        return cls(
            request_id,
            actor.id,
            actor.team_id,
            required_text(title, "Titre", 120),
            required_text(description, "Description", 2000),
        )

    def assign(self, assignee_id: str):
        if self.status is not Status.NEW:
            raise PortalError(ErrorCode.TRANSITION, "Seule une demande NEW peut être affectée.")
        return replace(self, status=Status.ASSIGNED, assignee_id=assignee_id)

    def change_status(self, target: Status):
        allowed_next = {
            Status.ASSIGNED: Status.IN_PROGRESS,
            Status.IN_PROGRESS: Status.RESOLVED,
            Status.RESOLVED: Status.CLOSED,
        }
        if allowed_next.get(self.status) is not target or self.assignee_id is None:
            raise PortalError(
                ErrorCode.TRANSITION, f"Transition {self.status} vers {target} interdite."
            )
        return replace(self, status=target)

    def add_note(self, author_id: str, note: str):
        if self.status is Status.CLOSED:
            raise PortalError(ErrorCode.TRANSITION, "La demande est fermée.")
        text = required_text(note, "Note", 2000)
        return replace(self, notes=(*self.notes, Note(author_id, text)))
