# Graphics packages

Normal images use the distribution's Panthor and Mesa packages.
Graphics experiments remain separate release assets.
Install FEX and Wine separately for Windows games.

Download packages from [experiments-v0.1.0](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/tag/experiments-v0.1.0).
Select the packages for one experiment. Do not install the complete release together.

## Alternative PanVK

The source combines Mesa 26.3.0-devel, RC3-lowmem feature patches, and 20 Hi5808 fixes.
The preserved release library matches the driver tested on H96 Max V58.
The backend is Panthor.
This experimental driver has no claim of complete Vulkan conformance.

Install and select PanVK for one command:

```bash
sudo apt install ./h96-panvk-experimental_*.deb
h96-panvk vulkaninfo --summary
h96-panvk YOUR_LAUNCHER
```

The package installs under `/opt/panvk-h96`.
The wrapper selects the ICD without replacing the distribution's Mesa libraries.
The preserved binary requires glibc 2.38 and libdrm 2.4.124 or newer.
The recorded build targets Debian Trixie libraries. Hardware validation uses Ubuntu Resolute.

Build from source on ARM64 Debian Trixie or Ubuntu Resolute:

```bash
sudo apt install build-essential git meson ninja-build pkg-config python3-mako python3-yaml python3-ply \
  bison flex glslang-tools llvm-19-dev libclang-19-dev libclang-cpp19-dev libclc-19-dev libclc-19 \
  libllvmspirvlib-19-dev spirv-tools spirv-headers \
  libdrm-dev libwayland-dev wayland-protocols libx11-xcb-dev libxshmfence-dev \
  libxcb-dri3-dev libxcb-present-dev libxcb-xfixes0-dev libxcb-sync-dev \
  libxcb-randr0-dev libxcb-shm0-dev libxcb-keysyms1-dev libexpat1-dev libzstd-dev zlib1g-dev
./tools/build-panvk.sh
```

The recipe builds compiler helpers, then the driver.
The recipe creates a DEB package and a complete modified source archive.
The source recipe has not received another complete compilation during publication preparation.

## libmali

libmali is proprietary. The release retains unmodified upstream packages and the ARM licence.
Our package provides launch and boot selection commands.
The kbase package includes its source and GPL notices.

Build the separate kernel first:

```bash
./build.sh ../armbian-build debian-trixie-server --target kernel --libmali-kernel
```

This selects `rockchip64-libmali` and adds the required DRM and DMA heap patches.
The kernel release becomes `7.3.6-edge-rockchip64-libmali`.
Install the matching kernel, DTB, and headers before the DKMS package.
Keep the Panthor kernel installed.

Install the vendor packages and our helper:

```bash
sudo apt install ./mali-valhall-g610-dkms_*.deb ./libmali-valhall-g610-g29p1_*.deb ./h96-libmali-experimental_*.deb
sudo h96-gpu-mode libmali 7.3.6-edge-rockchip64-libmali
sudo reboot
h96-libmali vulkaninfo --summary
```

The helper validates boot files and preserves previous boot links and GPU settings.
The helper selects the matching Image, initramfs, and DTB.
The helper never reboots automatically.
Installing the upstream libmali package can change the linker configuration.

Return to Panthor:

```bash
sudo h96-gpu-mode panthor 7.3.6-edge-rockchip64
sudo reboot
```

The preserved desktop experiment also uses modified Mesa 27 and Xwayland packages.
The optional `h96-libmali-desktop-experimental` package selects those exact versions.
Those desktop packages target Ubuntu 26.04 Resolute.
They are not part of standard Debian or Ubuntu images.

## Package preparation

```bash
python3 tools/packages.py support
python3 tools/packages.py libmali --fetch
python3 tools/packages.py libmali-desktop --fetch
```

Use `--upstream-dir DIRECTORY` to reuse verified downloads.
Use `tools/packages.py panvk --library FILE --source SOURCE_TREE` to package an existing ARM64 build.
The PanVK command requires a clean Git source tree and includes the source archive.
