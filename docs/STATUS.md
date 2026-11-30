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

The consolidated image configuration has no complete image build or boot test yet.
The automatic media user selection awaits validation in a fresh image.
The new libmali package family awaits a complete kernel build and boot test.
The earlier libmali kernel uses another release name.
The bootloader USB order awaits a dedicated USB boot test.

Machine-readable reports accompany this document.
Read [overlay validation](dtbo-validation.json) for the current layout.
Image builds remain deferred at the user's request.
