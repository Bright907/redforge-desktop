#!/usr/bin/env bash
set -euo pipefail

APP_NAME="RedForgeDesktop"
APP_BUNDLE="${APP_NAME}.app"
DIST_DIR="dist"
BUILD_DIR="build"
ARTIFACT_DIR="artifacts"

echo "==> Cleaning old artifacts"
rm -rf "${BUILD_DIR}" "${DIST_DIR}" "${ARTIFACT_DIR}"
mkdir -p "${ARTIFACT_DIR}"

echo "==> Building macOS .app with PyInstaller"
python3 -m pip install --upgrade pip
python3 -m pip install pyinstaller
python3 -m PyInstaller --noconfirm --clean RedForgeDesktop.spec

if [[ ! -d "${DIST_DIR}/${APP_BUNDLE}" ]]; then
  echo "Build failed: ${DIST_DIR}/${APP_BUNDLE} not found"
  exit 1
fi

echo "==> Creating zip artifact"
ditto -c -k --sequesterRsrc --keepParent "${DIST_DIR}/${APP_BUNDLE}" "${ARTIFACT_DIR}/${APP_NAME}-macos.zip"

if command -v hdiutil >/dev/null 2>&1; then
  echo "==> Creating dmg installer"
  hdiutil create \
    -volname "${APP_NAME}" \
    -srcfolder "${DIST_DIR}/${APP_BUNDLE}" \
    -ov \
    -format UDZO \
    "${ARTIFACT_DIR}/${APP_NAME}-macos.dmg"
else
  echo "==> Skipping dmg creation (hdiutil unavailable on this machine)"
fi

echo "==> Done. Artifacts are in ${ARTIFACT_DIR}/"
