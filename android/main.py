"""Titik masuk versi Android: jalankan game (folder game/, aset di ../assets dari folder itu).

Di APK semua file .py sudah diubah jadi .pyc, jadi game dimuat lewat import, bukan lewat nama file."""
import importlib
import os
import sys
import traceback

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "game"))
sys.modules.pop("main", None)                 # nama 'main' harus menunjuk game/main, bukan file ini
try:
    importlib.import_module("main").main()
except SystemExit:
    pass
except Exception:
    # catat error ke folder aplikasi supaya bisa dilacak kalau game tertutup sendiri
    try:
        with open(os.path.join(os.environ.get("ANDROID_PRIVATE", ROOT), "manjing_error.txt"), "w") as fh:
            traceback.print_exc(file=fh)
    except OSError:
        pass
    raise
