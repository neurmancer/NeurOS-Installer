import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("calamares") and Path("/usr/share/calamares/qml").is_dir(),
                     "Calamares and its QML modules are required")
class LocaleActivationTest(unittest.TestCase):
    def test_locale_page_does_not_wait_for_live_timedatectl(self):
        # Load the real localeq module as the first page. A slow timedatectl
        # stands in for an overloaded or stalled live-system service. This
        # display-only configuration contains no execution jobs or disk writes.
        with tempfile.TemporaryDirectory(prefix="neuros-locale-activation-") as name:
            root = Path(name)
            for directory in ("modules", "branding", "cache", "runtime", "bin"):
                (root / directory).mkdir()
            (root / "runtime").chmod(0o700)
            (root / "qml").symlink_to("/usr/share/calamares/qml")
            (root / "branding/NeurOS").symlink_to(ROOT / "src/branding/NeurOS")
            shutil.copy2(ROOT / "src/etc/calamares/modules/localeq.conf", root / "modules")
            (root / "settings.conf").write_text('''---
modules-search: [ local ]
branding: NeurOS
prompt-install: false
dont-chroot: false
sequence:
  - show: [ localeq ]
''')
            fake = root / "bin/timedatectl"
            fake.write_text('#!/bin/sh\n: > "$NEUROS_TIME_MARKER"\nexec sleep 30\n')
            fake.chmod(0o755)
            marker = root / "timedatectl-called"
            logfile = root / "calamares.log"
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_BACKEND="software",
                       QT_STYLE_OVERRIDE="Fusion", QT_QUICK_CONTROLS_STYLE="Basic",
                       DISPLAY="", WAYLAND_DISPLAY="", DBUS_SESSION_BUS_ADDRESS="unix:path=/nonexistent",
                       XDG_CACHE_HOME=str(root / "cache"), XDG_RUNTIME_DIR=str(root / "runtime"),
                       PATH=f'{root / "bin"}:{os.environ["PATH"]}', NEUROS_TIME_MARKER=str(marker))
            with logfile.open("w+") as output:
                process = subprocess.Popen(["calamares", "-d", "-c", str(root)], cwd=root, env=env,
                                           stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
                try:
                    deadline = time.monotonic() + 12
                    ready = False
                    text = ""
                    while time.monotonic() < deadline and process.poll() is None:
                        output.flush()
                        text = logfile.read_text(errors="replace")
                        if "Coordinates.qml\" QQmlComponent::Ready" in text:
                            ready = True
                            break
                        if marker.exists():
                            break
                        time.sleep(0.1)
                    self.assertTrue(ready, f"Coordinates did not load; timedatectl called={marker.exists()}\n{text}")
                    self.assertFalse(marker.exists(), "Live timezone adjustment blocked the page")
                finally:
                    if process.poll() is None:
                        os.killpg(process.pid, signal.SIGTERM)
                    process.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
