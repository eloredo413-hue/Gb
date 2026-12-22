#!/bin/sh
# Builds stardrifter.apk from phone/site with Ubuntu's own tools:
#   apt install aapt apksigner zipalign dalvik-exchange openjdk-21-jdk-headless
# Signs with KEYSTORE (default: a key made on the first run and kept out of git). Updates install over an older version only if they use the same key.
set -e
cd "$(dirname "$0")"
V=14-robolectric-10818077
JAR=${ANDROID_JAR:-android-all-$V.jar}          # the Android 14 framework, to compile against
[ -f "$JAR" ] || curl -fL -o "$JAR" https://repo1.maven.org/maven2/org/robolectric/android-all/$V/android-all-$V.jar
KEYSTORE=${KEYSTORE:-debug.keystore} PASS=${KEYPASS:-android}
B=build; rm -rf $B; mkdir -p $B/classes $B/assets
cp -r ../site $B/assets/site
javac -nowarn --release 8 -cp "$JAR" -d $B/classes $(find src -name '*.java') 2>&1 | grep -v "^Picked up\|^warning\|^[0-9]* warning" || true
dalvik-exchange --dex --min-sdk-version=24 --output=$B/classes.dex $B/classes
aapt package -f -M AndroidManifest.xml -S res -A $B/assets -I "$JAR" -0 arsc -0 mp3 -0 webp -0 woff2 -F $B/raw.apk
(cd $B && aapt add -k raw.apk classes.dex >/dev/null 2>&1 || aapt add raw.apk classes.dex >/dev/null)
zipalign -f -p 4 $B/raw.apk $B/aligned.apk
[ -f "$KEYSTORE" ] || keytool -genkeypair -keystore "$KEYSTORE" -storepass "$PASS" -keypass "$PASS" -alias game -keyalg RSA -keysize 2048 -validity 12000 -dname "CN=Stardrifter"
apksigner sign --ks "$KEYSTORE" --ks-pass "pass:$PASS" --out ../../roms/stardrifter.apk $B/aligned.apk
rm -f ../../roms/stardrifter.apk.idsig
apksigner verify --verbose ../../roms/stardrifter.apk | head -6
