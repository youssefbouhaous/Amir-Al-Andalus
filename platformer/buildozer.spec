[app]
# Android build of the game (see "Android" in README.md).
# Build on Linux:  buildozer android debug   -> bin/*.apk
# On GitHub: the "Android APK" workflow builds it (.github/workflows/android.yml).

title = Amir Al-Andalus
package.name = amiralandalus
package.domain = io.github.youssefbouhaous

source.dir = .
source.include_exts = py,png,ttf,tmx,tsx,txt
source.exclude_dirs = tests, tools, android, bin, .buildozer, .venv, __pycache__

version = 1.1

# Same versions as requirements.txt where python-for-android allows:
# pygame 2.6.1 comes from android/recipes/pygame; numpy uses the p4a recipe.
requirements = python3,pygame,numpy,pytmx==3.32

icon.filename = %(source.dir)s/android/icon.png
presplash.filename = %(source.dir)s/android/icon.png
android.presplash_color = #341E32

orientation = landscape, landscape-reverse
fullscreen = 1

android.api = 33
# Android 5.0 and up, so older phones such as the Galaxy J5 (2015, Android 5.1 or 6.0) run it.
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True
# x86_64: Chromebooks, and the emulator the build tests the APK on.
android.archs = arm64-v8a, armeabi-v7a, x86_64
android.allow_backup = True
# Keep the screen on while playing.
android.wakelock = True

p4a.bootstrap = sdl2
# The release whose Python (3.11) pygame 2.6.1's generated C code compiles with.
p4a.branch = v2024.01.21
p4a.local_recipes = ./android/recipes

[buildozer]
log_level = 2
warn_on_root = 1
