# Backend contract

Calamares 3.4.2 owns the executable install plan. The preview JSON schema remains
non-executable and carries no passwords. Calamares welcomeq, localeq, keyboardq
and usersq modules load NeurOS-branded QML views in this checkout. Calamares owns
account validation, passwords and partition operations. Module loading and the
complete flow still require validation in the current live image.
No preview value is interpolated into a shell command.

Custom jobs read only these GlobalStorage fields:

| Key | Producer | Consumer |
| --- | --- | --- |
| rootMountPoint | mount | neurosapps, neuroscleanup, neurosboot |
| neurosAppFirefox, neurosAppDolphin | AppLoadout QML | neurospreflight, neurosapps, final review |

The built-in partition module supplies `partitions` to mount/fstab. Users and
locale/keyboard consume their own built-in storage contract. NeurOS does not
copy account passwords into files, environment variables or argv; Calamares
handles credential application within its users job. Do not run with debug
logging when entering real credentials.

The identity page uses the preview's visual style through Calamares `usersq`.
Its fields update Calamares's own account configuration, which owns validation,
credential handling and account creation. It does not consume the standalone
preview's plan. This integration has only been checked offscreen; a real
installation and account login still need a disposable-VM test.

The `localeq`, `keyboardq`, `usersq` and `partition` view modules in the show
sequence must be the same instances used in the exec sequence. Their jobs read
their own configuration; executing the separate widget versions discards those
choices. The December 1 `0.1.0-10` image predates this correction and must not
be used to validate installation. The final review uses Calamares's summary
model for partition operations and reads selected non-secret account, locale and
optional-app values from GlobalStorage. It never reads the stored password.

The installer launcher selects Qt Quick Controls Basic and the Fusion widget
style before starting Calamares. This prevents a desktop widget theme such as
Kvantum from being mistaken for a QML Controls style.

The preflight job compares all whole disks against the launch-time snapshot
(path, major/minor, size, model, serial, WWN, read-only flag). It aborts when
storage changes, either inventory is malformed or unreadable, no writable disk
is present, or Calamares does not provide a recognized automatic partition
choice with no swap. It does not inspect the planned partition list before the
partition jobs, and it cannot eliminate hot-unplug races after the check. Review
the actual Calamares summary and confirmation before installation.

The optional-app QML page stores each choice as a boolean in GlobalStorage.
Preflight rejects missing or non-boolean choices before partition jobs, and the
optional-app job validates them again before removing unchecked packages. This
data contract is specific to the new QML page and is not interchangeable with
the older netinstall page. The final review defers GlobalStorage reads after
its change signal because Calamares emits that signal while holding its mutex.
The boot job checks the root and ESP filesystem types
and selects the installed kernel whose package-base marker is `linux-neuros`.
The cleanup, application and boot jobs report filesystem or command failures
to Calamares and explicitly state that disk changes are not automatically undone.
These messages do not imply rollback or successful recovery.

Initial scope: offline UEFI, Secure Boot off, ext4, unencrypted FAT32 ESP at
/boot. Full encryption, Btrfs and online selection need separate implementation
and boot tests. The QML prototype is not a substitute for the Calamares views.
