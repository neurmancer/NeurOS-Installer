import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(importlib.util.find_spec('PySide6'), 'PySide6 is required')
class CoordinatesUiTest(unittest.TestCase):
    def test_delayed_location_and_selection(self):
        runner = '''
import sys
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
app = QGuiApplication(sys.argv)
engine = QQmlApplicationEngine()
engine.warnings.connect(lambda errors: print("\\n".join(e.toString() for e in errors), file=sys.stderr))
engine.load(sys.argv[1])
if not engine.rootObjects(): sys.exit(2)
sys.exit(app.exec())
'''
        with tempfile.TemporaryDirectory() as temp:
            temp = Path(temp)
            for name in ('Coordinates.qml', 'DeckSelect.qml'):
                shutil.copy2(ROOT / 'src/branding/NeurOS' / name, temp / name)
            shutil.copy2(ROOT / 'tests/coordinates_check.qml', temp / 'check.qml')
            env = dict(os.environ, QT_QPA_PLATFORM='offscreen', QT_QUICK_CONTROLS_STYLE='Basic')
            result = subprocess.run([sys.executable, '-c', runner, str(temp / 'check.qml')],
                                    env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
