from hmac import compare_digest
from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, StrictStr
from starlette.exceptions import HTTPException as StarletteHTTPException

from portail.application import Portal
from portail.domain import Actor, ErrorCode, PortalError, Role
from portail.memory import MemoryStore

HTTP_STATUS = {
    ErrorCode.INVALID: 422,
    ErrorCode.FORBIDDEN: 403,
    ErrorCode.MISSING: 404,
    ErrorCode.TRANSITION: 409,
    ErrorCode.DUPLICATE: 409,
    ErrorCode.UNAVAILABLE: 503,
}


class DemoDirectory:
    def __init__(self):
        self.actors = {
            actor.id: actor
            for actor in (
                Actor("laura", Role.EMPLOYEE, "boreale"),
                Actor("hugo", Role.EMPLOYEE, "boreale"),
                Actor("marc", Role.AGENT, "boreale", internal_notes=True),
                Actor("claudia", Role.SUPERVISOR, "boreale", internal_notes=True),
            )
        }

    def get(self, actor_id: str) -> Actor | None:
        return self.actors.get(actor_id)


class StrictBody(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Creation(StrictBody):
    title: StrictStr
    description: StrictStr


class Assignment(StrictBody):
    assignee_id: StrictStr


class StatusChange(StrictBody):
    new_status: StrictStr


class InternalNote(StrictBody):
    text: StrictStr


CommandKey = Annotated[str, Header(alias="Idempotency-Key")]
Dist = Path(__file__).resolve().parents[1] / "frontend" / "dist"


def error_response(status: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"code": code, "message": message})


def create_app(*, fail_once=False, static_dir: Path | None = Dist) -> FastAPI:
    directory = DemoDirectory()
    portal = Portal(MemoryStore(fail_once=fail_once), directory, lambda: f"REQ-{uuid4().hex}")
    basic = HTTPBasic(auto_error=False)
    app = FastAPI(
        title="Portail de demandes · Boréale",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    def authenticate(credentials: Annotated[HTTPBasicCredentials | None, Depends(basic)]) -> Actor:
        if credentials is not None:
            actor = directory.get(credentials.username)
            valid = compare_digest(credentials.password.encode("utf-8"), b"demo-tp2")
            if actor is not None and valid:
                return actor
        raise HTTPException(401)

    CurrentActor = Annotated[Actor, Depends(authenticate)]

    @app.middleware("http")
    async def response_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
        )
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(PortalError)
    async def portal_error(_request, error):
        return error_response(HTTP_STATUS[error.code], error.code, str(error))

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request, _error):
        return error_response(422, "INVALID_INPUT", "Vérifiez les champs requis et leurs types.")

    @app.exception_handler(StarletteHTTPException)
    async def http_error(_request, error):
        if error.status_code == 401:
            return error_response(
                401, "UNAUTHENTICATED", "Identifiants de démonstration invalides."
            )
        return error_response(error.status_code, "HTTP_ERROR", "Cette adresse est indisponible.")

    @app.get("/api/me")
    def me(actor: CurrentActor):
        return {"id": actor.id, "role": actor.role, "internal_notes": actor.internal_notes}

    @app.get("/api/requests")
    def list_requests(actor: CurrentActor, status: str | None = None):
        return portal.list(actor, status)

    @app.get("/api/requests/{request_id}")
    def get_request(request_id: str, actor: CurrentActor):
        return portal.get(actor, request_id)

    @app.post("/api/requests", status_code=201)
    def create_request(body: Creation, actor: CurrentActor, key: CommandKey):
        return portal.create(actor, key, body.title, body.description)

    @app.post("/api/requests/{request_id}/assign")
    def assign(request_id: str, body: Assignment, actor: CurrentActor, key: CommandKey):
        return portal.assign(actor, key, request_id, body.assignee_id)

    @app.post("/api/requests/{request_id}/status")
    def status_change(request_id: str, body: StatusChange, actor: CurrentActor, key: CommandKey):
        return portal.change_status(actor, key, request_id, body.new_status)

    @app.post("/api/requests/{request_id}/notes")
    def add_note(request_id: str, body: InternalNote, actor: CurrentActor, key: CommandKey):
        return portal.add_note(actor, key, request_id, body.text)

    if static_dir is not None and static_dir.is_dir():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="front")
    return app
