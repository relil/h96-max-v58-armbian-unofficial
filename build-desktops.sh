#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
set -euo pipefail

repo=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
builder=.
dry_run=no
if [[ ${1:-} != --dry-run && $# -gt 0 ]]; then
    builder=$1
    shift
fi
if [[ ${1:-} == --dry-run ]]; then
    dry_run=yes
    shift
fi
if [[ $# -gt 0 ]]; then
    echo "Usage: $0 [BUILDER] [--dry-run]" >&2
    exit 2
fi
builder=$(cd -- "$builder" && pwd)

proxy_file=${H96_PROXY_FILE:-"$repo/.env.proxy"}
if [[ -f $proxy_file ]]; then
    # shellcheck disable=SC1090
    source "$proxy_file"
fi

profile_list=$(python3 - "$repo/profiles.json" <<'PROFILE_PY'
import json
import sys
profiles = json.load(open(sys.argv[1]))
for distribution, release in [('ubuntu', 'resolute'), ('debian', 'forky')]:
    selected = [p['id'] for p in profiles
                if (p['distribution'], p['release']) == (distribution, release)]
    if not selected:
        sys.exit('Missing profiles for ' + distribution + ' ' + release)
    print('\n'.join(selected))
PROFILE_PY
)
mapfile -t profiles <<< "$profile_list"
stamp=$(date -u +%Y%m%dT%H%M%SZ)-$$
options=(
    "EXTRA_ROOTFS_NAME=-h96-$stamp"
    "MAKE_FOLDERS=h96-$stamp"
    H96_IR=yes H96_FRONT_PANEL=yes H96_BOOT_LIGHT=yes
    H96_GPU_OVERCLOCK=no H96_LIBMALI_KERNEL=no
)

if [[ $dry_run == yes ]]; then
    "$repo/install.sh" "$builder" --dry-run
else
    mkdir -p "$builder/output"
    exec 9> "$builder/output/h96-batch.lock"
    if ! flock -n 9; then
        echo 'Another H96 batch is running.' >&2
        exit 1
    fi
    "$repo/install.sh" "$builder"
fi

for profile in "${profiles[@]}"; do
    "$repo/build.sh" "$builder" "$profile" "${options[@]}" --dry-run > /dev/null
done
printf 'Validated %s profiles.\n' "${#profiles[@]}"
if [[ $dry_run == yes ]]; then
    printf '%s\n' "${profiles[@]}"
    exit 0
fi

directory="$builder/output/h96-batch/$stamp"
mkdir -p "$directory"
printf 'profile\texit_code\tlog\n' > "$directory/results.tsv"
printf 'Batch results: %s/results.tsv\n' "$directory"
failed=0
for profile in "${profiles[@]}"; do
    printf '\nBuilding %s\n' "$profile"
    log="$directory/$profile.log"
    if "$repo/build.sh" "$builder" "$profile" "${options[@]}" 2>&1 | tee "$log"; then
        status=0
    else
        status=$?
        failed=$((failed + 1))
    fi
    printf '%s\t%s\t%s\n' "$profile" "$status" "$log" >> "$directory/results.tsv"
done
printf '\nCompleted %s profiles. Failed: %s.\n' "${#profiles[@]}" "$failed"
printf 'Results: %s/results.tsv\n' "$directory"
printf 'Images: %s/output/images/h96-max-v58/h96-%s/\n' "$builder" "$stamp"
[[ $failed -eq 0 ]]
