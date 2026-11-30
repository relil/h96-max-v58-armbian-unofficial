# Infrared remotes

The built-in receiver uses GPIO0_D4, active-low, through `gpio_ir_recv`.
The upstream board DTS already enables the receiver.
PWM3 remains disabled. No additional DTSI or overlay is required.
The implementation leaves U-Boot, BL31, and the boot configuration unchanged.

## Use

List profiles and inspect the receiver:

```bash
h96-ir list
sudo h96-ir status
```

Select a profile and retain the selection after reboot:

```bash
sudo h96-ir select h96-v58
sudo h96-ir select x96max
```

The second command replaces the first selection.
Use `--temporary` to test a profile without changing the saved selection:

```bash
sudo h96-ir select tanix_tx3mini --temporary
```

The helper selects only the built-in receiver.
For an explicit receiver, put `--device rcN` before the command.
Configuration backups remain beside `/etc/h96-ir/rc_maps.cfg`.

## Profiles

Profiles identify code sets. Similar remote cases can contain different code sets.
The physical remote is not available for testing.

| Profile | Remote or source | Protocol/address | Automatic default |
|---|---|---|---|
| `h96-v58` | Combined V58 vendor tables | All six rows below | Yes |
| `h96-v58-4040` | V58 vendor table 1 | NECX `0x4040` | Included |
| `h96-v58-ff00` | V58 vendor table 2 | NEC `0x00` | Included |
| `h96-v58-1dcc` | V58 vendor table 3 | NECX `0xcc1d` | Included |
| `h96-v58-fe01` | V58 table 4; common H96 family | NEC `0x01` | Included |
| `h96-v58-7f80` | V58 table 5; common H96 family | NEC `0x80` | Included |
| `h96-v58-fd01` | V58 vendor table 6 | NECX `0x01fd` | Included |
| `x96max` | X96 Max | Distribution keymap | Select separately |
| `tanix_tx3mini` | Tanix TX3 Mini | Distribution keymap | Select separately |
| `tanix_tx5max` | Tanix TX5 Max | Distribution keymap | Select separately |
| `beelink_gs1` | Beelink GS1 | Distribution keymap | Select separately |
| `beelink_mxiii` | Beelink MXIII | Distribution keymap | Select separately |
| `mecool_kii_pro` | Mecool KII Pro | Distribution keymap | Select separately |
| `mecool_kiii_pro` | Mecool KIII Pro | Distribution keymap | Select separately |
| `minix_neo` | Minix Neo | Distribution keymap | Select separately |
| `khadas` | Khadas | Distribution keymap | Select separately |
| `h96-v58-vendor` | Original V58 Android keycodes | All six vendor tables | Diagnostic profile |

Distribution maps come from `ir-keytable` under `/usr/lib/udev/rc_keymaps/`.
The combined default contains 123 scancodes.
Conflicting profiles require separate selection.
For example, H96 and X96 Max assign different Mute commands despite sharing NEC address `0x01`.

## Vendor conversion

The Android DTS archive and pinned BSP DTB contain identical IR tables.
Their checksums and source URLs appear in [sources.lock.json](../board/ir/sources.lock.json).
The extracted tables appear in [vendor-keymaps.json](../board/ir/vendor-keymaps.json).

Rockchip compares the second command byte, which contains the inverted NEC command.
Convert the vendor command with `command XOR 0xff`.
For example, vendor `0xfe01 / 0xbf` becomes NEC scancode `0x0140`, Power.
For NECX, RC Core places the first address byte before the second address byte.
Vendor `0x1dcc / 0xee` becomes NECX scancode `0xcc1d11`.

Five duplicate commands occur in the vendor tables.
The converter preserves the first entry, matching the vendor driver's lookup order.
Read [conversion.json](../board/ir/conversion.json) for ignored entries.
The `0x1dcc` table duplicates commands for digits 5, 7, and 8.
Measurements are required before changing those entries.

Desktop profiles replace Android `KEY_REPLY` with `KEY_ENTER` for OK.
Desktop profiles omit `KEY_TEXT`, which Android uses for mouse mode.
The diagnostic profile preserves those original keycodes.
The implementation does not emulate a mouse.

Regenerate tables:

```bash
python3 tools/ir_keymaps.py generate
python3 tools/ir_keymaps.py generate --check
```

Import another vendor DTB:

```bash
python3 tools/ir_keymaps.py import vendor.dtb \
    ../linux/include/uapi/linux/input-event-codes.h \
    --source-url SOURCE_URL --output vendor-keymaps.json
```

The importer targets the verified Rockchip inverted-command format.
Do not use this conversion for unverified vendor drivers.

## Image integration

Every Ubuntu and Debian profile installs `ir-keytable` and `v4l-utils`.
Every profile receives the maps, helper, and board-specific udev rule.
The udev rule runs after input device creation, including when the driver is built into the kernel.
The udev rule matches the H96 board and built-in receiver.
The system's `/etc/rc_maps.cfg` remains unchanged.

Kernel options:

```text
CONFIG_RC_CORE=y
CONFIG_RC_DECODERS=y
CONFIG_RC_DEVICES=y
CONFIG_IR_GPIO_CIR=y
CONFIG_IR_NEC_DECODER=y
CONFIG_LIRC=y
CONFIG_IR_RC5_DECODER=m
CONFIG_IR_RC6_DECODER=m
CONFIG_IR_SONY_DECODER=m
CONFIG_IR_JVC_DECODER=m
```

The current test kernel already provides working receiver and NEC modules.
Installing userspace support does not require replacing that kernel.
Reinstall this repository's support files before starting new image builds.
Do not change a builder during an active build.

## Test buttons

Find the receiver number with `sudo ir-keytable`.
Use its actual `rcN` value:

```bash
sudo ir-keytable -s rc0 -t
```

Press arrows, OK, Back, digits, and Volume.
Confirm both decoded scancodes and input events.
Test Power separately; the desktop can suspend or shut down immediately.
Raw diagnostics use the corresponding `/dev/lircN` device:

```bash
sudo ir-ctl -d /dev/lirc0 -r
```

A hybrid BT/USB remote can transmit only Power through IR.
Its remaining buttons require the BT or USB receiver.

## Validation and limits

DTB checks confirm one receiver on GPIO0_D4 and disabled PWM3.
The test unit assigns GPIO0_D4 to the IR receiver.
The test unit exposes an input device and `/dev/lirc0`.
HDMI EDID remains unchanged after installation.
Read [ir-validation.json](ir-validation.json) for software checks and device results.

Physical buttons, repeats, and application navigation remain untested without a remote.
Cold-start automatic loading remains untested; a synthetic input add event tests the udev rule.
IR wake from suspend and power-on from shutdown remain separate, unimplemented features.

## Disable and restore

Disable the receiver persistently:

```bash
sudo h96-ir disable
sudo reboot
```

Use `sudo h96-ir enable` and reboot to restore the receiver.
The selected profile remains saved.
Read [feature controls](HARDWARE.md) for panel and boot-light settings.

## Rollback

Select the default map again:

```bash
sudo h96-ir select h96-v58
```

Use the disable command to stop receiver operation and automatic loading.
Original files and the previous keytable log remain under `/var/backups/h96-ir/install-*`.
No DTB or bootloader rollback is required.
