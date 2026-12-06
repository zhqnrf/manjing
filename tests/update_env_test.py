"""Buka ulang exe setelah update: variabel PyInstaller (_PYI_*, _MEIPASS2) dari game lama tidak boleh diwariskan,
kalau tidak exe baru memuat python314.dll dari folder _MEI lama yang sudah dihapus ('Failed to load Python DLL')."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
os.environ.update(_PYI_APPLICATION_HOME_DIR=r"C:\x\_MEI1", _PYI_ARCHIVE_FILE="a.exe", _PYI_PARENT_PROCESS_LEVEL="1",
                  _MEIPASS2=r"C:\x\_MEI1", MANJING_CONTOH="tetap")
import updater
env = updater.Updater.env_bersih()
assert not [k for k in env if k.upper().startswith("_PYI_") or k.upper().startswith("_MEIPASS")], env.keys()
assert env["PYINSTALLER_RESET_ENVIRONMENT"] == "1" and env["MANJING_CONTOH"] == "tetap"
src = open(os.path.join(HERE, "..", "game", "updater.py"), encoding="utf-8").read()
assert src.count("env=self.env_bersih()") == 2, "kedua jalur buka ulang (langsung & .bat) harus pakai env bersih"
print("update env bersih ok")
