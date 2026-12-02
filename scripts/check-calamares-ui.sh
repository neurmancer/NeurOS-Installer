#!/usr/bin/env bash
set -euo pipefail

# Only display pages are loaded; no installation jobs or disks are configured.
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
command -v calamares >/dev/null
command -v timeout >/dev/null
[[ -d /usr/share/calamares/qml ]] || { echo 'Calamares QML modules not found.' >&2; exit 1; }
scratch=$(mktemp -d "${TMPDIR:-/tmp}/neuros-calamares-ui.XXXXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
mkdir -p "$scratch/modules" "$scratch/branding" "$scratch/cache" "$scratch/runtime"
chmod 700 "$scratch/runtime"
ln -s /usr/share/calamares/qml "$scratch/qml"
ln -s "$root/src/branding/NeurOS" "$scratch/branding/NeurOS"
cp "$root"/src/etc/calamares/modules/{welcomeq,localeq,keyboardq,notesqml,usersq}.conf "$scratch/modules/"
cat > "$scratch/settings.conf" <<'EOF'
---
modules-search: [ local ]
branding: NeurOS
prompt-install: false
dont-chroot: false
oem-setup: false
disable-cancel: false
disable-cancel-during-exec: true
hide-back-and-next-during-exec: true
quit-at-end: false
sequence:
  - show: [ welcomeq, localeq, keyboardq, notesqml, usersq, summaryq ]
EOF

set +e
(
  cd "$scratch"
  QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software \
  QT_STYLE_OVERRIDE=Fusion QT_QUICK_CONTROLS_STYLE=Basic \
  DISPLAY= WAYLAND_DISPLAY= DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent \
  XDG_CACHE_HOME="$scratch/cache" XDG_RUNTIME_DIR="$scratch/runtime" \
  timeout 15s calamares -d -c "$scratch" > "$scratch/calamares.log" 2>&1
)
status=$?
set -e
if [[ -n ${NEUROS_UI_LOG:-} ]]; then cp "$scratch/calamares.log" "$NEUROS_UI_LOG"; fi
if [[ $status != 124 ]] || ! grep -q 'Welcome.qml.*QQmlComponent::Ready' "$scratch/calamares.log" \
    || ! grep -q 'Coordinates.qml.*QQmlComponent::Ready' "$scratch/calamares.log" \
    || ! grep -q 'InputDeck.qml.*QQmlComponent::Ready' "$scratch/calamares.log" \
    || ! grep -q 'Identity.qml.*QQmlComponent::Ready' "$scratch/calamares.log" \
    || ! grep -q 'AppLoadout.qml.*QQmlComponent::Ready' "$scratch/calamares.log" \
    || ! grep -q 'NeurOS/summaryq.qml.*QQmlComponent::Ready' "$scratch/calamares.log" \
    || ! grep -q 'NeurOS/calamares-sidebar.qml' "$scratch/calamares.log" \
    || ! grep -q 'NeurOS/calamares-navigation.qml' "$scratch/calamares.log" \
    || grep -Eq 'QML error:|ReferenceError:|TypeError:|QQuickWidget:.*error|\.qml:[0-9]+:[0-9]+:' "$scratch/calamares.log"; then
  cat "$scratch/calamares.log" >&2
  echo "Calamares UI loading check failed (exit $status)." >&2
  exit 1
fi
echo 'Calamares loaded the branded QML pages and navigation (offscreen).'
