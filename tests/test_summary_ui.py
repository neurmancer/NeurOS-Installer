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
class SummaryUiTest(unittest.TestCase):
    def test_shows_disk_operations_and_account_summary(self):
        runner = '''
import sys
from PySide6.QtCore import QObject, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
class TestData(QObject):
    def __init__(self):
        super().__init__()
        self.selection = {"firefox": True, "dolphin": False}
    @Slot(str, result="QVariant")
    def value(self, key):
        return {"username": "neuro", "hostname": "node", "locale": "en_US",
                "locationRegion": "Europe", "locationZone": "Istanbul",
                "keyboardLayout": "us", "neurosAppFirefox": self.selection["firefox"],
                "neurosAppDolphin": self.selection["dolphin"]}.get(key)
    @Slot(bool, bool)
    def setSelection(self, firefox, dolphin):
        self.selection = {"firefox": firefox, "dolphin": dolphin}
app = QGuiApplication(sys.argv)
engine = QQmlApplicationEngine()
data = TestData()
engine.rootContext().setContextProperty("testData", data)
engine.addImportPath(sys.argv[2])
engine.load(sys.argv[1])
if not engine.rootObjects(): sys.exit(2)
engine.rootObjects()[0].passed.connect(lambda: print("summary passed", flush=True))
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
    signal changed()
    function value(key) { return testData.value(key) }
    function setSelection(firefox, dolphin) { testData.setSelection(firefox, dolphin); changed() }
}
''')
            shutil.copy2(ROOT / "src/branding/NeurOS/summaryq.qml", directory / "Summary.qml")
            shutil.copy2(ROOT / "tests/summary_check.qml", directory / "check.qml")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_CONTROLS_STYLE="Basic")
            result = subprocess.run([sys.executable, "-c", runner, str(directory / "check.qml"), str(directory)],
                                    env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("summary passed", result.stdout)
