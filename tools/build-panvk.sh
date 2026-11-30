#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
set -euo pipefail
repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
work=${1:-"$repo/work/panvk"}
[[ $(uname -m) == aarch64 ]] || { echo 'Run this source build on an ARM64 Debian or Ubuntu system.' >&2; exit 1; }
for tool in git meson ninja pkg-config; do command -v "$tool" >/dev/null; done
mkdir -p "$work"
work=$(cd "$work" && pwd)
source_dir="$work/source"
jobs=${JOBS:-2}
base=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["mesa_base"])' "$repo/experiments/panvk/sources.lock.json")
patch_hash=$(sha256sum "$repo/experiments/panvk/features.patch")
patch_hash=${patch_hash%% *}
if [[ ! -e "$source_dir" ]]; then
    git clone --filter=blob:none --no-checkout https://gitlab.freedesktop.org/mesa/mesa.git "$source_dir"
    git -C "$source_dir" fetch --depth=1 origin "$base"
    git -C "$source_dir" checkout --detach "$base"
    git -C "$source_dir" apply --check "$repo/experiments/panvk/features.patch"
    git -C "$source_dir" apply "$repo/experiments/panvk/features.patch"
    git -C "$source_dir" add -A
    git -C "$source_dir" -c user.name='H96 build' -c user.email='noreply@localhost' commit -m 'Apply pinned PanVK feature patches'
    printf '%s\n' "$patch_hash" > "$work/applied-patch.sha256"
else
    [[ -f "$work/applied-patch.sha256" && $(cat "$work/applied-patch.sha256") == "$patch_hash" ]] || {
        echo 'The existing source directory has another revision. Select a new work directory.' >&2; exit 1;
    }
    [[ -z $(git -C "$source_dir" status --porcelain) ]] || { echo 'The source directory has local changes.' >&2; exit 1; }
fi
export MESA_GIT_SHA1_OVERRIDE
MESA_GIT_SHA1_OVERRIDE=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["build_revision"])' "$repo/experiments/panvk/sources.lock.json")
options=(-Dbuildtype=release -Db_ndebug=true '-Dgallium-drivers=[]' -Dvulkan-drivers=panfrost
    -Dpanfrost-kmds=panthor -Dglx=disabled -Degl=disabled -Dgles1=disabled -Dgles2=disabled
    -Dopengl=false -Dgbm=disabled -Dlibunwind=disabled -Dbuild-tests=false -Dvalgrind=disabled -Ddisplay-info=disabled)
if [[ ! -f "$work/helpers/build.ninja" ]]; then
    meson setup "$work/helpers" "$source_dir" "${options[@]}" '-Dplatforms=[]' \
        -Dllvm=enabled -Dmesa-clc=enabled -Dprecomp-compiler=enabled
fi
ninja -j "$jobs" -C "$work/helpers" src/compiler/clc/mesa_clc src/panfrost/clc/panfrost_compile
export PATH="$work/helpers/src/compiler/clc:$work/helpers/src/compiler/spirv:$work/helpers/src/panfrost/clc:$PATH"
if [[ ! -f "$work/driver/build.ninja" ]]; then
    meson setup "$work/driver" "$source_dir" "${options[@]}" -Dplatforms=x11,wayland \
        --prefix=/opt/panvk-h96 --libdir=lib/aarch64-linux-gnu \
        -Dllvm=disabled -Dmesa-clc=system -Dprecomp-compiler=system
fi
ninja -j "$jobs" -C "$work/driver" src/panfrost/vulkan/libvulkan_panfrost.so
python3 "$repo/tools/packages.py" panvk --library "$work/driver/src/panfrost/vulkan/libvulkan_panfrost.so" --source "$source_dir"
