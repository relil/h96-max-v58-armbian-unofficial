# MaskROM recovery

Target: H96 Max V58, Linux 7.3.6, U-Boot v2026.10.
The implementation uses the existing Rockchip download flag and Linux reboot-mode driver.
The implementation leaves BL31 v1.48 and DDR v1.20 unchanged.

## From Armbian

Run after installing the recovery DTB or overlay:

```bash
sudo env SYSTEMCTL_SKIP_AUTO_KEXEC=1 SYSTEMCTL_SKIP_AUTO_SOFT_REBOOT=1 \
    systemctl reboot --reboot-argument=maskrom
```

The command writes the MaskROM request before a hardware reboot.
The DT maps PMU0_GRF at `0xfd588000` and writes `0xef08a53c` at offset `0x80`.
Normal reboot uses `0x5242c300`.
The kernel configuration enables `POWER_RESET`, `REBOOT_MODE`, and `SYSCON_REBOOT_MODE`.

## Recovery button

1. Connect the box's USB OTG port to the host computer.
2. Hold Reset before applying power.
3. Keep holding Reset until the host detects the box.
4. Release Reset.

The button uses SARADC channel 1.
Measured values: pressed `37..43`; released `4087..4095`.
U-Boot requires three readings at or below 64.
The threshold applies only to `haochuangyi,h96-max-v58`.
Missing ADC devices and conversion errors continue normal boot.
Button recovery requires a working early boot chain and U-Boot.

## Verify and exit

Run on the host:

```bash
sudo rkdeveloptool ld
lsusb -d 2207:350b
```

Confirm `Maskrom` in rkdeveloptool output.
The USB ID alone does not distinguish MaskROM from Loader mode.
Power-cycle the box without pressing Reset to return to Armbian.
Mode entry does not erase eMMC or write bootloader sectors.

## Build

Install this repository into a fresh pinned builder first.
Reinstall support files before starting new builds.
Do not update a builder during an active build.
Run from this repository:

```bash
./install.sh ../armbian-build
./build.sh ../armbian-build debian-trixie-server --target uboot
./build.sh ../armbian-build debian-trixie-server --target kernel
```

The builder activates `/boot/overlay-user/h96-maskrom.dtbo` through `user_overlays`.
The U-Boot patch fixes device matching, the button threshold, and ADC control DT properties.
New images receive these changes through the normal builder paths.
Existing images require the updated bootloader and recovery overlay.

## Validation

| Check | Result |
|---|---|
| Released and pressed ADC readings | Measured on H96 Max V58. |
| Linux board DTB | Compiles; one reboot-mode node has both expected values. |
| U-Boot, SPL, FIT, combined image | Compile with the existing BL31 and DDR inputs. |
| U-Boot ADC control DT | Correct compatible, enabled ADC, 1.8 V reference. |
| Button logic | Fourteen native simulation cases pass, including ADC failure and other boards. |
| Persistent recovery overlay | Boots and exposes both reboot modes. |
| Ordinary reboot after FIT installation | Pass. |
| Software MaskROM entry | Pass with both temporary and persistent overlays; the host reports `Maskrom`. |
| Cold-start button entry | Pass: the host reports `Maskrom`; the mode persists after release. |

The installed bootloader matches the packaged combined image at eMMC sector 64.
A local backup preserves the first 16 MiB, including GPT and the existing bootloader.
The backup stays outside Git and releases.

## Installed test unit

The existing image uses `/boot/overlay-user/h96-maskrom.dtbo`.
The `user_overlays` setting retains GPU and front-panel overlays.
New images also activate the recovery overlay. The base DTB stays independent of the recovery settings.

The test installation updates only the U-Boot FIT at eMMC sector `16384`.
It preserves SPL, DDR, GPT, and all bytes outside the FIT write.
This offset applies to the verified test installation.
Do not assume the same offset on another image.
The installed U-Boot package still contains the original image.
Build the patched package before using a package-based bootloader update.

## Rollback on the test unit

Backups reside under `/var/backups/h96-maskrom/install-*` on the box.
Each backup contains the original FIT, boot configuration, and first 16 MiB.
A separate local copy remains outside Git.

For a running Armbian, select the correct backup directory:

```bash
BACKUP=/var/backups/h96-maskrom/install-REPLACE
sudo sha256sum "$BACKUP/original-u-boot.itb"
```

Confirm SHA256 `66761d79d04d074e021f55a9a04138cd10de47e703c15b235224f87f65489fd4`.
Confirm `/dev/mmcblk0` remains the tested boot disk.
Restore the original FIT and boot configuration:

```bash
sudo dd if="$BACKUP/original-u-boot.itb" of=/dev/mmcblk0 bs=512 seek=16384 conv=notrunc,fsync
sudo cp "$BACKUP/armbianEnv.txt" /boot/armbianEnv.txt
sudo systemctl reboot
```

These commands require a working Armbian boot.
The button depends on a working early boot chain.
A failed early boot chain requires a separate, confirmed USB recovery procedure.

## Reset width

The tested BL31 v1.48 preserves the MaskROM request.
The implementation needs no PMU1_GRF reset-width workaround.

Hardware tests cover one cold-start button entry and two software entries.
Extended cycle, watchdog, and suspend tests remain untested.
Read [the validation record](maskrom-validation.json) for component versions and artifact hashes.

## Sources

- [Pinned U-Boot boot modes](https://github.com/u-boot/u-boot/blob/5508406582f6f7120dce0c4b3059819a41788db2/arch/arm/mach-rockchip/boot_mode.c).
- [Pinned Linux reboot-mode driver](https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git/tree/drivers/power/reset/reboot-mode.c?h=v7.3.6).
- [EDK2 reset-width reference](https://github.com/edk2-porting/edk2-rk3588/blob/master/edk2-rockchip/Silicon/Rockchip/RK3588/Library/ResetSystemLib/ResetSystemLib.c).
- [Rockchip rkdeveloptool](https://github.com/rockchip-linux/rkdeveloptool).
