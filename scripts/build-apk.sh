#!/usr/bin/env bash
# ──────────────────────────────────────────────────────────────────
# build-apk.sh — Build The Winepress Android APK locally
#
# Prerequisites:
#   • Node.js 18+ and npm
#   • JDK 17+ (e.g., from Android Studio or Homebrew/SDKMAN)
#   • Android SDK with build-tools 34+ (install via Android Studio)
#
# Usage:
#   chmod +x scripts/build-apk.sh
#   ./scripts/build-apk.sh                    # builds debug APK
#   ./scripts/build-apk.sh --release          # builds release APK
#   CAPACITOR_SERVER_URL=https://myapp.com ./scripts/build-apk.sh
# ──────────────────────────────────────────────────────────────────

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

info()  { echo -e "${CYAN}ℹ ${NC}$*"; }
ok()    { echo -e "${GREEN}✓ ${NC}$*"; }
warn()  { echo -e "${YELLOW}⚠ ${NC}$*"; }
fail()  { echo -e "${RED}✗ ${NC}$*"; exit 1; }

# ── Check prerequisites ──────────────────────────────────────────
echo ""
echo -e "${CYAN}🍷 The Winepress — Android APK Builder${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

info "Checking prerequisites..."

command -v node >/dev/null 2>&1   || fail "Node.js not found. Install from https://nodejs.org"
command -v java >/dev/null 2>&1   || fail "Java/JDK not found. Install JDK 17+ (Android Studio includes this)"
command -v npm  >/dev/null 2>&1   || fail "npm not found. Install from https://nodejs.org"

NODE_VER=$(node --version)
JAVA_VER=$(java -version 2>&1 | head -1)
info "Node: $NODE_VER"
info "Java: $JAVA_VER"

# Check ANDROID_HOME
if [ -z "${ANDROID_HOME:-}" ] && [ -z "${ANDROID_SDK_ROOT:-}" ]; then
    # Try common locations
    for DIR in "$HOME/Library/Android/sdk" "$HOME/Android/Sdk" "$ANDROID_HOME" "/usr/local/android-sdk"; do
        if [ -d "$DIR" ]; then
            export ANDROID_HOME="$DIR"
            break
        fi
    done
    if [ -z "${ANDROID_HOME:-}" ]; then
        fail "Android SDK not found. Set ANDROID_HOME or install Android Studio from https://developer.android.com/studio"
    fi
fi
info "Android SDK: ${ANDROID_HOME:-${ANDROID_SDK_ROOT}}"

# ── Install npm dependencies ─────────────────────────────────────
info "Installing dependencies..."
npm ci --ignore-scripts 2>/dev/null || npm install --ignore-scripts

# ── Create www directory ────────────────────────────────────────
mkdir -p www
cp static/icons/icon-192.png www/ 2>/dev/null || true
cat > www/index.html << 'HTML'
<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Winepress</title></head>
<body><p>Loading...</p></body></html>
HTML

# ── Initialize Capacitor (if needed) ─────────────────────────────
if [ ! -d "android/app" ]; then
    info "Initializing Capacitor Android platform..."
    rm -rf android
    npx cap add android
else
    info "Capacitor android/ already exists, skipping init"
fi

info "Syncing Capacitor..."
npx cap sync android

# ── Copy icons ───────────────────────────────────────────────────
info "Copying app icons..."
ANDROID_RES="android/app/src/main/res"
if [ -f "static/icons/icon-192.png" ] && [ -d "$ANDROID_RES" ]; then
    for size in mdpi hdpi xhdpi xxhdpi xxxhdpi; do
        SRC="static/icons/icon-192.png"
        [ "$size" = "xxxhdpi" ] && SRC="static/icons/icon-512.png"
        cp "$SRC" "$ANDROID_RES/mipmap-${size}/ic_launcher.png" 2>/dev/null || true
        cp "$SRC" "$ANDROID_RES/mipmap-${size}/ic_launcher_round.png" 2>/dev/null || true
    done
    ok "Icons copied"
else
    warn "Could not copy icons (icon-192.png or android/res missing)"
fi

# ── Build APK ────────────────────────────────────────────────────
BUILD_TYPE="debug"
GRADLE_TASK="assembleDebug"

if [ "${1:-}" = "--release" ]; then
    BUILD_TYPE="release"
    GRADLE_TASK="assembleRelease"
    warn "Building RELEASE APK (unsigned — installable but not for Play Store)"
fi

echo ""
info "Building $BUILD_TYPE APK..."
cd android
./gradlew "$GRADLE_TASK" --no-daemon
cd "$PROJECT_ROOT"

# ── Collect APK ──────────────────────────────────────────────────
APK_PATH=$(find "android/app/build/outputs/apk/$BUILD_TYPE" -name "*.apk" 2>/dev/null | head -1)

if [ -z "$APK_PATH" ]; then
    fail "APK build failed — no APK found in android/app/build/outputs/apk/$BUILD_TYPE/"
fi

# Copy to project root for easy access
OUTPUT="TheWinepress-${BUILD_TYPE}.apk"
cp "$APK_PATH" "$OUTPUT"
APK_SIZE=$(ls -lh "$OUTPUT" | awk '{print $5}')

echo ""
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}✓ APK built successfully!${NC}"
echo ""
echo -e "  📦 ${CYAN}$OUTPUT${NC}  ($APK_SIZE)"
echo ""
echo -e "  To install on your phone:"
echo -e "  1. Transfer $OUTPUT to your Android device"
echo -e "  2. Open the file and allow 'Install from unknown sources'"
echo -e "  3. Tap Install"
echo ""
echo -e "  To build for sharing, use: ${CYAN}./scripts/build-apk.sh --release${NC}"
echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
