# Installer validation and beta checklist

The standalone Qt/QML application is a design preview. Its exported plan is not
executed. The separate Calamares configuration owns the installation workflow;
it is development software until its complete path has been tested.

## Recorded evidence

- On December 2, the user reported that the installer worked in the VM but the
  installation could not be finished because emulation was too slow. A native
  isolated simulation used an extracted filesystem whose SHA-512 matched the
  `neuros-2026.12.02.3-x86_64.iso` filesystem. It ran the image's actual
  NeurOS Python jobs with simulated disk inventory, app choices and mount
  probes. Real pacman removed Dolphin and retained Firefox; real cleanup
  removed the live account and configuration and locked root. Real mkinitcpio,
  bootctl and neuros-update-linux produced the initramfs and boot files. The
  boot target was a directory, with ESP checks relaxed, not a FAT filesystem;
  sysfs reflected the host, not the VM. Logs and the simulation harness are in
  `build/install-simulation-20261202/`. Partitioning, Calamares's own jobs,
  account creation, installation and independent boot were not tested.
  An initial incomplete test environment also demonstrated that mkinitcpio
  can print errors while exiting zero; investigate boot-job error detection.

- The identity QML page passed an offscreen keyboard regression at Qt scale
  factors 1 and 1.5 in an 800 × 520 logical viewport. It checks tab order,
  text entry, password mismatch and correction, masking, and retained state
  when the page is hidden and shown. The configuration object is a test double;
  this does not establish Calamares's real validation or live VM behavior.

- Current source reports target cleanup, application and boot command failures
  to Calamares with a warning that disk changes are not automatically undone.
  Isolated tests inject failures including initramfs generation and verify later
  boot setup stops. No real failed installation or recovery was exercised.

- Current source adds pre-partition checks for missing, malformed, duplicated,
  read-only or changed disk inventories and unrecognized partition choices.
  These paths have isolated regression coverage; Calamares's real partition
  data and a complete installation have not yet been verified in a VM. The
  December 2 `.3` ISO includes this change.

- Subsequent QML app-selection work stores Firefox and Dolphin choices as
  Calamares boolean values; preflight rejects missing or invalid choices before
  partition jobs. A deferred final-review refresh avoids a GlobalStorage mutex
  deadlock reproduced in Calamares. Offscreen and host tests are development
  evidence only; the new flow has not been installed or boot-tested in a VM.

- On December 2, an activation test of the real Calamares locale module
  reproduced a UI stall when a deliberately slow `timedatectl` was invoked
  synchronously. `adjustLiveTimezone: false` avoids the live-session call;
  Calamares still creates its target timezone job. The controlled regression
  and 17 installer host tests passed. The user's VM freeze is consistent with
  this issue, but its cause has not yet been confirmed in the guest.

- Current development work corrects the QML view/exec module pairing and adds
  the branded QML navigation and review. Sixteen host tests and the offscreen
  Calamares page-loading check passed; these include mock interaction tests,
  not a live partition or account-creation test. The December 1 installer
  `0.1.0-10` image predates the pairing fix and is not an installation candidate.

- Eleven host preview checks passed for fonts, navigation and validation. These
  do not validate Calamares or an installation.
- The November 25 ISO's saved manifest and embedded package list identify
  installer `0.1.0-7`. A newer `0.1.0-8` package can be rebuilt from this
  checkout; it has not been tested in that existing image. Verify and preserve
  the actual inputs when making a new image.
- Local backend checks cover host-root rejection, scoped cleanup, disk identity,
  application choices and boot-job behavior with mocked system commands. The
  disposable VM helper's create-only behavior is also checked. These are not
  end-to-end disk tests.
- A display-only offscreen Calamares check loads the actual branded locale and
  keyboard QML pages with the installer's Qt styles. It does not exercise page
  interaction, partitioning or the live desktop. Run it with
  `bash scripts/check-calamares-ui.sh` on a host with Calamares installed.
- Newer development ISO files exist, but no completed install and independent
  boot from them is recorded here.

## Before the first beta attempt

1. Select the baseline kernel or validate any chosen kernel changes. Rebuild the
   installer package from the intended checkout, put the resulting archive in
   the package collection, and rebuild the ISO with recorded inputs.
2. Boot the actual image and check that the live desktop and installer launcher
   work. Verify the branded localeq and keyboardq modules and the remaining
   Calamares pages, including keyboard navigation and readable scaling.
3. Install to a new disposable QEMU disk. Inspect the resulting user account,
   sudo configuration, live-only cleanup, filesystems and boot setup. Capture
   errors and logs without including passwords or other sensitive data.
4. Shut down, detach the ISO, and boot the virtual disk independently. Verify
   login, the desktop, networking, audio, applications, reboot and shutdown.
   Record the image hash, package versions, VM settings and results.
5. Test the opt-in kernel-update boot-set refresh and retention hooks. Validate
   update delivery, physical hardware and other release gates described in the
   [ISO beta checklist](../../NeurOS-ISO/docs/BETA.md).

The current initial profile targets UEFI with Secure Boot disabled, an ext4 root
and FAT32 ESP at `/boot`. Encryption, Btrfs and manual partitioning are not
supported by this profile. A failed installation is not automatically rolled
back. Use the live-only launcher and a disposable VM disk; do not run the
configuration on the development host.

## Disposable VM commands

From this repository, replace the example ISO with the verified candidate. The
state directory must not already exist. The script attaches only its new virtual
disk, and retains that disk and its firmware variables for the later boot.
`create` prepares the disk and firmware without launching QEMU; `install`
attaches the ISO and starts the VM.

```sh
bash scripts/run-install-vm.sh create build/beta-vm ../NeurOS-ISO/out/CANDIDATE.iso
bash scripts/run-install-vm.sh install build/beta-vm ../NeurOS-ISO/out/CANDIDATE.iso
# After installation and shutdown, boot without the ISO:
bash scripts/run-install-vm.sh boot build/beta-vm
```

The launcher requires QEMU, OVMF and a working graphical display; it uses KVM
when available and otherwise software emulation. These commands are for a local
test, not evidence that the current image has passed.
