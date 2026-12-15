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
echo "ok: $D"
