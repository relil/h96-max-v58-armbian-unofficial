# Flash H96 Max V58 from Ubuntu and Windows

[Русский](FLASHING.ru.md)

## Enter flashing mode (Loader)

### From stock Android

Steps from the 4PDA post:

1. Disconnect power and the USB cable from the box.
2. Hold the Reset button through the hole in the case.
3. Connect the original power supply.
4. Release Reset.
5. Connect the box's black USB 2.0 port to the computer with a USB-A to USB-A cable.
6. Check device detection. The stock bootloader usually reports `Loader` mode.

If the computer does not detect the box, connect USB before applying power and repeat the procedure.
Hold Reset while connecting USB and power. Release Reset after the computer detects the box.

### From this Armbian build

New images enter MaskROM when you hold Reset during startup:

1. Disconnect power and USB.
2. Hold Reset.
3. Connect the black USB 2.0 port to the computer.
4. Connect the original power supply.
5. Wait for `Maskrom` detection, then release Reset.

### Reboot from a running Armbian system

Reboot directly from Armbian into Maskrom without pressing Reset.
Connect the box's black USB 2.0 port to the computer with a USB-A to USB-A cable.
Run this command on the box, for example through SSH:

```bash
sudo env SYSTEMCTL_SKIP_AUTO_KEXEC=1 SYSTEMCTL_SKIP_AUTO_SOFT_REBOOT=1 \
    systemctl reboot --reboot-argument=maskrom
```

After reboot, the computer detects the box in Maskrom mode.
The command requires the MaskROM support from this project.
Read [MaskROM support](maskrom.md) for details.
Button entry requires a working early bootloader. It cannot guarantee recovery after bootloader damage.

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
