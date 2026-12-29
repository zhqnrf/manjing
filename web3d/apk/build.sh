#!/bin/bash
# Bungkus dist/Manjing3D.html jadi dist/Manjing3D.apk (jalankan di WSL, setelah node build.mjs)
set -e
A="$(cd "$(dirname "$0")" && pwd)"; W="$A/.."; S=~/.buildozer/android/platform/android-sdk; B=$S/build-tools/37.0.0; J=$S/platforms/android-34/android.jar
K=$(mktemp -d); trap 'rm -rf "$K"' EXIT
mkdir -p $K/res/drawable $K/assets $K/kelas; cp -r "$A/res/values" $K/res/; cp "$W/../assets/icon.png" $K/res/drawable/icon.png; cp "$W/dist/Manjing3D.html" $K/assets/
$B/aapt2 compile --dir $K/res -o $K/res.zip
$B/aapt2 link -o $K/a.apk -I $J --manifest "$A/AndroidManifest.xml" -A $K/assets $K/res.zip
javac -source 8 -target 8 -Xlint:-options -bootclasspath $J -classpath $J -d $K/kelas "$A"/java/io/github/zhqnrf/manjing3d/*.java
$B/d8 --min-api 24 --lib $J --output $K $(find $K/kelas -name '*.class'); (cd $K && zip -q a.apk classes.dex)
$B/zipalign -f 4 $K/a.apk $K/b.apk; $B/apksigner sign --ks ~/.android/debug.keystore --ks-pass pass:android --out $K/c.apk $K/b.apk; $B/apksigner verify $K/c.apk
cp $K/c.apk "$W/dist/Manjing3D.apk"; $B/aapt2 dump badging "$W/dist/Manjing3D.apk" | head -4; ls -la "$W/dist"; echo BERHASIL
