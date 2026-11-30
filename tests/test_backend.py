import importlib.util
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
storage = types.SimpleNamespace(value=lambda key: "/")
sys.modules["libcalamares"] = types.SimpleNamespace(globalstorage=storage)

def module(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src/modules" / name / "main.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

class BackendTests(unittest.TestCase):
    def test_host_root_is_rejected(self):
        for name in ("neuroscleanup", "neurosboot", "neurosapps"):
            with patch("subprocess.run") as run:
                self.assertEqual(module(name).run()[0], "Invalid target")
                run.assert_not_called()

    def test_live_cleanup_is_scoped_to_target(self):
        mod = module("neuroscleanup")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("etc/os-release", "etc/sudoers.d/10-neuros-live", "etc/sudoers.d/custom", "etc/mkinitcpio.d/linux-neuros.preset"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("fixture")
            with patch.object(storage, "value", return_value=directory), patch.object(mod.subprocess, "run", return_value=types.SimpleNamespace(returncode=0)) as run:
                self.assertIsNone(mod.run())
                self.assertFalse((root / "etc/sudoers.d/10-neuros-live").exists())
                self.assertTrue((root / "etc/sudoers.d/custom").exists())
                for call in run.call_args_list:
                    self.assertEqual(call.args[0][:2], ["chroot", directory])

    def test_disk_identity_ignores_order_but_detects_replacement(self):
        mod = module("neurospreflight")
        a = {"type":"disk", "path":"/dev/vda", "serial":"a", "size":100}
        b = {"type":"disk", "path":"/dev/vdb", "serial":"b", "size":100}
        self.assertEqual(mod.disks({"blockdevices":[a,b]}), mod.disks({"blockdevices":[b,a]}))
        replacement = dict(a, serial="replacement")
        self.assertNotEqual(mod.disks({"blockdevices":[a]}), mod.disks({"blockdevices":[replacement]}))

    def test_cleanup_stops_if_live_user_lookup_fails(self):
        mod = module("neuroscleanup")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "etc").mkdir()
            (root / "etc/os-release").touch()
            result = types.SimpleNamespace(returncode=1)
            with patch.object(storage, "value", return_value=directory), \
                 patch.object(mod.subprocess, "run", return_value=result) as run:
                self.assertEqual(mod.run()[0], "Live user check failed")
                self.assertEqual(len(run.call_args_list), 1)

    def test_application_selection_removes_only_unselected_packages(self):
        mod = module("neurosapps")
        for selection, removed in ((["firefox", "dolphin"], []),
                                   (["firefox"], ["dolphin"]),
                                   (["dolphin"], ["firefox"]),
                                   ([], ["dolphin", "firefox"])):
            with self.subTest(selection=selection), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "etc").mkdir()
                (root / "etc/os-release").touch()
                operations = [{"source": "netinstall", "install": selection}] if selection else None
                def value(key):
                    return directory if key == "rootMountPoint" else operations
                result = types.SimpleNamespace(returncode=0, stdout="", stderr="")
                with patch.object(storage, "value", side_effect=value), patch.object(mod.subprocess, "run", return_value=result) as run:
                    self.assertIsNone(mod.run())
                    removals = [call.args[0] for call in run.call_args_list if "-R" in call.args[0]]
                    self.assertEqual(removals, [["pacman", "--root", directory, "-R", "--noconfirm", *removed]] if removed else [])

    def test_invalid_application_selection_never_runs_pacman(self):
        mod = module("neurosapps")
        for operations in ("invalid", [None], [{"install": "firefox"}], [{"install": [None]}]):
            with self.subTest(operations=operations), tempfile.TemporaryDirectory() as directory:
                (Path(directory) / "etc").mkdir()
                (Path(directory) / "etc/os-release").touch()
                def value(key):
                    return directory if key == "rootMountPoint" else operations
                with patch.object(storage, "value", side_effect=value), patch.object(mod.subprocess, "run") as run:
                    self.assertEqual(mod.run()[0], "Invalid application selection")
                    run.assert_not_called()

    def test_application_selection_supports_rich_entries_and_reports_missing_package(self):
        mod = module("neurosapps")
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "etc").mkdir()
            (Path(directory) / "etc/os-release").touch()
            def value(key):
                return directory if key == "rootMountPoint" else [{"try_install": [{"package": "firefox"}]}]
            good = types.SimpleNamespace(returncode=0, stdout="", stderr="")
            bad = types.SimpleNamespace(returncode=1, stdout="", stderr="not installed")
            with patch.object(storage, "value", side_effect=value), patch.object(mod.subprocess, "run", side_effect=[good, bad]) as run:
                self.assertEqual(mod.run()[0], "Application unavailable")
                self.assertTrue(all("-R" not in call.args[0] for call in run.call_args_list))

    def test_boot_setup_selects_neuros_kernel_and_builds_target_boot_set(self):
        mod = module("neurosboot")
        root_uuid = "c22e2184-b073-487c-a76b-a625d03a56a5"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, contents in (("etc/fstab", "fixture"),
                                   ("usr/lib/modules/neuros/pkgbase", "linux-neuros\n"),
                                   ("usr/lib/modules/neuros/vmlinuz", "kernel"),
                                   ("usr/lib/modules/other/pkgbase", "linux\n"),
                                   ("usr/lib/modules/other/vmlinuz", "other"),
                                   ("usr/lib/neuros-bootloader/neuros.efi", "loader")):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(contents)
            (root / "boot").mkdir()
            with patch.object(storage, "value", return_value=directory), \
                 patch.object(mod.subprocess, "check_output", side_effect=["ext4\n", "vfat\n", root_uuid + "\n"]), \
                 patch.object(mod.subprocess, "run") as run:
                self.assertIsNone(mod.run())
            self.assertIn(root_uuid, (root / "etc/kernel/cmdline").read_text())
            self.assertEqual((root / "boot/vmlinuz-linux-neuros").read_text(), "kernel")
            self.assertIn("efi /EFI/NeurOS/neuros.efi", (root / "boot/loader/entries/neuros.conf").read_text())
            commands = [call.args[0] for call in run.call_args_list]
            self.assertEqual(commands[0], ["chroot", directory, "mkinitcpio", "-p", "linux-neuros"])
            self.assertEqual(commands[1], ["chroot", directory, "bootctl", "--esp-path=/boot", "--no-variables", "install"])
            self.assertEqual(commands[2][3], "/usr/lib/modules/neuros/vmlinuz")

    def test_boot_setup_rejects_wrong_root_before_writing(self):
        mod = module("neurosboot")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "etc").mkdir()
            (root / "etc/fstab").touch()
            with patch.object(storage, "value", return_value=directory), \
                 patch.object(mod.subprocess, "check_output", return_value="btrfs\n"), \
                 patch.object(mod.subprocess, "run") as run:
                self.assertEqual(mod.run()[0], "Invalid root partition")
                run.assert_not_called()

if __name__ == "__main__":
    unittest.main()
