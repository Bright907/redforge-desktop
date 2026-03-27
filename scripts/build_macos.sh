#!/usr/bin/env bash
set -euo pipefail

APP_NAME="RedForgeDesktop"
APP_BUNDLE="${APP_NAME}.app"
DIST_DIR="dist"
BUILD_DIR="build"
ARTIFACT_DIR="artifacts"
OS_NAME="$(uname -s)"

echo "==> Cleaning old artifacts"
rm -rf "${BUILD_DIR}" "${DIST_DIR}" "${ARTIFACT_DIR}"
mkdir -p "${ARTIFACT_DIR}"

echo "==> Building ${OS_NAME} app with PyInstaller"
python3 -m pip install --upgrade pip
python3 -m pip install pyinstaller
python3 -m PyInstaller --noconfirm --clean RedForgeDesktop.spec

if [[ "${OS_NAME}" == "Darwin" ]]; then
  if [[ ! -d "${DIST_DIR}/${APP_BUNDLE}" ]]; then
    echo "Build failed: ${DIST_DIR}/${APP_BUNDLE} not found"
    exit 1
  fi

  echo "==> Creating macOS zip artifact"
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
else
  if [[ ! -x "${DIST_DIR}/${APP_NAME}" ]]; then
    echo "Build failed: ${DIST_DIR}/${APP_NAME} executable not found"
    exit 1
  fi

  echo "==> Creating Linux download artifacts"
  tar -C "${DIST_DIR}" -czf "${ARTIFACT_DIR}/${APP_NAME}-linux.tar.gz" "${APP_NAME}"
  zip -j "${ARTIFACT_DIR}/${APP_NAME}-linux.zip" "${DIST_DIR}/${APP_NAME}" >/dev/null

  cat > "${ARTIFACT_DIR}/install-${APP_NAME}.sh" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
TARGET_DIR="${HOME}/.local/bin"
mkdir -p "${TARGET_DIR}"
install -m 755 RedForgeDesktop "${TARGET_DIR}/RedForgeDesktop"
echo "Installed RedForgeDesktop to ${TARGET_DIR}/RedForgeDesktop"
echo "Run it with: ${TARGET_DIR}/RedForgeDesktop"
EOF
  chmod +x "${ARTIFACT_DIR}/install-${APP_NAME}.sh"
fi

echo "==> Done. Artifacts are in ${ARTIFACT_DIR}/"
