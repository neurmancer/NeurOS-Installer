# Backend contract

Calamares 3.4.2 owns the executable install plan. The preview JSON schema remains
non-executable and carries no passwords. Calamares localeq and keyboardq QML modules provide locale and keyboard selection;
their NeurOS-branded views are configured in this checkout. Calamares also owns
account validation, passwords and partition operations. Module loading and the
complete flow still require validation in the current live image.
No preview value is interpolated into a shell command.

Custom jobs read only these GlobalStorage fields:

| Key | Producer | Consumer |
| --- | --- | --- |
| rootMountPoint | mount | neurosapps, neuroscleanup, neurosboot |
| packageOperations | netinstall | neurosapps |

The built-in partition module supplies `partitions` to mount/fstab. Users and
locale/keyboard consume their own built-in storage contract. NeurOS does not
copy account passwords into files, environment variables or argv; Calamares
handles credential application within its users job. Do not run with debug
logging when entering real credentials.

The installer launcher selects Qt Quick Controls Basic and the Fusion widget
style before starting Calamares. This prevents a desktop widget theme such as
Kvantum from being mistaken for a QML Controls style.

The preflight job compares all whole disks against the launch-time snapshot
(path, major/minor, size, model, serial, WWN, read-only flag). It aborts when
storage changes. This narrows, but cannot eliminate, hot-unplug races after the
check. Review the actual Calamares summary and confirmation before installation.

The optional-app job interprets Calamares `packageOperations` and removes
unchecked preinstalled packages; malformed selection structures fail before
any package command runs. The boot job checks the root and ESP filesystem types
and selects the installed kernel whose package-base marker is `linux-neuros`.

Initial scope: offline UEFI, Secure Boot off, ext4, unencrypted FAT32 ESP at
/boot. Full encryption, Btrfs and online selection need separate implementation
and boot tests. The QML prototype is not a substitute for the Calamares views.
