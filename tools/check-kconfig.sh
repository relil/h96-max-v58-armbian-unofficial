#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
kernel=$(realpath "${1:?Specify the patched kernel source}")
work=$(realpath -m "${2:?Specify a new work directory}")
mkdir -p "$work"
[[ ! -e "$work/.config" ]] || { echo 'Select a new work directory.' >&2; exit 1; }
cp "$repo/payload/userpatches/linux-rockchip64-edge.config" "$work/.config"
source "$repo/payload/config/boards/h96-max-v58.conf"
opts_y=(); opts_m=(); kernel_config_modifying_hashes=()
custom_kernel_config__zz_h96_v58_devices
for option in "${opts_y[@]}"; do "$kernel/scripts/config" --file "$work/.config" --enable "$option"; done
for option in "${opts_m[@]}"; do "$kernel/scripts/config" --file "$work/.config" --module "$option"; done
export srctree="$kernel" SRCARCH=arm64 ARCH=arm64
export CC=${CC:-aarch64-linux-gnu-gcc} LD=${LD:-aarch64-linux-gnu-ld} PAHOLE=${PAHOLE:-pahole}
export PAHOLE_VERSION
PAHOLE_VERSION=$("$kernel/scripts/pahole-version.sh" "$PAHOLE")
cd "$work"
"$kernel/scripts/kconfig/conf" --olddefconfig "$kernel/Kconfig"
