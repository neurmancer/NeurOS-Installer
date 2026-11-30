from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class VmHelperTests(unittest.TestCase):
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
