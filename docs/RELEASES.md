# Release preparation

Commit support changes before preparing a release.
Keep DEB packages and images outside Git history.
The release tools preserve upstream packages and their licences.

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
Image collection includes batch directories under `output/images/h96-max-v58/`.
Check batch results before selecting images for publication.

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
`Build selected profiles` runs only through manual dispatch.
Register a Linux runner with the `h96-builder` label and Docker access.
The runner needs Git, Python, python3-yaml, GitHub CLI, and enough storage for the selected images.
Each matrix job creates a separate builder directory.
The workflow retains its build directories for inspection.

`Prepare draft release` imports artifacts from the selected completed build run.
The workflow checks out that build's support revision.
The workflow creates a draft and leaves publication to the maintainer.
