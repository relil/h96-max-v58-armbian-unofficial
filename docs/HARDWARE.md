# Board features and controls

New Ubuntu and Debian images include these features without manual installation.
Desktop, server, and minimal profiles use the same board support.
Board additions use [user overlays](OVERLAYS.md), applied before Linux starts.

| Feature | Default behaviour |
|---|---|
| IR | Load six V58 vendor tables automatically; offer nine additional remote profiles. |
| Front panel | Show `boot`, then local time, network links, USB presence, and MPRIS playback state. |
| Boot light | Use heartbeat during startup; switch off when startup completes. |
| MaskROM | Enter through Reset during power-on or through a Linux reboot command. |

The front panel detects the first user session automatically.
No fixed account name is required.
The display uses the system timezone.
The boot light uses one shared GPIO. Individual LED animation is unavailable.

## Enable or disable features

Inspect saved settings:

```bash
h96-hardware status
```

| Feature | Disable | Enable |
|---|---|---|
| IR | `sudo h96-hardware disable ir` | `sudo h96-hardware enable ir` |
| Front panel | `sudo h96-hardware disable panel` | `sudo h96-hardware enable panel` |
| Boot light | `sudo h96-hardware disable backlight` | `sudo h96-hardware enable backlight` |

Run `sudo reboot` after changing settings.
Settings persist through normal reboots.
The helper preserves other overlays, root device settings, and the selected IR profile.
The helper saves previous configurations as `/boot/armbianEnv.txt.h96-backup-*`.
The status command reports saved settings. Device Tree changes require reboot.

Disabling IR immediately unbinds the built-in receiver.
Disabling the front panel immediately stops its service and clears digits and icons.
Disabling the boot light immediately stops its service and switches off the LEDs.

After reboot, disabled IR and front-panel nodes remain inactive and release their GPIOs.
The disabled boot light starts with its trigger disabled and brightness off.
This setting applies when Linux initializes the LED. Earlier firmware controls any earlier illumination.
The services and IR loader also check the saved settings.

IR aliases are available:

```bash
sudo h96-ir disable
sudo h96-ir enable
```

To switch off only the current boot light, run:

```bash
echo 0 | sudo tee /sys/class/leds/blue:status/brightness
```

This command does not change the next boot's setting.
Use the persistent helper command to disable future boot illumination.

## Configure an image during build

All three options default to `yes`.
Set an option to `no` to disable that feature in the image:

```bash
./compile.sh build h96-v58-ubuntu-resolute-gnome PREFER_DOCKER=yes \
    H96_IR=no H96_FRONT_PANEL=no H96_BOOT_LIGHT=no
```

The example disables all three features.
Use the same options with Debian, server, and minimal profiles.
The helper and compiled disable overlays remain installed for later re-enabling.

The builder applies these settings after creating the final boot environment.
The builder installs and enables the panel and boot-light services before first boot.
The corresponding service condition prevents startup when a feature is disabled.

## MaskROM

Hold Reset while applying power until the USB host detects the device.
Release Reset after detection.
From Armbian, run:

```bash
sudo env SYSTEMCTL_SKIP_AUTO_KEXEC=1 SYSTEMCTL_SKIP_AUTO_SOFT_REBOOT=1 \
    systemctl reboot --reboot-argument=maskrom
```

Power-cycle without Reset to return to Armbian.
Button entry requires the patched U-Boot.
Software entry requires the active `h96-maskrom` overlay.
New images contain both components.
Read [MaskROM instructions](maskrom.md) for verification and recovery details.

## Files

| File | Purpose |
|---|---|
| `/boot/armbianEnv.txt` | Saved feature settings through `user_overlays`. |
| `/boot/overlay-user/h96-hdmi-audio.dtbo` | Enable HDMI audio. |
| `/boot/overlay-user/h96-npu.dtbo` | Enable Rocket cores, IOMMUs, and board power supplies. |
| `/boot/overlay-user/h96-front-panel.dtbo` | Add the FD6551 display bus. |
| `/boot/overlay-user/h96-maskrom.dtbo` | Add the software MaskROM reboot mode. |
| `/boot/overlay-user/h96-disable-ir.dtbo` | Disable the built-in IR receiver. |
| `/boot/overlay-user/h96-disable-panel.dtbo` | Disable the dedicated front-panel bus. |
| `/boot/overlay-user/h96-disable-backlight.dtbo` | Start the shared LED with its trigger and brightness off. |
| `/etc/h96-ir/rc_maps.cfg` | Saved remote profile. |
| `/etc/default/h96-front-panel` | Optional media account override. |

## Validation

Tests cover staged image installation, service enablement, default settings, and all three build options.
Overlay tests cover the consolidated DTB and the current device DTB.
Runtime tests cover disabling and re-enabling each feature on H96 Max V58.
A full new image boot and disabled-overlay cold boot remain untested.
Physical IR buttons remain untested because no remote is available.
Read [the validation record](first-boot-validation.json), [IR instructions](ir-remote.md), and [validation status](STATUS.md).
