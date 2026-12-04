"""Resep lokal: pygame 2.6.1 (resep bawaan python-for-android masih pygame 2.1.0, yang file C-nya tidak bisa
dikompilasi dengan Python 3.14). pygame 2.6.1 tidak membawa file C hasil Cython, jadi dibuat dulu di sini
memakai Cython 3 dari venv terpisah (~/cy3), sebelum langkah build biasa."""
import os

import sh
from pythonforandroid.logger import shprint
from pythonforandroid.recipes.pygame import Pygame2Recipe
from pythonforandroid.toolchain import current_directory


class Pygame261Recipe(Pygame2Recipe):
    version = "2.6.1"
    url = "https://github.com/pygame/pygame/archive/{version}.tar.gz"

    def prebuild_arch(self, arch):
        with current_directory(self.get_build_dir(arch.arch)):
            if not os.path.exists(os.path.join("src_c", "_sdl2", "sdl2.c")):
                # Cython >= 3.1 melarang mengisi __dict__ manual (sudah dibuat otomatis)
                sp = os.path.join("src_c", "cython", "pygame", "_sprite.pyx")
                src = open(sp, encoding="utf-8").read()
                open(sp, "w", encoding="utf-8").write(src.replace("self.__dict__ = {}", "pass"))
                cy3 = sh.Command(os.path.expanduser("~/cy3/bin/python"))
                shprint(cy3, "setup.py", "cython_only")
        super().prebuild_arch(arch)
        # Template Setup.Android.SDL2.in bawaan pygame sudah usang: modul 'surface' tidak menyertakan
        # simd_blitters_sse2.c / simd_blitters_avx2.c, padahal alphablit.c 2.6.1 memanggil fungsinya.
        # Akibatnya surface.so gagal dimuat di HP ("cannot locate symbol alphablit_alpha_sse2_...")
        # dan modul display tidak tersedia -> force close. Samakan dengan Setup.SDL2.in resmi.
        with current_directory(self.get_build_dir(arch.arch)):
            isi = open("Setup").read()
            lama = "surface src_c/surface.c"
            baru = "surface src_c/simd_blitters_sse2.c src_c/simd_blitters_avx2.c src_c/surface.c"
            if "simd_blitters_sse2.c" not in isi:
                assert lama in isi, "baris surface di Setup tidak ditemukan"
                open("Setup", "w").write(isi.replace(lama, baru))


recipe = Pygame261Recipe()
