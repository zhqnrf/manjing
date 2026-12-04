[app]
title = Manjing
package.name = manjing
package.domain = io.github.zhqnrf
source.dir = .
source.include_exts = py,png,wav,ttf,otf,json,txt,bin
source.exclude_dirs = bin, .buildozer, __pycache__, recipes
version = 3.23.5
requirements = python3,pygame,certifi
orientation = landscape
fullscreen = 1
icon.filename = %(source.dir)s/assets/icon.png
presplash.filename = %(source.dir)s/assets/presplash.png
android.presplash_color = #1f1726
android.permissions = INTERNET, ACCESS_NETWORK_STATE, ACCESS_WIFI_STATE, CHANGE_WIFI_MULTICAST_STATE, READ_EXTERNAL_STORAGE, WRITE_EXTERNAL_STORAGE
android.api = 34
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.allow_backup = True
p4a.bootstrap = sdl2
p4a.local_recipes = ./recipes

[buildozer]
log_level = 2
warn_on_root = 1
