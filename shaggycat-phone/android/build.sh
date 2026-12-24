#!/bin/bash
# android/build.sh new|3d [abi...]   builds one of the two phone games as an app (Android 4.0 and later)
# the Android 14 framework to compile against comes from Maven Central (see stardrifter/phone/android/build.sh); the key stays out of git
# needs docker (the NDK is taken from the dockcross image) and Ubuntu's aapt, zipalign, dalvik-exchange, apksigner, openjdk-21-jdk-headless
set -e
cd "$(dirname "$0")/.."; R=$PWD; G=$1; shift; ABIS=${*:-armeabi-v7a arm64-v8a}; B=$R/build/apk-$G; IMG=mirror.gcr.io/dockcross/android-arm:latest
JAR=${ANDROID_JAR:-$R/../stardrifter/phone/android/android-all-14-robolectric-10818077.jar}; mkdir -p "$B"/classes; V=${V:-1} MIN=14 GL=0x00020000
if [ "$G" = helper ]; then      # the little app that checks the copies of the games and says why a phone refuses one
  javac -nowarn --release 8 -cp "$JAR" -d "$B/classes" $(find android/helper/src -name '*.java') 2>&1 | grep -v "^Picked up\|^warning\|^[0-9]* warning\|^Note" || true; dalvik-exchange --dex --min-sdk-version=14 --output="$B/classes.dex" "$B/classes"
  aapt package -f -M android/helper/AndroidManifest.xml -S android/res-new -I "$JAR" -0 arsc -F "$B/raw.apk"; (cd "$B" && aapt add raw.apk classes.dex > /dev/null); zipalign -f 4 "$B/raw.apk" "$B/aligned.apk"; mkdir -p roms
  apksigner sign --ks "${KEYSTORE:-$R/android/shaggy.keystore}" --ks-pass "pass:${KEYPASS:-android}" --min-sdk-version 14 --v1-signing-enabled true --v2-signing-enabled true --out roms/shaggy-helper.apk "$B/aligned.apk"; rm -f roms/*.idsig; ls -la roms/shaggy-helper.apk; exit; fi
case $G in new) NAME="New Shaggy Cat" ID=shaggy.cat.newshaggy OUT=newshaggycat-s3;; 3d) NAME="Shaggy Cat 3D" ID=shaggy.cat.cat3d OUT=shaggycat3d-s3;; esac
for a in $ABIS; do
  case $a in armeabi-v7a) T=armv7a-linux-androideabi21; X="-mfpu=vfpv3-d16 -mfloat-abi=softfp -mthumb" L="-Wl,--no-rosegment -Wl,-z,norelro";; x86) T=i686-linux-android21; X="-mstackrealign" L="-Wl,--no-rosegment -Wl,-z,norelro";; arm64-v8a) T=aarch64-linux-android21; X=;; x86_64) T=x86_64-linux-android21; X=;; esac
  mkdir -p "$B/lib/$a"; [ "$G" = new ] && SRC="new/source/main.c ../shaggycat-ds/new/source/game.c new/gen/stages.c" INC="-Inew/gen -Inew/source -I../shaggycat-ds/new/source" || SRC="$(ls 3d/source/*.c 3d/gen/*.c)" INC="-I3d/gen -I3d/source"
  docker run --rm -u "$(id -u):$(id -g)" -v "$R/..:/w" -w /w/$(basename "$R") --entrypoint /usr/arm-linux-androideabi/bin/$T-clang $IMG -shared -fPIC -O2 -ffast-math -std=gnu11 -fcommon -w $X -fno-stack-protector -U_FORTIFY_SOURCE -D_FORTIFY_SOURCE=0 $DEFS -DVIEW=view_w -DMAPW=512 -include common/viewdecl.h -Icommon $INC \
    $SRC common/eng.c common/ui.c common/sound.c common/plat_android.c -o /w/$(basename "$R")/build/apk-$G/lib/$a/libgame.so -Wl,--hash-style=both $L -Wl,--pack-dyn-relocs=none -Wl,-soname,libgame.so -Wl,--no-undefined -Wl,--gc-sections -s -lGLESv2 -lEGL -landroid -llog -lm -lc
done
# only the libraries that were asked for go in
sed "s/@ID@/$ID/; s/@NAME@/$NAME/; s/@GL@/$GL/; s/@MIN@/$MIN/; s/@V@/$V/g" android/AndroidManifest.xml > "$B/AndroidManifest.xml"
javac -nowarn --release 8 -cp "$JAR" -d "$B/classes" $(find android/src -name '*.java') 2>&1 | grep -v "^Picked up\|^warning\|^[0-9]* warning\|^Note" || true
dalvik-exchange --dex --min-sdk-version=14 --output="$B/classes.dex" "$B/classes"
aapt package -f -M "$B/AndroidManifest.xml" -S android/res-$G -A $G/assets -I "$JAR" -0 arsc -0 ogg -0 png -F "$B/raw.apk"
(cd "$B" && aapt add raw.apk classes.dex $(for a in $ABIS; do echo lib/$a/libgame.so; done) > /dev/null)
zipalign -f 4 "$B/raw.apk" "$B/aligned.apk"; KEY=${KEYSTORE:-$R/android/shaggy.keystore}; mkdir -p roms
apksigner sign --ks "$KEY" --ks-pass "pass:${KEYPASS:-android}" --min-sdk-version $MIN --v1-signing-enabled true --v2-signing-enabled true --out roms/${NAMEOUT:-$OUT}.apk "$B/aligned.apk"; rm -f roms/*.idsig
apksigner verify --min-sdk-version $MIN roms/${NAMEOUT:-$OUT}.apk && ls -la roms/${NAMEOUT:-$OUT}.apk
