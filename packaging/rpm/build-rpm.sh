#!/usr/bin/env bash
# Builds the .rpm packages (x86_64 and aarch64) without fpm. Requires: node/npm, rpmbuild.
# Usage: packaging/rpm/build-rpm.sh   (from any directory)
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT"
VERSION=$(node -p "require('./package.json').version")
node scripts/build-html.mjs
mkdir -p release
for pair in x64:x86_64 arm64:aarch64; do
  EB=${pair%%:*}; RPMARCH=${pair##*:}
  npx electron-builder --linux dir --"$EB" --publish never
  UNPACKED=release/linux-unpacked
  [[ $EB == arm64 ]] && UNPACKED=release/linux-arm64-unpacked
  TOP=$(mktemp -d)
  rpmbuild -bb packaging/rpm/gt1000-editor.spec \
    --target "$RPMARCH" \
    --define "_topdir $TOP" \
    --define "app_version $VERSION" \
    --define "unpacked $ROOT/$UNPACKED" \
    --define "srcroot $ROOT"
  find "$TOP/RPMS" -name '*.rpm' -exec cp {} release/ \;
  rm -rf "$TOP"
done
ls -la release/*.rpm
