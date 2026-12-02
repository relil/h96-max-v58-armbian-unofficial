# Flash H96 Max V58 from Ubuntu and Windows

[Русский](FLASHING.ru.md)

## Enter flashing mode (Loader)

### Use Reset: Android and Armbian

1. Disconnect power and the USB cable from the box.
2. Hold the Reset button through the hole in the case.
3. Connect the box's black USB 2.0 port to the computer with a USB-A to USB-A cable.
4. Connect the original power supply.
5. Wait for device detection, then release Reset.

The stock Android bootloader usually reports `Loader` mode.
An Armbian bootloader with Reset support enters `Maskrom`.
Button entry requires a working early bootloader.

### Reboot from a running Armbian system

Reboot directly from Armbian into Maskrom without pressing Reset.
Connect the box's black USB 2.0 port to the computer with a USB-A to USB-A cable.
Run this command on the box, for example through SSH:

```bash
sudo env SYSTEMCTL_SKIP_AUTO_KEXEC=1 SYSTEMCTL_SKIP_AUTO_SOFT_REBOOT=1 \
    systemctl reboot --reboot-argument=maskrom
```

After reboot, the computer detects the box in Maskrom mode.
The command requires the `h96-maskrom` overlay.
Read [MaskROM support](maskrom.md) for details.

### Enter Maskrom by erasing the bootloader

After erasing the eMMC bootloader, BootROM enters Maskrom if no other storage contains valid boot firmware.
The [Radxa documentation](https://docs.radxa.com/en/e/e24c/getting-started/install-os/maskrom/rkdevtool) describes this fallback.
Armbian cannot boot again until you restore the bootloader or flash an image.

The following procedure applies only to H96 Max V58 images from [release v2026.12.02](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/tag/v2026.12.02).
The reserved bootloader area extends from 32 KiB to 16 MiB, before the first partition.
Run these commands on the box in a running Armbian system, for example through SSH.
Confirm that `/dev/mmcblk0` is the intended eMMC and its first partition starts at sector `32768`:

```bash
sudo fdisk -l /dev/mmcblk0
```

Do not use the next command with a different partition layout.
Prepare the Armbian image and `MiniLoaderAll.bin` on the computer first.
Erase the bootloader area while preserving the partition table and first partition contents:

```bash
sudo dd if=/dev/zero of=/dev/mmcblk0 bs=512 seek=64 count=32704 conv=fsync
```

After a successful erase, shut down the box and disconnect power and USB.
Connect the black USB 2.0 port to the computer and apply power without pressing Reset.
If no other storage contains boot firmware, the computer detects `Maskrom`.

Using `bs=1k count=8` without `seek` erases the first 8 KiB, including the partition table.
It does not erase the bootloader in these images, which starts at sector `64`.

### If the early bootloader is damaged

Hardware entry into MaskROM can require shorting contacts on the board.
Use the layout for your board revision.
These photos show the contacts for hardware Maskrom entry and recovery:

- [Contact photos: post 121113204](https://4pda.to/forum/index.php?showtopic=1055082&st=960#entry121113204).
- [Additional contact photos](https://4pda.to/forum/index.php?showtopic=1055082&st=3460).

Check the contact positions against your board revision before shorting them.

Download [MiniLoaderAll.bin](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/download/v2026.12.02/MiniLoaderAll.bin) from the image release.

## Ubuntu

<details>
<summary>Install rkdeveloptool</summary>

Run on the Ubuntu computer:

```bash
sudo apt update
sudo apt install git build-essential libudev-dev libusb-1.0-0-dev \
    dh-autoreconf pkg-config xz-utils
git clone https://github.com/rockchip-linux/rkdeveloptool.git
cd rkdeveloptool
sed -i.before-werror 's/ -Werror//g' Makefile.am
autoreconf -fi
./configure
make -j"$(nproc)"
sudo make install
rkdeveloptool -v
```

The edit removes `-Werror` and preserves the original `Makefile.am.before-werror`.
Use the [Rockchip source code](https://github.com/rockchip-linux/rkdeveloptool).
If a Snap version is installed, use `/usr/local/bin/rkdeveloptool` in the commands below.

</details>

Open the directory containing the image archive and a compatible H96 Max V58 `MiniLoaderAll.bin`.
This example uses the built Ubuntu 26.04 GNOME image. Substitute the filename for your image.
Extract `.xz` and keep the original archive:

```bash
xz -dk Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img.xz
```

Enter flashing mode.
Connect only one Rockchip box.
If `ld` reports `Loader`, run `sudo rkdeveloptool rd 3` before `db`, then repeat `ld`.

Optional: save a backup after `db` and before `ef`.
Run `sudo rkdeveloptool rfi` to read the eMMC capacity in sectors.
Run `sudo rkdeveloptool rl 0 SECTOR_COUNT h96-backup.img`, replacing `SECTOR_COUNT` with the value from `Flash Size: ... Sectors`.
The backup requires free space equal to the full eMMC capacity.
To restore the backup, use your dump instead of the Armbian image in the `wl` command.

```bash
sudo rkdeveloptool ld                       # List devices
sudo rkdeveloptool db MiniLoaderAll.bin     # Load the USB loader
sudo rkdeveloptool ef                       # Erase all eMMC data
sudo rkdeveloptool wl 0 Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img  # Write the full image
sudo rkdeveloptool rd                       # Reboot the box
```

Keep USB and power connected during erase and write operations.
If the system does not boot after reboot, disconnect USB and power. Power on without pressing Reset.

## Windows: install RKDevTool

Use RKDevTool for Rockchip. RKDevTool is a separate application from the Linux utility `rkdeveloptool`.

Download from the Radxa server:

- [RKDevTool 2.96](https://dl.radxa.com/tools/windows/RKDevTool_Release_v2.96-20221121.rar).
- [DriverAssistant 5.14](https://dl.radxa.com/tools/windows/DriverAssitant_v5.14.zip).

1. Extract both archives.
2. Run `DriverInstall.exe` as administrator.
3. Click `Install Driver`.
4. If an old driver conflicts, click `Uninstall Driver`, then install the driver again.
5. Extract RKDevTool into a short path, such as `C:\H96\RKDevTool`.
6. Run `RKDevTool.exe` as administrator.

Read the [Radxa instructions](https://docs.radxa.com/en/rock5/rock5b/low-level-dev/install-os/rkdevtool_use) for downloads and driver installation.

## Windows: write the full image

1. Extract `Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img.xz` with 7-Zip. Select the resulting `.img` for writing.
2. Enter flashing mode.
3. Wait for `Found One MASKROM Device` at the bottom of RKDevTool.
4. If the device reports `LOADER`, open `Advanced Function` and click `Go Maskrom`.
5. Wait for `MASKROM` detection again.
6. In `Advanced Function`, select a compatible `MiniLoaderAll.bin` in the `Boot` field and click `Download`.
7. Select `EMMC`, click `Switch Storage`, then **EraseAll**. This step is required and erases all data.
8. Wait for erase completion. If the connection drops, enter Maskrom again.
9. Open the **Download Image** tab.
10. Right-click the table and select `Load Config`.
11. Load **`rock-5b-emmc.cfg`** from the RKDevTool 2.96 archive.
12. Replace both file paths according to the table below.

This CFG defines two write entries. It does not make a ROCK 5B image compatible with H96 Max V58.
Select your H96 Max V58 files in both rows.
Do not use `rock-5b-spinor.cfg` for this procedure.

| Row | Name | Storage | Address | Path |
|---|---|---|---|---|
| 1 | `Loader` | Keep the CFG setting | `0x00000000` | `MiniLoaderAll.bin` |
| 2 | `Image` | **`EMMC`** | **`0x00000000`** | `Armbian-unofficial_26.11.0-trunk_H96-max-v58_resolute_edge_7.3.6_gnome_desktop.img` |

13. Select only these two rows.
14. Enable **Write by Address**.
15. Click **Run**.
16. Wait for all operations to complete successfully in the log on the right.
17. Disconnect USB and power after completion.
18. Connect power without pressing Reset.

To restore your raw backup, select the dump in the `Image` row instead of the Armbian image.

[Radxa describes erasing through Advanced Function](https://docs.radxa.com/en/e/e24c/getting-started/install-os/maskrom/rkdevtool).
The [Radxa installation guide](https://docs.radxa.com/en/rock5/rock5b/low-level-dev/install-os/rkdevtool-emmc) confirms Loader, Image, eMMC, and Write by Address selection.

Use `Download Image` for a normal Armbian image.
The `Upgrade Firmware` tab handles packaged Rockchip firmware, such as an Android `update.img`.
The same `.img` extension does not imply the same format.
Read the [ArmSoM documentation](https://docs.armsom.org/aim-family-started) for the tab descriptions.
