"""Install a direct NeurOS boot set on the mounted target ESP."""
from pathlib import Path
import subprocess
import uuid
import libcalamares

def pretty_name():
    return "Wiring the NeurOS boot sequence"

def run():
    try:
        result = _run()
    except (OSError, subprocess.SubprocessError):
        result = ("Boot setup failed", "Could not complete the target boot setup.")
    if result is not None:
        return (result[0], result[1] + " Disk changes are not automatically undone.")
    return None

def _run():
    root = Path(libcalamares.globalstorage.value("rootMountPoint") or "/").resolve()
    if root == Path("/") or not (root / "etc/fstab").is_file():
        return ("Invalid target", "A mounted target with fstab is required.")
    def call(*args):
        return subprocess.check_output(list(args), text=True).strip()
    if call("findmnt", "-n", "-o", "FSTYPE", "--mountpoint", str(root)) != "ext4":
        return ("Invalid root partition", "NeurOS requires an ext4 root filesystem.")
    esp = root / "boot"
    if call("findmnt", "-n", "-o", "FSTYPE", "--mountpoint", str(esp)) != "vfat":
        return ("Invalid boot partition", "NeurOS requires a FAT32 ESP mounted at /boot.")
    root_uuid = call("findmnt", "-n", "-o", "UUID", "--mountpoint", str(root))
    try:
        root_uuid = str(uuid.UUID(root_uuid))
    except ValueError:
        return ("Invalid root UUID", "Could not identify the target root filesystem.")
    def target(*args):
        subprocess.run(["chroot", str(root), *args], check=True)
    kernels = [kernel for kernel in (root / "usr/lib/modules").glob("*/vmlinuz")
               if (kernel.parent / "pkgbase").is_file()
               and (kernel.parent / "pkgbase").read_text().strip() == "linux-neuros"]
    if len(kernels) != 1:
        return ("Ambiguous kernel", "Exactly one installed NeurOS kernel is required for this development profile.")
    import shutil
    shutil.copyfile(kernels[0], esp / "vmlinuz-linux-neuros")
    (root / "etc/kernel").mkdir(exist_ok=True)
    (root / "etc/kernel/cmdline").write_text(f"root=UUID={root_uuid} rw rootfstype=ext4 quiet\n")
    target("mkinitcpio", "-p", "linux-neuros")
    target("bootctl", "--esp-path=/boot", "--no-variables", "install")
    loader = esp / "EFI/NeurOS"
    loader.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / "usr/lib/neuros-bootloader/neuros.efi", loader / "neuros.efi")
    target("/usr/lib/neuros-bootloader/neuros-update-linux", "/" + str(kernels[0].relative_to(root)),
           "/etc/kernel/cmdline", "/boot/initramfs-linux-neuros.img", "/boot/EFI/NeurOS")
    (esp / "loader/entries").mkdir(parents=True, exist_ok=True)
    (esp / "loader/entries/neuros.conf").write_text("title NeurOS\nefi /EFI/NeurOS/neuros.efi\n")
    (esp / "loader/loader.conf").write_text("default neuros.conf\ntimeout 3\n")
    return None
