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
class AppLoadoutUiTest(unittest.TestCase):
    def test_selection_persists_and_invalid_state_fails_closed(self):
        runner = '''
import sys
from PySide6.QtCore import QObject, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
class TestData(QObject):
    def __init__(self):
        super().__init__()
        self.data = {}
    @Slot(str, result=bool)
    def contains(self, key): return key in self.data
    @Slot(str, result="QVariant")
    def value(self, key): return self.data.get(key)
    @Slot(str, "QVariant")
    def insert(self, key, value): self.data[key] = value
app = QGuiApplication(sys.argv)
engine = QQmlApplicationEngine()
data = TestData()
engine.rootContext().setContextProperty("testData", data)
engine.addImportPath(sys.argv[2])
engine.load(sys.argv[1])
if not engine.rootObjects(): sys.exit(2)
engine.rootObjects()[0].passed.connect(lambda: print("app loadout passed", flush=True))
engine.rootObjects()[0].failed.connect(lambda message: print("FAIL: " + message, flush=True))
sys.exit(app.exec())
'''
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            module = directory / "io/calamares/core"
            module.mkdir(parents=True)
            (module / "qmldir").write_text("module io.calamares.core\nsingleton Global 1.0 Global.qml\n")
            (module / "Global.qml").write_text('''
pragma Singleton
import QtQuick
QtObject {
    function contains(key) { return testData.contains(key) }
    function value(key) { return testData.value(key) }
    function insert(key, value) { testData.insert(key, value) }
}
''')
            shutil.copy2(ROOT / "src/branding/NeurOS/AppLoadout.qml", directory)
            shutil.copy2(ROOT / "tests/app_loadout_check.qml", directory / "check.qml")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_CONTROLS_STYLE="Basic")
            try:
                result = subprocess.run([sys.executable, "-c", runner, str(directory / "check.qml"), str(directory)],
                                        env=env, capture_output=True, text=True, timeout=10)
            except subprocess.TimeoutExpired as error:
                self.fail(f"QML test timed out: {error.stderr!r} {error.stdout!r}")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("app loadout passed", result.stdout, result.stdout + result.stderr)
