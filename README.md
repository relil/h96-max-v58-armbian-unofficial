# H96 Max V58 unofficial Armbian

[![Checks](https://github.com/relil/h96-max-v58-armbian-unofficial/actions/workflows/check.yml/badge.svg)](https://github.com/relil/h96-max-v58-armbian-unofficial/actions/workflows/check.yml)

Build Armbian for H96 Max V58 with RK3588 and Mali-G610.
Clone Armbian Builder, then install this repository into the builder.

[Русская инструкция](README.ru.md) · [Profiles](docs/PROFILES.md) · [Releases](https://github.com/relil/h96-max-v58-armbian-unofficial/releases)

The configuration targets Linux 7.3.6 and U-Boot v2026.10.
The repository contains 46 profiles: 38 desktop profiles and eight server profiles.
Ubuntu releases: 24.04 Noble and 26.04 Resolute.
Debian releases: 13 Trixie and Forky testing.

## Build

Install Git, Python 3, python3-yaml, and Docker on the build host.
Run the build as a normal user with Docker access.

```bash
git clone https://github.com/armbian/build.git armbian-build
git clone https://github.com/relil/h96-max-v58-armbian-unofficial.git h96
git -C armbian-build checkout --detach 591920430babfb1ba787cda12749e28079b6f671
./h96/install.sh armbian-build
cd armbian-build
./compile.sh build h96-v58-ubuntu-resolute-gnome PREFER_DOCKER=yes
```

Other examples:

```bash
./compile.sh build h96-v58-debian-trixie-xfce PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-kde-plasma PREFER_DOCKER=yes
./compile.sh build h96-v58-ubuntu-resolute-server PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-trixie-minimal PREFER_DOCKER=yes
./compile.sh build h96-v58-debian-forky-hyprland DESKTOP_TIER=full PREFER_DOCKER=yes
```

Run these commands from `armbian-build`.
The default desktop tier is `mid`. Select `minimal`, `mid`, or `full` to change the applications.
The `server` and `minimal` profiles contain no desktop.

Build all 46 profiles sequentially:

```bash
python3 ../h96/tools/build-all.py . --dry-run
python3 ../h96/tools/build-all.py . --tier mid
```

The first command lists commands. The second command builds images and stops at the first error.
Add `--distribution ubuntu` or `--distribution debian` to select one distribution.
Use `../h96/build.sh . PROFILE` to check installed support files and record build parameters.

Read [all profiles](docs/PROFILES.md), [build instructions](docs/BUILD.md), and [validation status](docs/STATUS.md).
Images appear in `output/images/` within the builder.
Kernel and bootloader packages appear in `output/debs/` within the builder.
Use a fresh builder clone. The installer rejects conflicting legacy H96 patches.

Build Ubuntu 26.04 and Debian Forky with every available desktop, plus server and minimal images:

```bash
../h96/build-desktops.sh . --dry-run
../h96/build-desktops.sh .
```

The script installs current support files, checks all 22 profiles, and continues after build failures.
Forky uses Debian testing.
Read logs and results in `output/h96-batch/`. Build records appear in `output/h96-build-records/`.
Each batch stores images in a separate directory under `output/images/h96-max-v58/`.
Pass proxies through the environment or export variables in the local `h96/.env.proxy` file.
Git excludes this file.

## Board support

- USB precedes eMMC in U-Boot's boot order.
- HDMI audio and all three Rocket NPU cores are enabled.
- The front panel shows time, network links, USB presence, and MPRIS playback state.
- The boot light switches off after startup completes.
- IR uses six vendor tables and offers nine additional remote profiles.
- GPU overclocking remains optional.
- Local kernel and board packages remain frozen during system updates.
- Software reboot and the Recovery button enter MaskROM.

Read [IR remote instructions](docs/ir-remote.md) and [MaskROM instructions](docs/maskrom.md).

Board additions use four user DTBO files under `/boot/overlay-user/`.
Kernel package updates preserve these files. The base DTB must remain compatible.
Read [overlay instructions](docs/OVERLAYS.md) for migration and kernel update limits.
The builder installs the front panel and boot light services into new images.

## First boot and controls

New images include IR, the front panel, the boot light service, and MaskROM support.
The front panel shows time and status icons. The boot light switches off after startup.

Disable features and reboot:

```bash
sudo h96-hardware disable ir
sudo h96-hardware disable panel
sudo h96-hardware disable backlight
sudo reboot
```

Use `enable` instead of `disable` to restore a feature.
Run `h96-hardware status` to inspect saved settings.
Build options are `H96_IR=no`, `H96_FRONT_PANEL=no`, and `H96_BOOT_LIGHT=no`.
Read [feature controls](docs/HARDWARE.md), [IR profiles](docs/ir-remote.md), and [MaskROM instructions](docs/maskrom.md).

## Graphics experiments

The alternative PanVK package targets Panthor and supports the tested DXVK feature path.
The libmali experiment uses a separate kernel package family and upstream kbase packages.
Read [graphics instructions](docs/GRAPHICS.md) before selecting the libmali kernel.

## Releases

Download [experimental graphics packages](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/tag/experiments-v0.1.0).
The prerelease contains 12 DEB packages, corresponding sources, and checksums.
The prerelease excludes kernel packages and images.

Publish packages, source archives, checksums, and compressed images as GitHub Release assets.
Keep binaries outside Git history.
Read [release instructions](docs/RELEASES.md).

## Status

The individual features run on H96 Max V58.
The consolidated publication configuration has no complete image boot test yet.
Image builds remain deferred. Desktop profile validation does not confirm package installation or desktop sessions.
Read [the task list](TASKS.md) and [third-party notices](THIRD_PARTY.md).

## Licence

Project scripts and configuration use [GPL-2.0-or-later](LICENSE).
Device Tree sources offer GPL-2.0-or-later or [MIT](LICENSES/MIT.txt).
Third-party files retain their licences. Proprietary libmali retains the ARM licence.
Read [third-party notices](THIRD_PARTY.md) and [contribution instructions](CONTRIBUTING.md).
