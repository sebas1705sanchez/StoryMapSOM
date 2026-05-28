[app]

title = StoryMap SOM
package.name = storymapsom
package.domain = org.computacionblanda

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,csv,txt
source.include_patterns = datasets/*,assets/*

version = 1.0.0

requirements = python3,kivy,numpy,pandas,scikit-learn,minisom,nltk,matplotlib,android

orientation = portrait
fullscreen = 0

# Permisos Android
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE

# API Android
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk = 33
android.archs = arm64-v8a, armeabi-v7a

# Icono y splash (opcional — agregar archivos en assets/)
# icon.filename = assets/icon.png
# presplash.filename = assets/presplash.png

[buildozer]

log_level = 2
warn_on_root = 1
