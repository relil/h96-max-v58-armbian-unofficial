# Board overlays

New images keep the base Linux DTB unchanged by local board patches.
U-Boot applies four user overlays before starting Linux:

| Overlay | Purpose |
|---|---|
| `h96-hdmi-audio` | Enable HDMI audio and its I2S controller. |
| `h96-npu` | Enable three Rocket cores, their IOMMUs, and the board regulator. |
| `h96-front-panel` | Add the FD6551 bus, digits, and icons. |
| `h96-maskrom` | Add the software MaskROM reboot mode. |

Sources reside under `/usr/share/h96/overlays/`.
Compiled overlays reside under `/boot/overlay-user/`.
The `user_overlays` setting in `/boot/armbianEnv.txt` activates the overlays.
Kernel package updates do not replace these user overlays.

New images activate these overlays automatically.
The builder validates all selected user overlays against the image's base DTB.
An incompatible base DTB stops image creation.

## Feature controls

Keep the four board overlays before disabling overlays.
The hardware helper preserves this order and other user overlays.
Existing commands remain available:

```bash
sudo h96-hardware disable ir
sudo h96-hardware disable panel
sudo h96-hardware disable backlight
sudo reboot
```

Use `enable` to restore a feature.
Read [hardware controls](HARDWARE.md) for build flags and runtime behaviour.

## Support package

Build the package from the support repository:

```bash
python3 tools/packages.py support
```

Install the package on the H96 Max V58:

```bash
sudo apt install ./h96-board-support_1.1.0_all.deb
sudo reboot
```

The package compiles overlays and validates the selected overlay combination before activation.
The package preserves replaced overlays and boot settings as `.h96-backup-*` files.
Saved feature disabling remains active.
Install the support package before replacing kernel packages on an existing image.
Run `sudo h96-hardware validate-overlays` to check the installed configuration again.
Run `sudo h96-hardware install-overlays` to compile and activate installed overlay sources again.

## Kernel updates

Overlays preserve board settings. Overlays do not supply kernel drivers.
Keep `BSPFREEZE=yes` until a replacement kernel passes board checks.
The FD6551 driver still needs the project's ACK workaround.
The Recovery button still needs the U-Boot patch.
IR uses the receiver node from the base DTB.
Base node names and symbols must remain compatible with the overlays.

The installer moves retired DTB patches into `userpatches/.h96-backup/`.
The installer stops if a retired patch contains local changes.
Previous DTSI sources and disabled patches remain in `board/legacy-dtsi/` for reference.

## Validation

Overlay application checks cover the upstream board DTS, the former combined DTB, and the test unit's DTB.
Tests cover base DTB replacement, repeated application, feature disabling, package installation, and incompatible base rejection.
These checks do not replace a boot test of a newly built image.
