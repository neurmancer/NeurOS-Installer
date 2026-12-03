"""Apply the application choices to the offline, copied live filesystem."""
from pathlib import Path
import subprocess
import libcalamares

OPTIONAL_APPS = frozenset(("firefox", "dolphin"))


def pretty_name():
    return "Applying application choices"


def run():
    try:
        result = _run()
    except (OSError, subprocess.SubprocessError):
        result = ("Application setup failed", "Could not apply application choices to the target.")
    if result is not None:
        return (result[0], result[1] + " Disk changes are not automatically undone.")
    return None

def _run():
    root = Path(libcalamares.globalstorage.value("rootMountPoint") or "/").resolve()
    if root == Path("/") or not (root / "etc/os-release").is_file():
        return ("Invalid target", "A mounted target system is required.")
    selection = {"firefox": libcalamares.globalstorage.value("neurosAppFirefox"),
                 "dolphin": libcalamares.globalstorage.value("neurosAppDolphin")}
    if any(type(value) is not bool for value in selection.values()):
        return ("Invalid application selection", "Package selection data is invalid.")
    selected = {name for name, enabled in selection.items() if enabled}
    # Verify the image really contains every offered package. Otherwise a checked
    # option could silently result in a missing application after installation.
    for name in sorted(OPTIONAL_APPS):
        result = subprocess.run(["pacman", "--root", str(root), "-Q", name],
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        if result.returncode:
            return ("Application unavailable", f"{name} is missing from the installation image.")
    remove = sorted(OPTIONAL_APPS - selected)
    if remove:
        result = subprocess.run(["pacman", "--root", str(root), "-R", "--noconfirm", *remove],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if result.returncode:
            return ("Could not apply application choices", result.stdout[-4000:])
    return None
