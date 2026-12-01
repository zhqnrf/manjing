"""Setiap file game/*.py harus ada di main.GAME_MODULES (dimuat di awal, aman saat .exe diganti)."""
import os, sys, tempfile, glob
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"; os.environ["APPDATA"] = tempfile.mkdtemp()
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "game"))
import main
have = {os.path.basename(p)[:-3] for p in glob.glob(os.path.join(HERE, "..", "game", "*.py"))} - {"main", "engine"}
missing = have - set(main.GAME_MODULES)
assert not missing, f"modul belum dimuat di awal: {missing}"
loaded = [m for m in main.GAME_MODULES if m in sys.modules]
print("preload ok:", len(loaded), "modul")
