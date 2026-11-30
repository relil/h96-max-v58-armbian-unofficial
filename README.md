# H96 Max V58 unofficial Armbian

Build Armbian for H96 Max V58 with RK3588 and Mali-G610.
Clone Armbian Builder, then install this repository into the builder.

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
./h96/build.sh armbian-build ubuntu-resolute-gnome
```

Other examples:

```bash
./h96/build.sh armbian-build debian-trixie-kde-plasma
./h96/build.sh armbian-build ubuntu-resolute-server
./h96/build.sh armbian-build debian-trixie-minimal
./h96/build.sh armbian-build debian-forky-hyprland --tier full
```

Read [all profiles](docs/PROFILES.md), [build instructions](docs/BUILD.md), and [validation status](docs/STATUS.md).
Images appear in `armbian-build/output/images/`.
Kernel and bootloader packages appear in `armbian-build/output/debs/`.

## Board support

- USB precedes eMMC in U-Boot's boot order.
- HDMI audio and all three Rocket NPU cores are enabled.
- The front panel shows time, network links, USB presence, and MPRIS playback state.
- The boot light switches off after startup completes.
- GPU overclocking remains optional.
- Local kernel and board packages remain frozen during system updates.

Permanent board additions use separate DTSI files.
The kernel patch adds the DTSI files and includes the local DTSI from the upstream board DTS.
The builder installs the front panel and boot light services into new images.

## Graphics experiments

The alternative PanVK package targets Panthor and supports the tested DXVK feature path.
The libmali experiment uses a separate kernel package family and upstream kbase packages.
Read [graphics instructions](docs/GRAPHICS.md) before selecting the libmali kernel.

## Releases

Publish packages, source archives, checksums, and compressed images as GitHub Release assets.
Keep binaries outside Git history.
Read [release instructions](docs/RELEASES.md).

## Status

The individual features run on H96 Max V58.
The consolidated publication configuration has no complete image boot test yet.
Image builds remain deferred. Desktop profile validation does not confirm package installation or desktop sessions.
Read [the task list](TASKS.md) and [third-party notices](THIRD_PARTY.md).
