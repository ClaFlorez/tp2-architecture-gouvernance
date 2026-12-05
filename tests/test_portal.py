import unittest
from concurrent.futures import ThreadPoolExecutor
from itertools import count

from fastapi.testclient import TestClient

from portail.application import Portal
from portail.domain import Actor, ErrorCode, PortalError, Role
from portail.http import create_app
from portail.memory import MemoryStore


class PortalHTTPTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(create_app(static_dir=None))
        self.keys = count()

    def send(self, actor, path="/api/requests", body=None, *, key=None):
        options = {"auth": (actor, "demo-tp2")}
        if body is None:
            return self.client.get(path, **options)
        return self.client.post(
            path,
            headers={"Idempotency-Key": key or f"command-{next(self.keys)}"},
            json=body,
            **options,
        )

    def create(self, actor="laura"):
        response = self.send(actor, body={"title": "Connexion", "description": "Wi-Fi absent"})
        self.assertEqual(response.status_code, 201, response.text)
        return response.json()

    def assigned(self):
        request = self.create()
        path = f"/api/requests/{request['id']}"
        response = self.send("claudia", f"{path}/assign", {"assignee_id": "marc"})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["status"], "ASSIGNED")
        return path

    def test_creation_valid_and_invalid(self):
        item = self.create()
        self.assertEqual(item["status"], "NEW")
        self.assertEqual(item["requester_id"], "laura")
        self.assertIsNone(item["assignee_id"])
        self.assertNotIn("notes", item)
        for title, description in (
            ("   ", "Wi-Fi absent"),
            ("Connexion", ""),
            ("t" * 121, "Détail"),
        ):
            with self.subTest(title=title, description=description):
                invalid = self.send("laura", body={"title": title, "description": description})
                self.assertEqual(invalid.status_code, 422)
        self.assertEqual(self.send("laura").json(), [item])

    def test_auth_and_client_fields(self):
        self.assertEqual(self.client.get("/api/requests").status_code, 401)
        forged = {"title": "Connexion", "description": "Wi-Fi absent", "actor_id": "claudia"}
        self.assertEqual(self.send("laura", body=forged).status_code, 422)
        self.assertEqual(
            self.send(
                "marc", body={"title": "Connexion", "description": "Wi-Fi absent"}
            ).status_code,
            403,
        )
        self.assertEqual(self.send("laura", "/api/requests?status=UNKNOWN").status_code, 422)

    def test_read_missing_and_scope(self):
        self.assertEqual(self.send("laura", "/api/requests/unknown").status_code, 404)
        item = self.create()
        path = f"/api/requests/{item['id']}"
        self.assertEqual(self.send("hugo", path).status_code, 403)
        self.assertEqual(self.send("marc", path).status_code, 403)
        self.assertEqual(self.send("hugo").json(), [])
        self.assertEqual(self.send("marc").json(), [])
        self.assertEqual(self.send("claudia", path).status_code, 200)

    def test_assign_requires_an_agent_and_supervisor(self):
        item = self.create()
        path = f"/api/requests/{item['id']}/assign"
        self.assertEqual(self.send("marc", path, {"assignee_id": "marc"}).status_code, 403)
        self.assertEqual(self.send("claudia", path, {"assignee_id": "hugo"}).status_code, 422)
        self.assertEqual(self.send("claudia").json()[0]["status"], "NEW")

    def test_transition_and_supervisor_only_closing(self):
        path = self.assigned()
        command_path = f"{path}/status"
        self.assertEqual(self.send("marc", path).json()["assignee_id"], "marc")
        self.assertEqual(
            self.send("marc", command_path, {"new_status": "RESOLVED"}).json()["code"],
            "INVALID_TRANSITION",
        )
        self.assertEqual(
            self.send("marc", command_path, {"new_status": "IN_PROGRESS"}).status_code, 200
        )
        early_close = self.send("claudia", command_path, {"new_status": "CLOSED"})
        self.assertEqual(early_close.status_code, 409)
        self.assertEqual(early_close.json()["code"], "INVALID_TRANSITION")
        self.assertEqual(
            self.send("marc", command_path, {"new_status": "RESOLVED"}).status_code, 200
        )
        self.assertEqual(self.send("marc", command_path, {"new_status": "CLOSED"}).status_code, 403)
        self.assertEqual(
            self.send("claudia", command_path, {"new_status": "CLOSED"}).json()["status"], "CLOSED"
        )
        self.assertEqual(self.send("marc", f"{path}/notes", {"text": "Suite"}).status_code, 409)
        closed = self.send("laura", "/api/requests?status=CLOSED").json()
        self.assertEqual([item["status"] for item in closed], ["CLOSED"])
        self.assertEqual(self.send("laura", "/api/requests?status=NEW").json(), [])

    def test_duplicate_creation_and_note(self):
        body = {"title": "Connexion", "description": "Wi-Fi absent"}
        first = self.send("laura", body=body, key="same")
        self.assertEqual(self.send("laura", body=body, key="same").json(), first.json())
        mismatch = self.send("laura", body={**body, "title": "Autre"}, key="same")
        self.assertEqual(mismatch.json()["code"], "IDEMPOTENCY_CONFLICT")
        self.assertEqual(len(self.send("laura").json()), 1)
        path = f"/api/requests/{first.json()['id']}"
        self.send("claudia", f"{path}/assign", {"assignee_id": "marc"})
        note = {"text": "Diagnostic fictif"}
        initial = self.send("marc", f"{path}/notes", note, key="note")
        self.assertEqual(
            self.send("marc", f"{path}/notes", note, key="note").json(), initial.json()
        )
        self.assertEqual(len(self.send("claudia", path).json()["notes"]), 1)
        self.assertNotIn("notes", self.send("laura", path).json())
        self.assertNotIn("notes", self.send("laura").json()[0])
        self.assertEqual(self.send("laura", f"{path}/notes", note, key="note").status_code, 403)

    def test_storage_error_is_atomic_and_retryable(self):
        self.client = TestClient(create_app(fail_once=True, static_dir=None))
        body = {"title": "Connexion", "description": "Wi-Fi absent"}
        failure = self.send("laura", body=body, key="retry")
        self.assertEqual(failure.status_code, 503)
        self.assertEqual(failure.json()["code"], "DEPENDENCY_UNAVAILABLE")
        self.assertEqual(self.send("laura").json(), [])
        success = self.send("laura", body=body, key="retry")
        self.assertEqual(success.status_code, 201)
        self.assertEqual(self.send("laura", body=body, key="retry").json(), success.json())
        self.assertEqual(len(self.send("laura").json()), 1)


class ApplicationTest(unittest.TestCase):
    def test_parallel_duplicate_has_one_effect(self):
        actor = Actor("laura", Role.EMPLOYEE, "team")
        ids = count()
        portal = Portal(MemoryStore(), {}, lambda: f"REQ-{next(ids)}")
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(
                pool.map(
                    lambda _: portal.create(actor, "parallel", "Demande", "Description"), range(20)
                )
            )
        self.assertEqual({item["id"] for item in results}, {"REQ-0"})
        self.assertEqual(len(portal.list(actor)), 1)

    def test_team_and_explicit_internal_permission(self):
        agent = Actor("marc", Role.AGENT, "boreale", internal_notes=True)
        claudia = Actor("claudia", Role.SUPERVISOR, "boreale", internal_notes=True)
        colleague = Actor("autre", Role.SUPERVISOR, "boreale")
        outsider = Actor("externe", Role.SUPERVISOR, "other", internal_notes=True)
        portal = Portal(MemoryStore(), {"marc": agent}, lambda: "REQ-1")
        employee = Actor("laura", Role.EMPLOYEE, "boreale")
        item = portal.create(employee, "create", "Connexion", "Wi-Fi absent")
        portal.assign(claudia, "assign", item["id"], "marc")
        portal.add_note(agent, "add", item["id"], "Note privée")
        self.assertEqual(portal.list(outsider), [])
        self.assertNotIn("notes", portal.get(colleague, item["id"]))
        with self.assertRaises(PortalError) as denied:
            portal.get(outsider, item["id"])
        self.assertEqual(denied.exception.code, ErrorCode.FORBIDDEN)
