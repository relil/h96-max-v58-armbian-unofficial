# Audit

The builder revision is 591920430babfb1ba787cda12749e28079b6f671.
The desktop catalog revision is b15de3d79cdef24e0497ab7c5ac094c2b901f6b9.
Linux targets 7.3.6. U-Boot targets v2026.10.

The running board confirms HDMI audio, Rocket NPU, and the front panel.
The front panel requires the missing-ACK driver patch.
The current image profiles do not install the front panel service.
The GPU overclock remains optional.

The installed alternative PanVK matches the preserved release library.
The source stack contains 144 feature patches and 20 Hi5808 fixes.
The libmali experiment requires kbase and additional kernel patches.
The original libmali package contains the ARM redistribution licence.
The repository keeps third-party notices and package licences intact.

Ubuntu profiles cover Noble and Resolute.
Debian profiles cover Trixie and Forky.
Desktop availability follows the pinned arm64 catalog.
The repository includes community and unsupported profiles with explicit status labels.
Server and minimal profiles accompany every selected release.

Existing kernel packages predate the HDMI audio and front panel additions.
Existing images do not represent the publication configuration.
Release staging must distinguish historical artifacts from new builds.

Local logs, game files, addresses, proxy settings, and device backups stay outside the repository.
