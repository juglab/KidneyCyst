"""Updates the KidneyCyst program code from GitHub releases, without a new download of the whole installation.

A release (tag vX.Y.Z on github.com/juglab/KidneyCyst) carries two files, made by .github/workflows/release.yml:
  kidneycyst-X.Y.Z-py3-none-any.whl   the program code (a few hundred KB)
  version.json                        {"version", "wheel", "base", "notes"}
"base" is the installation generation: Python packages, PyTorch and the model. It is BASE below. A release whose base
is newer than the installed one cannot be applied here ("download the new installation" instead).

Two ways in (only for a real installation, never for a dev copy or a test server):
  automatic (default, setting "auto" in ~/.kidneycyst/update_settings.json):
    background(): while the app runs, the new wheel is downloaded into <install>/app/pending/ (nothing changes yet)
    apply_pending(): the next time the app starts, before any page is served, it is installed and checked;
                     the start page then says "Updated to X". A failed install is undone and that version is not retried.
  "Update now" button: start() downloads, installs and restarts at once (the open page reloads by itself).
Installing: the previous wheel moves to <install>/app/previous/, the bundled uv installs the new one with --no-deps
(PyTorch and the rest stay as they are), a fresh Python checks that it imports, and on failure the previous wheel is
put back. A release whose base is newer than BASE is never installed here.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

from . import __version__

BASE = 2                     # bump in a release that needs new Python packages, PyTorch or model (= a new download)
REPO = "juglab/KidneyCyst"
MANIFEST_URL = os.environ.get("KIDNEYCYST_UPDATE_URL") or f"https://github.com/{REPO}/releases/latest/download/version.json"
CHECK_EVERY_S = 24 * 3600

STATE = dict(running=False, done=False, ok=False, step="", error="", version="")


def _home_file(name: str) -> Path:
    d = Path.home() / ".kidneycyst"
    d.mkdir(exist_ok=True)
    return d / name


def _read(name: str) -> dict:
    try:
        v = json.loads(_home_file(name).read_text(encoding="utf-8"))
        return v if isinstance(v, dict) else {}
    except Exception:
        return {}


def _write(name: str, d: dict):
    try:
        _home_file(name).write_text(json.dumps(d, indent=1), encoding="utf-8")
    except Exception:
        pass


def auto_enabled() -> bool:
    return bool(_read("update_settings.json").get("auto", True))


def set_auto(on: bool):
    _write("update_settings.json", dict(_read("update_settings.json"), auto=bool(on)))


def _vt(v: str) -> tuple:
    out = []
    for p in v.lstrip("v").split("."):
        n = "".join(c for c in p if c.isdigit())
        out.append(int(n) if n else 0)
    return tuple(out + [0] * (3 - len(out)))


def install_folder() -> Path | None:
    """<install>/ when this Python is the installation's own env AND the kidneycyst package comes from it
    (a dev copy runs with PYTHONPATH pointing elsewhere: never update that)."""
    f = Path(sys.prefix).resolve().parent
    pkg = Path(__file__).resolve()
    if not (f / "app").is_dir() or not _uv(f):
        return None
    try:
        pkg.relative_to(Path(sys.prefix).resolve())
    except ValueError:
        return None
    return f


def _uv(f: Path) -> Path | None:
    for n in ("uv.exe", "uv"):
        if (f / "tools" / n).exists():
            return f / "tools" / n
    return None


def _cache_file() -> Path:
    return _home_file("update_check.json")


def _fetch_manifest(timeout: float = 4.0) -> dict:
    req = urllib.request.Request(MANIFEST_URL, headers={"User-Agent": f"KidneyCyst/{__version__}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        m = json.loads(r.read().decode("utf-8"))
    if not isinstance(m, dict) or "version" not in m or "wheel" not in m:
        raise ValueError("version.json is incomplete")
    return m


def check(force: bool = False, consume: bool = True) -> dict:
    """What the app shows. Never raises; offline = nothing to show. Asks GitHub at most once a day."""
    f = install_folder()
    res = dict(current=__version__, managed=f is not None, latest="", available=False, needs_download=False, notes="",
               error="", auto=auto_enabled(), pending=_pending_version(f) if f else "", last=None)
    last = _read("update_last.json")
    if last and not last.get("shown"):              # "Updated to X" / "the update to X was undone": shown once
        res["last"] = {k: last.get(k, "") for k in ("ok", "from", "to", "error", "notes")}
        if consume:
            _write("update_last.json", dict(last, shown=True))
    m = None
    cf = _cache_file()
    try:
        c = json.loads(cf.read_text(encoding="utf-8"))
        if not force and time.time() - c.get("t", 0) < CHECK_EVERY_S and c.get("url") == MANIFEST_URL:
            m = c.get("m")
    except Exception:
        pass
    if m is None:
        try:
            m = _fetch_manifest()
            cf.write_text(json.dumps(dict(t=time.time(), url=MANIFEST_URL, m=m)), encoding="utf-8")
        except Exception as e:                      # offline, firewall, no release yet: say nothing
            res["error"] = f"Could not check for updates ({type(e).__name__})."
            return res
    res["latest"], res["notes"] = str(m["version"]), str(m.get("notes", ""))[:2000]
    if _vt(res["latest"]) > _vt(__version__):
        res["available"] = True
        res["needs_download"] = int(m.get("base", BASE)) > BASE
    return res


def _wheel_url(m: dict) -> str:
    if m.get("wheel_url"):
        return m["wheel_url"]
    base = MANIFEST_URL.rsplit("/", 1)[0]
    if "/releases/latest/download" in base:           # a pinned file of that exact release
        base = f"https://github.com/{REPO}/releases/download/v{m['version']}"
    return f"{base}/{m['wheel']}"


def _installed_version(py: str) -> str:
    r = subprocess.run([py, "-c", "import kidneycyst.webapp, kidneycyst.cli, kidneycyst; print(kidneycyst.__version__)"],
                       capture_output=True, text=True, timeout=180, **_quiet())
    if r.returncode != 0:
        raise RuntimeError(((r.stderr or r.stdout).strip().splitlines() or ["import failed"])[-1])
    return r.stdout.strip().splitlines()[-1]


def _quiet() -> dict:
    return dict(creationflags=0x08000000) if os.name == "nt" else {}     # CREATE_NO_WINDOW: no console flashing


def _pip(f: Path, wheel: Path):
    env = dict(os.environ, UV_CACHE_DIR=str(Path(tempfile.gettempdir()) / "kidneycyst-uv-cache"))
    r = subprocess.run([str(_uv(f)), "pip", "install", "--python", sys.executable, "--no-deps", "--reinstall",
                        "--compile-bytecode", str(wheel)], capture_output=True, text=True, env=env, timeout=600, **_quiet())
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip()[-400:])


def start(job_running: bool) -> dict:
    if STATE["running"]:
        return dict(ok=True)
    if job_running:
        return dict(error="A detection is running. Update after it has finished.")
    f = install_folder()
    if f is None:
        return dict(error="This copy of KidneyCyst was not started from an installation, so it cannot update itself.")
    STATE.update(running=True, done=False, ok=False, step="Checking the newest version…", error="", version="")
    threading.Thread(target=_update, args=(f,), daemon=True).start()
    return dict(ok=True)


def _usable(m: dict) -> bool:
    return int(m.get("base", BASE)) <= BASE and _vt(str(m["version"])) > _vt(__version__)


def _download(m: dict, dest: Path) -> Path:
    """The release wheel into dest/, checked against the sha256 in version.json when the release gives one."""
    dest.mkdir(parents=True, exist_ok=True)
    tmp = dest / (m["wheel"] + ".part")
    h = hashlib.sha256()
    req = urllib.request.Request(_wheel_url(m), headers={"User-Agent": f"KidneyCyst/{__version__}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as o:
            for chunk in iter(lambda: r.read(1 << 16), b""):
                h.update(chunk)
                o.write(chunk)
        if m.get("sha256") and h.hexdigest() != m["sha256"]:
            raise RuntimeError("the downloaded file is damaged (checksum does not match)")
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise
    out = dest / m["wheel"]
    os.replace(tmp, out)
    return out


def _install(f: Path, wheel: Path, version: str):
    """Install wheel (anywhere) as the program; on any failure put the previous wheel back and raise."""
    app, prev = f / "app", f / "app" / "previous"
    new = app / wheel.name
    old = [w for w in sorted(app.glob("kidneycyst-*.whl")) if w.name != new.name]
    prev.mkdir(exist_ok=True)
    for w in prev.glob("*.whl"):
        w.unlink()
    for w in old:
        shutil.move(str(w), str(prev / w.name))
    if wheel.resolve() != new.resolve():
        os.replace(wheel, new)
    try:
        _pip(f, new)
        STATE["step"] = "Checking the new version…"
        got = _installed_version(sys.executable)
        if _vt(got) != _vt(version):
            raise RuntimeError(f"installed version reports {got}")
    except Exception as e:                           # roll back to the wheel that was working
        STATE["step"] = "The new version did not work. Putting the previous version back…"
        back = sorted(prev.glob("*.whl"))
        if back:
            _pip(f, back[-1])
            new.unlink(missing_ok=True)
            shutil.move(str(back[-1]), str(app / back[-1].name))
        raise RuntimeError(f"The update to {version} failed and was undone ({e}). KidneyCyst {__version__} "
                           f"is still installed.") from e
    shutil.rmtree(app / "pending", ignore_errors=True)       # whatever was waiting is now older or the same


def _pending_dir(f: Path) -> Path:
    return f / "app" / "pending"


def _pending_version(f: Path) -> str:
    try:
        m = json.loads((_pending_dir(f) / "version.json").read_text(encoding="utf-8"))
        return str(m["version"]) if (_pending_dir(f) / m["wheel"]).exists() and _usable(m) else ""
    except Exception:
        return ""


def background(job_running=lambda: False):
    """Automatic updates, part 1 (runs in the app): download a newer release into app/pending/. Installs nothing."""
    f = install_folder()
    if f is None:
        return
    time.sleep(20)                                   # let the app start first
    while True:
        try:
            if auto_enabled():
                c = check()
                bad = _read("update_last.json")
                if (c["available"] and not c["needs_download"] and c["latest"] != c["pending"]
                        and not (bad.get("ok") is False and bad.get("to") == c["latest"])):   # never retry a failed one
                    m = _fetch_manifest(timeout=15)
                    if _usable(m):
                        pend = _pending_dir(f)
                        shutil.rmtree(pend, ignore_errors=True)
                        _download(m, pend)
                        (pend / "version.json").write_text(json.dumps(m), encoding="utf-8")
        except Exception:
            pass                                     # offline or GitHub unreachable: try again later, say nothing
        time.sleep(CHECK_EVERY_S)


def apply_pending() -> dict | None:
    """Automatic updates, part 2: called when the app starts, before the web server. Returns what happened, or None."""
    f = install_folder()
    if f is None or not auto_enabled():
        return None
    pend = _pending_dir(f)
    try:
        m = json.loads((pend / "version.json").read_text(encoding="utf-8"))
        wheel = pend / m["wheel"]
        if not wheel.exists() or not _usable(m):
            raise FileNotFoundError
    except Exception:
        shutil.rmtree(pend, ignore_errors=True) if pend.exists() else None
        return None
    res = dict(ok=True, to=str(m["version"]), notes=str(m.get("notes", ""))[:2000], error="", t=time.time(), shown=False)
    res["from"] = __version__
    try:
        _install(f, wheel, str(m["version"]))
    except Exception as e:
        res.update(ok=False, error=str(e))
        shutil.rmtree(pend, ignore_errors=True)
    _write("update_last.json", res)
    return res


def _update(f: Path):
    app = f / "app"
    try:
        m = _fetch_manifest(timeout=15)
        if int(m.get("base", BASE)) > BASE:
            raise RuntimeError("This version needs a new download of the installation.")
        if _vt(str(m["version"])) <= _vt(__version__):
            raise RuntimeError(f"KidneyCyst {__version__} is already the newest version.")
        if _pending_version(f) == str(m["version"]):
            new = _pending_dir(f) / m["wheel"]        # already downloaded in the background
        else:
            STATE["step"] = f"Downloading KidneyCyst {m['version']}…"
            new = _download(m, app)
        STATE["step"] = "Installing…"
        _install(f, new, str(m["version"]))
        STATE.update(ok=True, version=str(m["version"]), step=f"KidneyCyst {m['version']} installed. Restarting…")
    except Exception as e:
        for t in app.glob("*.part"):
            t.unlink(missing_ok=True)
        msg = str(e) if isinstance(e, RuntimeError) else f"The update could not be downloaded ({type(e).__name__}: {e})."
        STATE.update(ok=False, error=msg, step="")
    finally:
        STATE.update(running=False, done=True)


def restart(port: int, token: str, close_server, remember=None):
    """Start the updated app on the same port/token (the open page reconnects), then end this process."""
    def go():
        time.sleep(0.8)                              # let the last status answer reach the page
        if remember:
            try:
                remember()
            except Exception:
                pass
        try:
            close_server()
        except Exception:
            pass
        env = dict(os.environ, KIDNEYCYST_PORT=str(port), KIDNEYCYST_TOKEN=token, KIDNEYCYST_NO_BROWSER="1",
                   KIDNEYCYST_RESUME="1", KIDNEYCYST_RESTARTED="1")
        kw = dict(close_fds=True, env=env, stdin=subprocess.DEVNULL)
        if os.name == "nt":
            kw["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000   # detached, new group, no window
        else:
            kw["start_new_session"] = True
        out = sys.stdout if hasattr(sys.stdout, "fileno") else None
        try:
            kw["stdout"] = kw["stderr"] = out.fileno() if out else subprocess.DEVNULL
        except Exception:
            kw["stdout"] = kw["stderr"] = subprocess.DEVNULL
        subprocess.Popen([sys.executable, "-m", "kidneycyst.gui"], **kw)
        os._exit(0)
    threading.Thread(target=go, daemon=True).start()
