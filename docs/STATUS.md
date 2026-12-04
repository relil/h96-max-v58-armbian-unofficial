# Validation status

Tested hardware: H96 Max V58, RK3588, 8 GiB RAM, Mali-G610.

| Component | Evidence |
|---|---|
| Linux 7.3.6 and Panthor | The existing device boots and runs games. |
| HDMI audio and Rocket NPU | The existing device exposes both devices. |
| Front panel digits and icons | The user confirms the time and all five icon mappings. |
| Playback state | MPRIS tests cover playing, paused, stopped, and player disappearance. |
| Boot light | The service switches off the shared GPIO after startup. |
| GPU overclock | The existing device runs the optional PVTPLL profile. |
| Alternative PanVK | The packaged library matches the tested device library. |
| libmali | The earlier device trial boots and renders Skyrim. |
| MaskROM | The device enters true MaskROM through Reset and a Linux reboot command. |
| IR tables | All 17 profiles load; udev restores the selected profile. Physical buttons remain untested. |
| Feature controls | Runtime controls and staged first-boot integration pass. |
| User DTBO layout | Four overlays compile and pass checks against three base DTBs. |
| Desktop matrix | Catalog and builder configuration checks cover all generated profiles. |

All ten Ubuntu 26.04 profiles and twelve Debian Forky profiles complete image builds.
The other eleven Forky profiles stop on the unavailable `iotop` package in the initial run.
The compatibility files select `iotop-c`. ARM64 APT resolves all 98 standard rootfs packages with this replacement.
The second Forky run completes eleven images. Cinnamon installs successfully, but image creation exits with code 43.
Docker cannot access the free loop device. The support patch refreshes the device node before allocation.
An isolated Docker test reproduces the failure and passes with the patch.
The manual Cinnamon rebuild succeeds. Its XZ archive passes integrity checks and joins release v2026.12.02 on 2026-12-04.
Fresh image boot tests remain pending.
The automatic media user selection awaits validation in a fresh image.
The new libmali package family awaits a complete kernel build and boot test.
The earlier libmali kernel uses another release name.
The bootloader USB order awaits a dedicated USB boot test.

Machine-readable reports accompany this document.
Read [overlay validation](dtbo-validation.json) for the current layout.
