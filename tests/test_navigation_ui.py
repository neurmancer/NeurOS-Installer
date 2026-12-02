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
class NavigationUiTest(unittest.TestCase):
    def test_forwards_navigation_and_respects_execution_state(self):
        runner = '''
import sys
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
app = QGuiApplication(sys.argv)
engine = QQmlApplicationEngine()
engine.addImportPath(sys.argv[2])
engine.load(sys.argv[1])
if not engine.rootObjects(): sys.exit(2)
engine.rootObjects()[0].passed.connect(lambda: print("navigation passed", flush=True))
sys.exit(app.exec())
'''
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            module = directory / "io/calamares/ui"
            module.mkdir(parents=True)
            (module / "qmldir").write_text("module io.calamares.ui\nsingleton ViewManager 1.0 ViewManager.qml\n")
            (module / "ViewManager.qml").write_text('''
pragma Singleton
import QtQuick
QtObject {
    property bool backEnabled: false
    property bool nextEnabled: false
    property bool quitEnabled: true
    property bool quitVisible: true
    property bool backAndNextVisible: true
    property string backLabel: "Back"
    property string nextLabel: "Next"
    property string quitLabel: "Cancel"
    property int backCalls: 0
    property int nextCalls: 0
    property int quitCalls: 0
    function back() { backCalls++ }
    function next() { nextCalls++ }
    function quit() { quitCalls++ }
}
''')
            shutil.copy2(ROOT / "src/branding/NeurOS/calamares-navigation.qml",
                         directory / "CalamaresNavigation.qml")
            shutil.copy2(ROOT / "tests/navigation_check.qml", directory / "check.qml")
            env = dict(os.environ, QT_QPA_PLATFORM="offscreen", QT_QUICK_CONTROLS_STYLE="Basic")
            result = subprocess.run([sys.executable, "-c", runner, str(directory / "check.qml"), str(directory)],
                                    env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("navigation passed", result.stdout)
