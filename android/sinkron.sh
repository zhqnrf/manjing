# salin kode & aset terbaru dari D:\Games\SimulatorWNI ke folder build di Ubuntu
set -e
SRC=/mnt/d/Games/SimulatorWNI
DST=~/manjing-apk
mkdir -p "$DST/game" "$DST/assets"
cp "$SRC/android/main.py" "$SRC/android/buildozer.spec" "$DST/"
rm -rf "$DST/game"/*.py
cp "$SRC"/game/*.py "$DST/game/"
cp "$SRC"/assets/*.png "$SRC"/assets/*.wav "$SRC"/assets/*.bin "$DST/assets/"
rm -rf "$DST/assets/kenney" && cp -r "$SRC/assets/kenney" "$DST/assets/kenney"
rm -rf "$DST/recipes" && cp -r "$SRC/android/recipes" "$DST/recipes"
echo "sinkron: $(ls "$DST/game" | wc -l) file kode, aset $(du -sh "$DST/assets" | cut -f1)"
