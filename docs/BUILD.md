# Build instructions

Use the builder revision from `sources.lock.json`.
The installer rejects another revision and conflicting legacy H96 patches.
The installer preserves replaced files under `userpatches/.h96-backup/`.
The installer also moves retired DTB patches into that backup directory.
Run the installer again after changing support files.

## Direct builder commands

Install this repository into the builder first.
Run these commands from the builder directory:

```bash
./compile.sh build h96-v58-ubuntu-resolute-gnome PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-xfce PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-server PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-minimal PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-hyprland DESKTOP_TIER=full PREFER_DOCKER=yes
```

The profile name matches `userpatches/config-PROFILE.conf` without the filename prefix and suffix.
Use the release name in the profile ID.
The wrapper below also checks installed files and records build parameters.

## Image variants

Run commands from the support repository:

```bash
./install.sh ../armbian-build
./build.sh ../armbian-build ubuntu-resolute-gnome
./build.sh ../armbian-build debian-trixie-xfce --tier minimal
./build.sh ../armbian-build ubuntu-resolute-server
./build.sh ../armbian-build debian-trixie-minimal
```

The desktop tier selects applications. The server minimal profile selects a smaller image without a desktop.
Xmonad retains the catalog's unsupported status.
Forky uses Debian testing.
Forky standard and desktop profiles select `iotop-c` instead of `iotop`.
The minimal profile omits this optional tool.
The excluded catalog records unavailable combinations.

## Kernel and bootloader

```bash
./build.sh ../armbian-build debian-trixie-server --target kernel
./build.sh ../armbian-build debian-trixie-server --target uboot
```

The builder retains DEB packages in `output/debs/`.
The wrapper records build inputs and exit status under `output/h96-build-records/`.
USB boot requires a working bootloader on a medium accessible to BootROM.

## Optional GPU profile

```bash
./build.sh ../armbian-build ubuntu-resolute-gnome --gpu-overclock
```

The optional overlay raises the top GPU voltage to 918750 microvolts.
The tested board reaches approximately 1200 MHz under load through adaptive PVTPLL operation.
SCMI still reports the nominal 1000 MHz operating point.
Run `sudo h96-gpu-overclock disable` and reboot to disable the profile.

## Board feature options

Four user overlays supply HDMI audio, NPU, the front panel, and software MaskROM.
New images activate these overlays automatically and check their compatibility with the packaged base DTB.
Read [overlay instructions](OVERLAYS.md) for update behaviour and existing image migration.

IR, the front panel, and the boot light are enabled by default.
Disable any feature during image creation:

```bash
./compile.sh build h96-v58-debian-trixie-xfce PREFER_DOCKER=yes \
    H96_IR=no H96_FRONT_PANEL=no H96_BOOT_LIGHT=no
```

The same options apply to Ubuntu and server profiles.
Read [feature controls](HARDWARE.md) for runtime commands and re-enabling.

## Updating board support

Stop builds before updating the support files.
Run from the support repository:

```bash
git pull --ff-only
./install.sh ../armbian-build
```

The installer preserves replaced files under `userpatches/.h96-backup/`.
Existing build outputs remain available.
Use a fresh pinned builder if conflicting legacy H96 patches remain.

## Docker loop devices

The support patch prevents `Unable to find free loop device` when Docker lacks a host loop node.
Run the installer again to apply this patch to an existing builder.
The patch creates the missing node inside Docker. It preserves existing loop attachments.

## Network proxy

Pass proxy settings through the environment.
The support repository stores no proxy credentials.
Use the `build` command with `PREFER_DOCKER=yes` when calling `compile.sh` directly.
Avoid the explicit `docker` command in this pinned builder revision.

## Source versions

The builder, desktop catalog, kernel, and Armbian firmware references are pinned.
Distribution repositories still provide current packages.
The complete build is not a snapshot of every APT dependency.
