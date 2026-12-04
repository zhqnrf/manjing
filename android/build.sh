# build APK debug; hasil disalin ke D:\Games\SimulatorWNI\android\bin
set -e
bash /mnt/d/Games/SimulatorWNI/android/sinkron.sh
# versi APK = APP_VERSION game (dipakai fitur update)
VER=$(grep -oP '^APP_VERSION = "\K[0-9.]+' /mnt/d/Games/SimulatorWNI/game/updater.py)
sed -i "s/^version = .*/version = $VER/" ~/manjing-apk/buildozer.spec
echo "versi APK: $VER"
export PYTHON_CPU_COUNT=4   # batasi kompilasi paralel (RAM WSL kecil)
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
source "$HOME/bz/bin/activate"
cd ~/manjing-apk
yes | buildozer -v android debug 2>&1 | tee ~/manjing-build.log | grep -E "^\[INFO\]|Error|error:|BUILD|APK" | tail -60
mkdir -p /mnt/d/Games/SimulatorWNI/android/bin
APK=$(ls -t bin/*.apk 2>/dev/null | head -1)
if [ -n "$APK" ]; then cp -v "$APK" /mnt/d/Games/SimulatorWNI/android/bin/Manjing.apk; else echo "APK BELUM ADA"; fi
