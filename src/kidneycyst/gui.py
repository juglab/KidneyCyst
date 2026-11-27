"""Starts the KidneyCyst app (a local web page in the browser). Kept as `kidneycyst.gui` so existing launchers work.

Before the web server starts, an update downloaded in the background last time is installed (updater.apply_pending);
the freshly installed modules are then imported instead of the ones already loaded."""
import importlib
import sys


def main():
    try:
        from . import updater
        r = updater.apply_pending()
    except Exception:
        r = None
    if r and r.get("ok"):
        for k in [k for k in sys.modules if k == "kidneycyst" or k.startswith("kidneycyst.")]:
            del sys.modules[k]
    importlib.import_module("kidneycyst.webapp").main()


if __name__ == "__main__":
    main()
