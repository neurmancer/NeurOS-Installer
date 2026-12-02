from pathlib import Path
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("c++") and shutil.which("pkg-config") and
                     Path("/usr/include/libcalamares/GlobalStorage.h").is_file(),
                     "Calamares and Qt development files are required")
class CalamaresStorageTest(unittest.TestCase):
    def test_qml_choices_are_real_boolean_variants(self):
        flags = subprocess.run(["pkg-config", "--cflags", "--libs", "Qt6Core", "Qt6Qml", "Qt6Quick"],
                               text=True, capture_output=True, check=True).stdout.split()
        with tempfile.TemporaryDirectory() as directory:
            binary = str(Path(directory) / "storage-check")
            build = subprocess.run(["c++", "-fPIC", "-pie", str(ROOT / "tests/calamares_storage_check.cpp"),
                                    *flags, "-lcalamares", "-o", binary], text=True, capture_output=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_CONTROLS_STYLE="Basic")
            result = subprocess.run([binary, str(ROOT / "src/branding/NeurOS/summaryq.qml")],
                                    text=True, capture_output=True, timeout=10, env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
