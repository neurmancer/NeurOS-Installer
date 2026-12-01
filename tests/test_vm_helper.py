from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class VmHelperTests(unittest.TestCase):
    def test_install_falls_back_when_cached_graphics_modules_are_incompatible(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scripts = root / 'NeurOS-Installer/scripts'
            scripts.mkdir(parents=True)
            helper = scripts / 'run-install-vm.sh'
            shutil.copy(ROOT / 'scripts/run-install-vm.sh', helper)
            (root / 'NeurOS-ISO/build/qemu-modules/usr/lib/qemu').mkdir(parents=True)
            state = root / 'state'
            state.mkdir()
            (state / 'disk.qcow2').touch()
            (state / 'OVMF_VARS.fd').touch()
            iso = root / 'test.iso'
            iso.touch()
            bindir = root / 'bin'
            bindir.mkdir()
            output = root / 'qemu.json'
            qemu = bindir / 'qemu-system-x86_64'
            qemu.write_text('''#!/usr/bin/python3
import json, os, sys
if sys.argv[1:] == ['-device', 'help']:
    if 'QEMU_MODULE_DIR' in os.environ:
        sys.exit(1)
    print('name "VGA"')
else:
    with open(os.environ['TEST_OUTPUT'], 'w') as stream:
        json.dump({'args': sys.argv[1:], 'module_dir': os.environ.get('QEMU_MODULE_DIR')}, stream)
''')
            qemu.chmod(0o755)
            env = dict(os.environ, PATH=f'{bindir}:{os.environ["PATH"]}', TEST_OUTPUT=str(output))
            env.pop('QEMU_MODULE_DIR', None)
            result = subprocess.run(['bash', str(helper), 'install', str(state), str(iso)],
                                    env=env, capture_output=True, text=True, timeout=15, check=True)
            call = json.loads(output.read_text())
            self.assertIn('Ignoring incompatible cached QEMU graphics modules.', result.stderr)
            self.assertIsNone(call['module_dir'])
            self.assertIn('-vga', call['args'])
            self.assertEqual(call['args'][call['args'].index('-vga') + 1], 'std')

    @unittest.skipUnless(shutil.which("qemu-img") and Path("/usr/share/edk2/x64/OVMF_VARS.4m.fd").is_file(),
                         "qemu-img and OVMF variables are required")
    def test_create_makes_disk_and_firmware_without_launching_vm(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            iso = root / "test.iso"
            iso.touch()
            state = root / "state"
            result = subprocess.run(["bash", str(ROOT / "scripts/run-install-vm.sh"),
                                     "create", str(state), str(iso)],
                                    capture_output=True, text=True, timeout=15, check=True)
            self.assertTrue((state / "disk.qcow2").is_file())
            self.assertTrue((state / "OVMF_VARS.fd").is_file())
            self.assertNotIn("Using QEMU display device", result.stdout)
            self.assertFalse((state / "serial.log").exists())


if __name__ == "__main__":
    unittest.main()
