# Release preparation

Commit support changes before preparing a release.
Keep DEB packages and images outside Git history.
The release tools preserve upstream packages and their licences.

## Image release v2026.12.02

[Download the image release](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/tag/v2026.12.02).
The release contains ten Ubuntu 26.04 images and eleven Debian Forky images.
Debian Forky Cinnamon is absent because its build fails.
Each profile appears once. The newest successful build replaces older copies of the same profile.
SHA256 checks and XZ integrity checks cover the selected images.

The release includes MiniLoader, Linux 7.3.6 packages, U-Boot v2026.10, and corresponding source archives.
Kernel packages include the image, DTB, kernel headers, and userspace headers.
Desktop DEB packages and graphics experiments remain outside this release.
The manifest records selected builds, excluded duplicates, and file checksums.
Fresh image boot tests remain pending. The release carries the prerelease flag.

## Graphics experiments only

```bash
python3 tools/release.py prepare experiments-v0.1.0 --experiments-only
python3 tools/release.py verify dist/releases/experiments-v0.1.0
python3 tools/release.py draft dist/releases/experiments-v0.1.0
```

This selection includes PanVK, libmali, the desktop experiment, corresponding sources, and provenance.
The selection excludes board services, kernels, bootloaders, firmware, and images.
The tool checks package and source checksums against metadata and lock files.
Release filenames replace `~` with `.` because GitHub changes that character during upload.
Package versions remain unchanged. The manifest records original filenames.
Mark the reviewed draft as a prerelease before publication.

## Collect a new build

```bash
python3 tools/stage-builder.py ../armbian-build --images
python3 tools/export-source.py ../armbian-build/cache/sources/linux-kernel-worktree/7.3__rockchip64__arm64 \
  dist/sources/linux-h96-source.tar.gz --label linux-h96
python3 tools/export-source.py ../armbian-build/cache/sources/u-boot-worktree/u-boot-h96-max-v58/v2026.10 \
  dist/sources/u-boot-h96-source.tar.gz --label u-boot-h96
python3 tools/release.py prepare v0.1.0
python3 tools/release.py verify dist/releases/v0.1.0
```

Export the libmali kernel from its `7.3__rockchip64-libmali__arm64` source directory when distributing that variant.
Source archives include tracked changes, additional source files, and the kernel configuration.
The release also includes a snapshot of this support repository.
Image collection includes subdirectories under `output/images/`.
Check each image before publication.

The manifest records versions, package fields, checksums, source references, and artifact categories.
The tool splits files larger than 1900 MiB into numbered parts.
GitHub limits each release asset to less than 2 GiB.

Verify and restore split downloads:

```bash
sha256sum -c SHA256SUMS
cat IMAGE.img.xz.part* > IMAGE.img.xz
```

Compare the restored image checksum with `split_files` in `MANIFEST.json`.

## Create a draft

Authenticate GitHub CLI, then run:

```bash
python3 tools/release.py draft dist/releases/v0.1.0
```

The command creates a draft release in `relil/h96-max-v58-armbian-unofficial`.
The command uploads prepared assets. Publish the draft after reviewing the results.

## Existing artifacts

The current preparation includes historical kernel and bootloader source archives.
Historical kernel packages predate the latest HDMI audio and front panel additions.
Use `prepare LABEL --builder DIRECTORY --historical` to mark those old packages explicitly.
Existing images remain excluded unless `--images` is requested.

## GitHub Actions

`Check support files` runs static checks on pushes and pull requests.
Build images locally. Prepare and upload releases with the commands above.
