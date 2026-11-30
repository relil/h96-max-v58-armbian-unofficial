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
The excluded catalog records unavailable combinations.

Build every profile later:

```bash
python3 tools/build-all.py ../armbian-build --dry-run
python3 tools/build-all.py ../armbian-build --tier mid
```

The first command only lists commands.
The second command builds all 46 profiles.
Select `--distribution ubuntu` or `--distribution debian` to limit the matrix.

## Current image batch

Run from the builder directory:

```bash
../h96/build-desktops.sh . --dry-run
../h96/build-desktops.sh .
```

The batch contains Ubuntu 26.04 Resolute and Debian Forky testing.
The batch builds 18 desktop images and four server images, including minimal images.
The default desktop tier remains `mid`.
The script installs current support files before building and checks every profile before the first build.
The dry run checks installed support files without installing files or building images.
Each batch creates fresh rootfs caches. Kernel and U-Boot caches use the builder's source and patch hashes.
IR, the front panel, and the boot light remain enabled. GPU overclocking and libmali remain disabled.
The script continues after build failures and returns a nonzero status if any build fails.
Read per-profile logs and `results.tsv` under `output/h96-batch/TIMESTAMP/`.
Read batch images under `output/images/h96-max-v58/h96-TIMESTAMP/`.
The wrapper records build parameters under `output/h96-build-records/` for release preparation.
Batch images use separate directories. The installer preserves replaced support files.
Stop other builds before starting the batch.

For a background build:

```bash
nohup ../h96/build-desktops.sh . > build-desktops.log 2>&1 < /dev/null &
tail -f build-desktops.log
```

Export proxy variables before starting the script.
Alternatively, add export commands to the ignored support file `.env.proxy`.
Set `H96_PROXY_FILE` to select another local proxy file.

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

## Network proxy

Pass proxy settings through the environment.
The support repository stores no proxy credentials.
Use the `build` command with `PREFER_DOCKER=yes` when calling `compile.sh` directly.
Avoid the explicit `docker` command in this pinned builder revision.

## Source versions

The builder, desktop catalog, kernel, and Armbian firmware references are pinned.
Distribution repositories still provide current packages.
The complete build is not a snapshot of every APT dependency.
