# Third-party notices

Our scripts use GPL-2.0-or-later. Read `LICENSE`.
Device Tree sources retain their GPL-2.0-or-later or MIT licensing choice. Read `LICENSES/MIT.txt`.
The Armbian catalog retains GPL-2.0 licensing and upstream comments.
Mesa files retain their individual licences and copyright notices.
The PanVK package includes Mesa licences and a complete modified source archive.
The ARM libmali licence remains inside the unmodified upstream package.
The kbase package includes its source and GPL notices.

| Component | Source |
|---|---|
| Armbian Builder | https://github.com/armbian/build |
| Desktop catalog | https://github.com/armbian/configng |
| Linux | https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git |
| U-Boot | https://github.com/u-boot/u-boot |
| Mesa | https://gitlab.freedesktop.org/mesa/mesa |
| PanVK feature patches | https://github.com/zenithblue-oss/panvk-kbase-android |
| PanVK fixes | https://github.com/Hi5808/steamos-mainline |
| kbase and kernel patches | https://github.com/ginkage/mali-dkms |
| libmali packages | https://github.com/ginkage/libmali-rockchip |
| libmali desktop Mesa | https://github.com/ginkage/mesa-cix |
| libmali Xwayland | https://github.com/ginkage/xserver |

IR data comes from the original Android DTS and the pinned V58 BSP DTB.
`board/ir/sources.lock.json` records checksums and the vendor decoder revision.
Additional remote maps come from the distribution ir-keytable package.
Those maps retain their upstream Linux licences.

Exact revisions and checksums appear in the lock files.
`experiments/libmali/desktop-sources.lock.json` records source archives for the upstream Mesa and Xwayland packages.
