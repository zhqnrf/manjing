"""Resep lokal SDL2: selalu dikompilasi dengan optimasi (NDK_DEBUG=0).

Resep bawaan python-for-android memakai NDK_DEBUG=1 untuk APK debug, sehingga libSDL2, SDL2_image,
SDL2_mixer, dan SDL2_ttf dikompilasi -O0. Di tablet, blit transparan jadi ~270 ms (PC 0,6 ms), render teks
dan upload frame ke GPU (~300 ms) ikut sangat lambat -> game 1-2 fps. Kode pygame sendiri tetap -O2."""
from os.path import join

import sh
from pythonforandroid.recipes.sdl2 import LibSDL2Recipe
from pythonforandroid.toolchain import current_directory, shprint


class LibSDL2Cepat(LibSDL2Recipe):
    def build_arch(self, arch):
        env = self.get_recipe_env(arch)
        with current_directory(self.get_jni_dir()):
            shprint(sh.Command(join(self.ctx.ndk_dir, "ndk-build")), "V=1", "NDK_DEBUG=0", "APP_OPTIM=release",
                    _env=env)


recipe = LibSDL2Cepat()
