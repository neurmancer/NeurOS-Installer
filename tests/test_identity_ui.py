import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(importlib.util.find_spec("PySide6"), "PySide6 is required")
class IdentityUiTest(unittest.TestCase):
    def test_fields_update_backend_config(self):
        runner = '''
import sys
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
app = QGuiApplication(sys.argv)
engine = QQmlApplicationEngine()
engine.load(sys.argv[1])
if not engine.rootObjects(): sys.exit(2)
engine.rootObjects()[0].passed.connect(lambda: print("Identity fields update Calamares config", flush=True))
sys.exit(app.exec())
'''
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            shutil.copy2(ROOT / "src/branding/NeurOS/Identity.qml", directory)
            shutil.copy2(ROOT / "tests/identity_check.qml", directory / "check.qml")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_CONTROLS_STYLE="Basic")
            result = subprocess.run([sys.executable, "-c", runner, str(directory / "check.qml")],
                                    env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Identity fields update Calamares config", result.stdout + result.stderr)
