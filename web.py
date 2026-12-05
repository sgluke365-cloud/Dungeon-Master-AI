"""The browser screen for the Local Dungeon Master.

Start it with:   python3 dm.py --web

It serves one page (ui.html) at http://127.0.0.1:8765. Only this computer can open it:
the server listens on the loopback address and refuses requests from other websites.
The DM's words are streamed to the page as they are written. Standard library only.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
import traceback
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Callable, List, Optional, Tuple

import dm

HERE = Path(__file__).resolve().parent


class StreamUI:
    """Sends everything the game shows to the browser as lines of JSON."""

    def __init__(self, send: Callable[[dict], None]):
        self.send = send

    def begin_reply(self) -> None:
        self.send({"t": "begin"})

    def reply_text(self, text: str) -> None:
        if text:
            self.send({"t": "text", "s": text})

    def end_reply(self) -> None:
        self.send({"t": "end"})

    def abort_reply(self) -> None:
        self.send({"t": "abort"})

    def effect(self, kind: str, text: str) -> None:
        self.send({"t": "fx", "kind": kind, "s": text})

    def roll(self, r: dict) -> None:
        self.send(dict(r, t="roll"))

    def info(self, text: str) -> None:
        self.send({"t": "info", "s": text})

    def error(self, text: str) -> None:
        self.send({"t": "error", "s": text})

    def scene(self, scene: dict) -> None:
        self.send({"t": "scene", "scene": scene})

    def speech(self, piece: dict) -> None:
        self.send(dict(piece, t="say"))


def quiet_ui() -> StreamUI:
    return StreamUI(lambda event: None)


class Worker:
    """Runs a helper script (voice.py or listen.py) in the voice Python made by setup-voice.sh.

    One request at a time: a JSON line, optionally followed by bytes; the reply is a JSON line,
    followed by bytes when it says {"bytes": N}."""

    script = ""
    files: List[str] = []
    what = ""

    def __init__(self):
        self.voice_dir = HERE / "voice"
        self.python = self.voice_dir / "env" / "bin" / "python"
        self.log = self.voice_dir / f"{Path(self.script).stem}.log"
        self.proc: Optional[subprocess.Popen] = None
        self.lock = threading.Lock()
        self.error = ""

    def installed(self) -> bool:
        return self.python.exists() and all((self.voice_dir / f).exists() for f in self.files)

    def status(self) -> dict:
        if not self.installed():
            return {"ready": False, "reason": f"{self.what} isn't set up yet. To add it, run "
                                              f"./setup-voice.sh {self.what.lower()} in Terminal from the game folder."}
        return {"ready": not self.error, "reason": self.error}

    def _start(self) -> None:
        log = open(self.log, "ab")
        self.proc = subprocess.Popen([str(self.python), str(HERE / self.script)], stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=log, cwd=str(HERE))
        log.close()
        hello = json.loads(self.proc.stdout.readline() or b'{"ok": false, "error": "it stopped"}')
        if not hello.get("ok"):
            self.stop()
            raise RuntimeError(hello.get("error", "it didn't start"))

    def warm_up(self) -> None:
        """Load the model in the background so the first request is quick."""
        if self.installed():
            threading.Thread(target=self._warm, daemon=True).start()

    def _warm(self) -> None:
        try:
            with self.lock:
                if self.proc is None:
                    self._start()
        except Exception as e:
            self.error = f"{self.what} couldn't start: {e}. Details are in voice/{self.log.name}."

    def call(self, request: dict, payload: bytes = b"") -> Tuple[dict, bytes]:
        if not self.installed():
            raise RuntimeError(self.status()["reason"])
        with self.lock:
            for attempt in (1, 2):  # if the worker died, start it again once
                try:
                    if self.proc is None or self.proc.poll() is not None:
                        self._start()
                    if payload:
                        request = dict(request, bytes=len(payload))
                    self.proc.stdin.write((json.dumps(request) + "\n").encode("utf-8") + payload)
                    self.proc.stdin.flush()
                    head = json.loads(self.proc.stdout.readline())
                    if not head.get("ok"):
                        raise ValueError(head.get("error", "that didn't work"))
                    data = self.proc.stdout.read(head["bytes"]) if "bytes" in head else b""
                    self.error = ""
                    return head, data
                except ValueError:
                    raise
                except Exception as e:
                    self.stop()
                    if attempt == 2:
                        self.error = f"{self.what} stopped working: {e}. Details are in voice/{self.log.name}."
                        raise RuntimeError(self.error)
        raise RuntimeError(f"{self.what} isn't available.")

    def stop(self) -> None:
        if self.proc is not None:
            try:
                self.proc.kill()
            except OSError:
                pass
            self.proc = None


class VoiceWorker(Worker):
    """Narration: text to speech with Kokoro (voice.py)."""
    script = "voice.py"
    files = ["kokoro-v1.0.onnx", "voices-v1.0.bin"]
    what = "Narration"

    def speak(self, text: str, voice: str, speed: float) -> bytes:
        return self.call({"text": text, "voice": voice, "speed": speed})[1]


class EarsWorker(Worker):
    """Listening: the player's speech to text with Parakeet (listen.py)."""
    script = "listen.py"
    files = ["ears/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/" + f
             for f in ("encoder.int8.onnx", "decoder.int8.onnx", "joiner.int8.onnx", "tokens.txt")]
    what = "Listening"

    def hear(self, wav: bytes) -> str:
        return self.call({}, wav)[0].get("text", "")


class App:
    def __init__(self, client: dm.Ollama, save_dir: Path):
        self.client = client
        self.save_dir = save_dir
        self.session: Optional[dm.Session] = None
        self.busy = threading.Lock()
        self.rolled: dict = {}  # class -> stats offered on the new-character screen
        self.voice = VoiceWorker()
        self.ears = EarsWorker()

    # ---- information for the page

    def status(self) -> dict:
        try:
            models = self.client.list_models()
        except dm.OllamaError as e:
            return {"ollama": False, "error": str(e), "model": self.client.model,
                    "has_model": False, "models": []}
        return {"ollama": True, "error": "", "model": self.client.model,
                "has_model": self.client.has_model(models), "models": models}

    def saves(self) -> list:
        if not self.save_dir.exists():
            return []
        out = []
        files = sorted(self.save_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        for p in files[:12]:
            try:
                g = json.loads(p.read_text(encoding="utf-8"))
                c = g["character"]
                out.append({"file": p.name, "name": c["name"], "class": c["class"],
                            "level": c["level"], "location": g.get("location", ""),
                            "when": g.get("saved", "")[:16].replace("T", " "),
                            "points": dm.list_points(p),
                            "ended": dm.OUTCOMES.get((g.get("ended") or {}).get("outcome", ""), ""),
                            "scene": g.get("scene") or dm.starting_scene(g.get("setting", ""))})
            except (ValueError, KeyError, OSError):
                continue
        return out

    def view(self) -> Optional[dict]:
        s = self.session
        if s is None:
            return None
        g, c = s.g, s.ch
        lvl = c["level"]
        return {
            "character": {
                "name": c["name"], "class": c["class"], "level": lvl, "xp": c["xp"],
                "next_xp": s.next_level_xp(), "prev_xp": dm.XP_TABLE[lvl - 1],
                "hp": c["hp"], "max_hp": c["max_hp"], "ac": c["ac"], "gold": c["gold"],
                "stats": {k: [v, dm.mod(v)] for k, v in c["stats"].items()},
                "attack": {"name": c["attack"]["name"], "bonus": s.attack_bonus(),
                           "damage": c["attack"]["damage"]
                           + dm.fmt_mod(dm.mod(c["stats"][c["attack"]["stat"]]))},
                "features": c["features"], "backstory": c.get("backstory", ""),
            },
            "inventory": dm.group_items(c["inventory"]),
            "quests": g["quests"],
            "location": g.get("location", ""),
            "scene": g["scene"],
            "trail": g["trail"],
            "places": g["places"],
            "pending": s.pending_labels(),
            "log": g["log"][-120:],
            "can_undo": bool(s.undo) and not g["hardcore"],
            "can_retry": s.can_retry(),
            "story": s.story_view(),
            "started": bool(g["history"]),
            "summary": g.get("summary", ""),
            "setting": g.get("setting", ""),
            "file": s.path.name,
            "points": dm.list_points(s.path),
            "point_name": s.default_point_name(),
            "cast": {name: info["voice"] for name, info in s.g.get("cast", {}).items()},
        }

    # ---- starting and loading games

    def roll_stats(self, cls: str) -> dict:
        if cls not in dm.CLASSES:
            raise ValueError("Unknown class.")
        self.rolled[cls] = dm.roll_stats(cls)
        return self.rolled[cls]

    def new_game(self, body: dict) -> None:
        name = str(body.get("name") or "").strip()[:40] or "Wren"
        cls = body.get("class")
        if cls not in dm.CLASSES:
            raise ValueError("Choose a class.")
        stats = self.rolled.get(cls) or dm.roll_stats(cls)  # the stats the page showed
        pick = body.get("setting")
        if isinstance(pick, int) and 0 <= pick < len(dm.SETTINGS):
            setting = dm.SETTINGS[pick][1]
        else:
            setting = str(body.get("custom") or "").strip()[:400] or dm.SETTINGS[0][1]
        backstory = str(body.get("backstory") or "").strip()[:400]
        length = body.get("length") if body.get("length") in dm.LENGTHS else dm.DEFAULT_LENGTH
        now = datetime.now()
        game = {
            "version": 1, "created": now.isoformat(timespec="seconds"), "setting": setting,
            "character": dm.make_character(name, cls, stats, backstory), "location": "",
            "quests": [], "summary": "", "history": [], "pending": [], "turn": 0,
            "length": length, "hardcore": bool(body.get("hardcore")),
        }
        path = self.save_dir / f"{dm.slug(name)}-{now:%Y%m%d-%H%M%S}.json"
        self.session = dm.Session(game, self.client, path, quiet_ui())
        self.session.save()
        self.rolled = {}

    def save_path(self, file: str) -> Path:
        if not re.fullmatch(r"[\w.-]+\.json", file or ""):
            raise ValueError("That isn't a saved game.")
        return self.save_dir / file

    def load(self, file: str) -> None:
        path = self.save_path(file)
        game = json.loads(path.read_text(encoding="utf-8"))
        self.session = dm.Session(game, self.client, path, quiet_ui())

    # ---- a turn, streamed

    def turn(self, action: str, text: str, send: Callable[[dict], None], narrator: str = "") -> None:
        s = self.session
        if s is None:
            send({"t": "error", "s": "No adventure is open."})
            return
        if narrator:
            s.set_narrator(narrator)  # so no character is given the narrator's voice
        s.ui = StreamUI(send)
        try:
            if action == "begin" and not s.g["history"]:
                s.begin()
            elif action == "say" and text.strip():
                s.act(text.strip()[:2000])
            elif action == "roll" and s.g["pending"]:
                s.roll_now()
            elif action == "attack":
                s.attack(text.strip()[:200])
            elif action == "retry":
                if not s.retry():
                    send({"t": "info", "s": "Nothing to retry yet."})
        except Exception as e:  # keep the server alive whatever happens
            traceback.print_exc()
            send({"t": "error", "s": f"Something went wrong: {e}"})
        finally:
            s.ui = quiet_ui()
        send({"t": "state", "state": self.view()})


class Handler(BaseHTTPRequestHandler):
    app: App = None  # set by serve()
    port: int = 0
    httpd = None     # the server, so Quit can stop it
    server_version = "LocalDM/1.0"

    def log_message(self, *args) -> None:
        pass

    # ---- helpers

    def _send_json(self, obj, code: int = 200) -> None:
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _same_machine(self) -> bool:
        """Only this page may drive the game: blocks other websites and DNS tricks."""
        host = (self.headers.get("Host") or "").split(":")[0]
        if host not in ("127.0.0.1", "localhost"):
            return False
        origin = self.headers.get("Origin")
        if origin and origin not in (f"http://127.0.0.1:{self.port}", f"http://localhost:{self.port}"):
            return False
        return True

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length > 100_000:
            raise ValueError("Request too large.")
        raw = self.rfile.read(length) if length else b"{}"
        data = json.loads(raw or b"{}")
        return data if isinstance(data, dict) else {}

    # ---- routes

    def do_GET(self) -> None:
        if not self._same_machine():
            return self._send_json({"error": "Not allowed."}, 403)
        path = self.path.split("?")[0]
        app = self.app
        if path in ("/", "/index.html"):
            data = (HERE / "ui.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
        elif path == "/api/hello":
            self._send_json({
                "status": app.status(), "saves": app.saves(), "state": app.view(),
                "classes": [{"name": n, "blurb": c["blurb"]} for n, c in dm.CLASSES.items()],
                "settings": [label for label, _ in dm.SETTINGS],
                "lengths": [{"key": k, "label": v["label"], "blurb": v["blurb"]} for k, v in dm.LENGTHS.items()],
                "version": dm.__version__,
                "voice": dict(app.voice.status(), default=dm.DEFAULT_NARRATOR,
                              voices=[[v, dm.voice_label(v)] for v in sorted(dm.ALL_VOICES)]),
                "ears": app.ears.status(),
            })
        elif path == "/api/state":
            self._send_json({"state": app.view()})
        else:
            self._send_json({"error": "Not found."}, 404)

    def do_POST(self) -> None:
        path = self.path.split("?")[0]
        kind = self.headers.get("Content-Type") or ""
        if path == "/api/listen" and self._same_machine() and kind.startswith("audio/wav"):
            return self._listen()
        if not self._same_machine() or "application/json" not in kind:
            return self._send_json({"error": "Not allowed."}, 403)
        app = self.app
        try:
            body = self._body()
        except ValueError as e:
            return self._send_json({"error": str(e)}, 400)

        if path == "/api/turn":
            return self._turn(body)
        if path == "/api/speak":
            return self._speak(body)  # runs alongside a turn, so speaking starts while the DM writes
        if not app.busy.acquire(blocking=False):
            return self._send_json({"error": "The DM is still speaking."}, 409)
        try:
            if path == "/api/stats":
                self._send_json({"stats": app.roll_stats(body.get("class", ""))})
            elif path == "/api/new":
                app.new_game(body)
                self._send_json({"state": app.view()})
            elif path == "/api/load":
                app.load(str(body.get("file", "")))
                self._send_json({"state": app.view()})
            elif path == "/api/point/save":
                if app.session is None:
                    raise ValueError("No adventure is open.")
                point = app.session.save_point(str(body.get("name") or ""))
                self._send_json({"point": point, "state": app.view()})
            elif path == "/api/point/load":
                # From the title screen the page names the adventure too.
                if body.get("save"):
                    app.load(str(body["save"]))
                if app.session is None:
                    raise ValueError("No adventure is open.")
                name, kept = app.session.go_back(str(body.get("file", "")))
                self._send_json({"state": app.view(), "name": name, "kept": kept})
            elif path == "/api/point/delete":
                where = app.save_path(str(body["save"])) if body.get("save") else \
                    app.session.path if app.session else None
                if where is None:
                    raise ValueError("No adventure is open.")
                dm.delete_point(where, str(body.get("file", "")))
                self._send_json({"points": dm.list_points(where)})
            elif path in ("/api/story/wrap", "/api/story/continue"):
                if app.session is None:
                    raise ValueError("No adventure is open.")
                if path.endswith("wrap"):
                    if not app.session.wrap_up():
                        raise ValueError("The story is already heading for its ending.")
                else:
                    app.session.keep_playing()
                self._send_json({"state": app.view()})
            elif path == "/api/undo":
                if app.session is not None and app.session.g.get("hardcore"):
                    self._send_json({"error": "Hardcore games have no undo."}, 400)
                elif app.session is None or not app.session.undo_turn():
                    self._send_json({"error": "Nothing to undo."}, 400)
                else:
                    self._send_json({"state": app.view()})
            elif path == "/api/quit":
                # Save, answer the page, then stop the server (Play Dungeon Master.command then exits).
                if app.session:
                    app.session.save()
                self._send_json({"ok": True})
                threading.Thread(target=self.httpd.shutdown, daemon=True).start()
            elif path == "/api/delete":
                where = app.save_path(str(body.get("file", "")))
                if app.session is not None and app.session.path == where:
                    app.session = None  # it is the open one: close it first
                name = json.loads(where.read_text(encoding="utf-8"))["character"]["name"] \
                    if where.is_file() else ""
                kept = dm.delete_adventure(where)
                self._send_json({"saves": app.saves(), "kept": kept, "name": name})
            elif path == "/api/restore":
                dm.restore_adventure(app.save_dir, str(body.get("kept", "")))
                self._send_json({"saves": app.saves()})
            elif path == "/api/leave":
                if app.session:
                    app.session.save()
                app.session = None
                self._send_json({"saves": app.saves()})
            else:
                self._send_json({"error": "Not found."}, 404)
        except (ValueError, KeyError, OSError) as e:
            self._send_json({"error": str(e) or "That didn't work."}, 400)
        finally:
            app.busy.release()

    def _listen(self) -> None:
        """The player's recorded words (a WAV from the page) -> text, with the story's names fixed."""
        length = int(self.headers.get("Content-Length") or 0)
        if not 44 < length <= 4_000_000:  # up to about two minutes at 16 kHz
            return self._send_json({"error": "That recording is empty or too long."}, 400)
        wav = self.rfile.read(length)
        try:
            heard = self.app.ears.hear(wav)
        except (RuntimeError, ValueError) as e:
            return self._send_json({"error": str(e)}, 503)
        s = self.app.session
        text = dm.fix_names(heard, s.known_names()) if s and heard else heard
        self._send_json({"text": text, "heard": heard})

    def _speak(self, body: dict) -> None:
        text = dm.speakable(str(body.get("text", "")))[:1200]
        voice = str(body.get("voice") or dm.DEFAULT_NARRATOR)
        try:
            speed = min(2.0, max(0.5, float(body.get("speed", 1.0))))
        except (TypeError, ValueError):
            speed = 1.0
        if not text or not dm.valid_voice(voice):
            return self._send_json({"error": "Nothing to say, or an unknown voice."}, 400)
        try:
            data = self.app.voice.speak(text, voice, speed)
        except (RuntimeError, ValueError) as e:
            return self._send_json({"error": str(e)}, 503)
        self.send_response(200)
        self.send_header("Content-Type", "audio/wav")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the page stopped wanting it (narration skipped)

    def _turn(self, body: dict) -> None:
        app = self.app
        if not app.busy.acquire(blocking=False):
            return self._send_json({"error": "The DM is still speaking."}, 409)
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Accel-Buffering", "no")
            self.end_headers()
            gone = [False]

            def send(event: dict) -> None:
                if gone[0]:
                    return  # the page was closed; finish the turn anyway so it's saved
                try:
                    self.wfile.write((json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8"))
                    self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError, OSError):
                    gone[0] = True

            app.turn(str(body.get("action", "")), str(body.get("text", "")), send,
                     str(body.get("narrator", "")))
        finally:
            app.busy.release()


def serve(client: dm.Ollama, save_dir: Path, port: int = 8765, open_browser: bool = True) -> None:
    app = App(client, save_dir)
    app.voice.warm_up()
    app.ears.warm_up()
    httpd = None
    for p in range(port, port + 20):
        try:
            httpd = ThreadingHTTPServer(("127.0.0.1", p), Handler)
            break
        except OSError:
            continue
    if httpd is None:
        print(dm.paint(f"  Couldn't find a free port near {port}.", dm.RED))
        sys.exit(1)
    httpd.daemon_threads = True
    Handler.app = app
    Handler.port = httpd.server_address[1]
    Handler.httpd = httpd
    url = f"http://127.0.0.1:{Handler.port}/"
    print(dm.paint("\n  ⚔  LOCAL DUNGEON MASTER  ⚔", dm.BOLD, dm.MAGENTA)
          + dm.paint(f"  v{dm.__version__}", dm.DIM))
    print(f"  Your game is at  {dm.paint(url, dm.CYAN, dm.BOLD)}")
    print(dm.paint("  Only this computer can open it. To stop, click Quit in the game or press Ctrl+C here.", dm.DIM))
    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        if app.session:
            app.session.save()
        app.voice.stop()
        app.ears.stop()
        httpd.server_close()
        print(dm.paint("\n  Game saved. The lantern goes out.", dm.DIM))
