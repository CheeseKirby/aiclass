"""Loopback-only authenticated task API; transport-independent handlers are tested offline."""

import hmac
import json
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import runtime


class TaskService:
    def __init__(
        self, directory, projects, tokens, runner, *, allow_write=False, max_workers=2
    ):
        if not tokens or any(
            not isinstance(token, str)
            or len(token) < 32
            or not token.isascii()
            or not isinstance(owner, str)
            or not owner
            for token, owner in tokens.items()
        ):
            raise ValueError(
                "service needs ASCII bearer tokens of at least 32 characters"
            )
        if type(max_workers) is not int or not 1 <= max_workers <= 8:
            raise ValueError("invalid worker limit")
        self.runtime = runtime.TaskRuntime(directory)
        self.projects = dict(projects)
        self.tokens = dict(tokens)
        self.runner = runner
        self.allow_write = allow_write
        self.pool = ThreadPoolExecutor(
            max_workers=max_workers, thread_name_prefix="equation"
        )
        self.slots = threading.BoundedSemaphore(max_workers)
        self.lock = threading.Lock()
        self.jobs = {}
        self.closed = False

    def authenticate(self, authorization):
        if (
            not isinstance(authorization, str)
            or not authorization.startswith("Bearer ")
            or not authorization.isascii()
        ):
            return None
        candidate = authorization[7:]
        return next(
            (
                owner
                for token, owner in self.tokens.items()
                if hmac.compare_digest(candidate, token)
            ),
            None,
        )

    def schedule(self, task_id, owner):
        self.runtime.store.task(task_id, owner)
        with self.lock:
            if (
                self.closed
                or task_id in self.jobs
                or not self.slots.acquire(blocking=False)
            ):
                return False
            try:
                self.runtime.store.update_task(task_id, owner, cancelled=0)
                future = self.pool.submit(self._work, task_id, owner)
            except BaseException:
                self.slots.release()
                raise
            self.jobs[task_id] = (owner, future)

        def finished(_):
            with self.lock:
                self.jobs.pop(task_id, None)
                self.slots.release()

        future.add_done_callback(finished)
        return True

    def _work(self, task_id, owner):
        try:
            self.runner(self.runtime, task_id, owner)
        except Exception:
            # Do not serialize provider exceptions or credentials to the HTTP client.
            try:
                if self.runtime.store.task(task_id, owner)["status"] != "running":
                    self.runtime.store.update_task(task_id, owner, status="interrupted")
            except Exception:
                pass

    def dispatch(self, method, path, authorization, body=b"", *, origin=None):
        owner = self.authenticate(authorization)
        if owner is None:
            return 401, {"error": "unauthorized"}
        if origin is not None:
            return 403, {"error": "browser_origins_not_allowed"}
        if len(body) > 32768:
            return 413, {"error": "request_too_large"}
        try:
            data = json.loads(body.decode("utf-8")) if body else {}
            if not isinstance(data, dict):
                raise ValueError("object required")
            if method == "POST" and path == "/tasks":
                if set(data) - {
                    "project",
                    "goal",
                    "constraints",
                    "profile",
                    "writable",
                } or not {"project", "goal"} <= set(data):
                    raise ValueError("invalid task fields")
                if (
                    not isinstance(data["project"], str)
                    or data["project"] not in self.projects
                ):
                    raise ValueError("unknown project")
                writable = data.get("writable", False)
                if type(writable) is not bool:
                    raise ValueError("invalid writable flag")
                if writable and not self.allow_write:
                    return 403, {"error": "write_not_granted"}
                task = self.runtime.create(
                    self.projects[data["project"]],
                    data["goal"],
                    owner=owner,
                    constraints=data.get("constraints", ()),
                    profile=data.get("profile", "balanced"),
                    writable=writable,
                )
                return 201, task
            match = re.fullmatch(
                r"/tasks/([0-9a-f]{32})(?:/(resume|cancel|delivery))?", path
            )
            if match is None:
                return 404, {"error": "not_found"}
            task_id, operation = match.groups()
            self.runtime.store.task(task_id, owner)
            if data:
                raise ValueError("unexpected request fields")
            if method == "GET" and operation is None:
                return 200, self.runtime.status(task_id, owner)
            if method == "GET" and operation == "delivery":
                return 200, self.runtime.delivery(task_id, owner)
            if method == "POST" and operation == "cancel":
                self.runtime.cancel(task_id, owner)
                return 200, {"cancel_requested": True}
            if method == "POST" and operation == "resume":
                scheduled = self.schedule(task_id, owner)
                return (202 if scheduled else 409), {"scheduled": scheduled}
            return 405, {"error": "method_not_allowed"}
        except KeyError:
            return 404, {"error": "not_found"}
        except (ValueError, TypeError, UnicodeError):
            return 400, {"error": "invalid_request"}
        except Exception:
            return 500, {"error": "internal_error"}

    def close(self):
        with self.lock:
            self.closed = True
            tasks = list(self.jobs.items())
        for task_id, (owner, _) in tasks:
            self.runtime.cancel(task_id, owner)
        self.pool.shutdown(wait=True, cancel_futures=True)


def serve(service, port=8765):
    """Deliberately not a public/multi-tenant production web server."""

    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(5)

        def log_message(self, *args):
            pass

        def handle_request(self):
            try:
                if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
                    status, result = 403, {"error": "invalid_host"}
                elif service.authenticate(self.headers.get("Authorization")) is None:
                    status, result = 401, {"error": "unauthorized"}
                elif (
                    self.headers.get("Transfer-Encoding") is not None
                    or len(self.headers.get_all("Content-Length", [])) > 1
                ):
                    status, result = 400, {"error": "invalid_framing"}
                else:
                    length = int(self.headers.get("Content-Length", "0"))
                    if not 0 <= length <= 32768:
                        status, result = 413, {"error": "request_too_large"}
                    else:
                        body = self.rfile.read(length)
                        if len(body) != length:
                            raise ValueError("incomplete body")
                        status, result = service.dispatch(
                            self.command,
                            self.path,
                            self.headers.get("Authorization"),
                            body,
                            origin=self.headers.get("Origin"),
                        )
                output = json.dumps(result, ensure_ascii=True).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(output)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(output)
            except (ValueError, OSError):
                self.close_connection = True

        do_GET = handle_request
        do_POST = handle_request

    class Server(ThreadingHTTPServer):
        daemon_threads = True

        def __init__(self, *args):
            self.connections = threading.BoundedSemaphore(16)
            super().__init__(*args)

        def process_request(self, request, client_address):
            if not self.connections.acquire(blocking=False):
                self.shutdown_request(request)
                return
            try:
                super().process_request(request, client_address)
            except BaseException:
                self.connections.release()
                raise

        def process_request_thread(self, request, client_address):
            try:
                super().process_request_thread(request, client_address)
            finally:
                self.connections.release()

    try:
        with Server(("127.0.0.1", port), Handler) as server:
            server.serve_forever()
    finally:
        service.close()
