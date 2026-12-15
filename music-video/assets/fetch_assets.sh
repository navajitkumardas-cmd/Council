#!/usr/bin/env bash
# Download third-party asset bundles into vendor/ (git-ignored). Checksums are pinned.
# Needs network access to download.blender.org.
set -euo pipefail
cd "$(dirname "$0")"
D=vendor/human-base-meshes
F=human-base-meshes-bundle-v1.4.1.zip
SHA=811f43accbb31a88266d932f8f5563b2d13586fca0ba2693aad1f5fe582b3515
mkdir -p "$D"
if [ ! -f "$D/$F" ]; then
  curl -fL -o "$D/$F" "https://download.blender.org/demo/asset-bundles/human-base-meshes/$F"
fi
echo "$SHA  $D/$F" | sha256sum -c -
[ -d "$D/human-base-meshes-bundle-v1.4.1" ] || python3 -I -c "import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])" "$D/$F" "$D"

# Poly Haven (CC0, polyhaven.com/license): HDRI (night city light), road/wall textures. 1k files only.
PH=vendor/polyhaven
ph() {  # ph <rel path> <url> <sha256>
  mkdir -p "$PH/$(dirname "$1")"
  [ -f "$PH/$1" ] || curl -fL -o "$PH/$1" "$2"
  echo "$3  $PH/$1" | sha256sum -c -
}
ph asphalt_02/asphalt_02_diff_1k.jpg \
   https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/asphalt_02/asphalt_02_diff_1k.jpg \
   1aa5ce99f58a625c71d48cfc3e68b65ca85ccb00f39e045c0a928608a0ea25ed
ph brushed_concrete/brushed_concrete_diff_1k.jpg \
   https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/brushed_concrete/brushed_concrete_diff_1k.jpg \
   4054ed6eb65cd063356ffb4a88706b7d7b78c5435051c48bf0ee64290f04bc8c
ph shanghai_bund/shanghai_bund_1k.hdr \
   https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/shanghai_bund_1k.hdr \
   77276a6b67cbf09611efc46e55871eead34e1fc6fa107db412207b91cf74697e
echo "ok: $D, $PH"
