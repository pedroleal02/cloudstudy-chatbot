from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import threading
from urllib.parse import unquote, urlparse


FRONTEND_DIR = Path(__file__).resolve().parents[3] / "frontend"


class MockState:
    def __init__(self):
        self.reset()

    def reset(self):
        self.email = None
        self.notebooks = []
        self.documents_by_notebook = {}
        self.chat_response = None
        self.chat_error_status = None
        self.nb_counter = 0
        self.doc_counter = 0


class CloudStudyMockServer:
    def __init__(self):
        self.state = MockState()
        self._server = None
        self._thread = None
        self.base_url = ""

    def start(self):
        state = self.state
        server_ref = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format, *args):
                return

            def _send_json(self, status: int, body: dict | None = None):
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                if body is not None:
                    self.wfile.write(json.dumps(body).encode("utf-8"))

            def _read_json(self) -> dict:
                length = int(self.headers.get("Content-Length", "0"))
                if length == 0:
                    return {}
                raw = self.rfile.read(length)
                return json.loads(raw.decode("utf-8"))

            def _serve_static(self, path: str):
                if path == "/config.js":
                    content = (
                        f'const API_URL = "{server_ref.base_url}/api";\n'
                        'const COGNITO_CONFIG = {\n'
                        '  region: "us-east-1",\n'
                        '  userPoolId: "us-east-1_nh10bzBWJ",\n'
                        '  clientId: "6fnd0k4ll3kn5td28a09ld9jmp",\n'
                        '  domain: "https://us-east-1nh10bzbwj.auth.us-east-1.amazoncognito.com",\n'
                        '};\n'
                    ).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/javascript; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(content)
                    return

                rel = "index.html" if path in ("", "/") else path.lstrip("/")
                target = (FRONTEND_DIR / rel).resolve()
                if not str(target).startswith(str(FRONTEND_DIR.resolve())) or not target.is_file():
                    self.send_response(404)
                    self.end_headers()
                    return

                mime, _ = mimetypes.guess_type(str(target))
                self.send_response(200)
                self.send_header("Content-Type", mime or "application/octet-stream")
                self.end_headers()
                self.wfile.write(target.read_bytes())

            def do_GET(self):
                parsed = urlparse(self.path)
                path = parsed.path

                if not path.startswith("/api/"):
                    self._serve_static(path)
                    return

                parts = [unquote(p) for p in path.strip("/").split("/")]
                if parts == ["api", "notebooks"]:
                    self._send_json(200, {"notebooks": state.notebooks})
                    return

                if len(parts) == 3 and parts[:2] == ["api", "notebooks"]:
                    nb_id = parts[2]
                    found = next((n for n in state.notebooks if n["notebookId"] == nb_id), None)
                    if not found:
                        self._send_json(404, {"erro": "Notebook não encontrado."})
                        return
                    self._send_json(200, {"notebook": found})
                    return

                if len(parts) == 4 and parts[:2] == ["api", "notebooks"] and parts[3] == "documentos":
                    nb_id = parts[2]
                    docs = state.documents_by_notebook.get(nb_id, [])
                    self._send_json(200, {"documentos": docs})
                    return

                self._send_json(404, {"erro": "Rota não encontrada."})

            def do_POST(self):
                parsed = urlparse(self.path)
                parts = [unquote(p) for p in parsed.path.strip("/").split("/")]

                if parts == ["api", "s3", "upload"]:
                    length = int(self.headers.get("Content-Length", "0"))
                    if length > 0:
                        self.rfile.read(length)
                    self.send_response(204)
                    self.end_headers()
                    return

                if parts == ["api", "notebooks"]:
                    body = self._read_json()
                    state.nb_counter += 1
                    now = datetime.now(timezone.utc).isoformat()
                    novo = {
                        "notebookId": f"01JD5ZK3Q8X7M2N4P6R8T0NB{state.nb_counter:02d}",
                        "nome": body.get("nome", ""),
                        "descricao": body.get("descricao", ""),
                        "criadoEm": now,
                        "atualizadoEm": now,
                    }
                    state.notebooks.append(novo)
                    state.documents_by_notebook[novo["notebookId"]] = []
                    self._send_json(201, {"notebook": novo})
                    return

                if len(parts) == 5 and parts[:2] == ["api", "notebooks"] and parts[3:] == ["documentos", "upload"]:
                    nb_id = parts[2]
                    body = self._read_json()
                    state.doc_counter += 1
                    nome = body.get("nome", "")
                    ext = nome.rsplit(".", 1)[-1].lower() if "." in nome else ""
                    doc = {
                        "documentoId": f"01JD5ZK3Q8X7M2N4P6R8T0UP{state.doc_counter:02d}",
                        "nome": nome,
                        "tipo": ext,
                        "tamanhoBytes": body.get("tamanhoBytes", 0),
                        "status": "PENDENTE",
                        "criadoEm": datetime.now(timezone.utc).isoformat(),
                    }
                    state.documents_by_notebook.setdefault(nb_id, []).append(doc)
                    self._send_json(
                        201,
                        {
                            "documento": doc,
                            "upload": {
                                "url": f"{server_ref.base_url}/api/s3/upload",
                                "campos": {"key": f"uploads/{doc['documentoId']}/{nome}"},
                            },
                        },
                    )
                    return

                if len(parts) == 6 and parts[:2] == ["api", "notebooks"] and parts[3] == "documentos" and parts[5] == "confirmar":
                    nb_id = parts[2]
                    doc_id = parts[4]
                    docs = state.documents_by_notebook.get(nb_id, [])
                    doc = next((d for d in docs if d["documentoId"] == doc_id), None)
                    if not doc:
                        self._send_json(404, {"erro": "Documento não encontrado."})
                        return
                    doc["status"] = "INDEXANDO"
                    self._send_json(200, {"documento": doc})
                    return

                if parts == ["api", "chat"]:
                    self._read_json()
                    if state.chat_error_status:
                        self._send_json(state.chat_error_status, {"erro": "Erro interno ao consultar o tutor."})
                        return
                    payload = state.chat_response or {"resposta": "Resposta padrão.", "referencias": []}
                    self._send_json(200, payload)
                    return

                self._send_json(404, {"erro": "Rota não encontrada."})

            def do_PATCH(self):
                parsed = urlparse(self.path)
                parts = [unquote(p) for p in parsed.path.strip("/").split("/")]

                if len(parts) == 3 and parts[:2] == ["api", "notebooks"]:
                    nb_id = parts[2]
                    body = self._read_json()
                    found = next((n for n in state.notebooks if n["notebookId"] == nb_id), None)
                    if not found:
                        self._send_json(404, {"erro": "Notebook não encontrado."})
                        return
                    if "nome" in body:
                        found["nome"] = body["nome"]
                    if "descricao" in body:
                        found["descricao"] = body["descricao"]
                    found["atualizadoEm"] = datetime.now(timezone.utc).isoformat()
                    self._send_json(200, {"notebook": found})
                    return

                self._send_json(404, {"erro": "Rota não encontrada."})

            def do_DELETE(self):
                parsed = urlparse(self.path)
                parts = [unquote(p) for p in parsed.path.strip("/").split("/")]

                if len(parts) == 3 and parts[:2] == ["api", "notebooks"]:
                    nb_id = parts[2]
                    state.notebooks = [n for n in state.notebooks if n["notebookId"] != nb_id]
                    state.documents_by_notebook.pop(nb_id, None)
                    self.send_response(204)
                    self.end_headers()
                    return

                if len(parts) == 5 and parts[:2] == ["api", "notebooks"] and parts[3] == "documentos":
                    nb_id = parts[2]
                    doc_id = parts[4]
                    docs = state.documents_by_notebook.get(nb_id, [])
                    state.documents_by_notebook[nb_id] = [d for d in docs if d["documentoId"] != doc_id]
                    self.send_response(204)
                    self.end_headers()
                    return

                self._send_json(404, {"erro": "Rota não encontrada."})

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        port = self._server.server_address[1]
        self.base_url = f"http://127.0.0.1:{port}"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def stop(self):
        if self._server:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
