# Publication tasks

- [x] 1. Audit builder changes, desktop profiles, graphics experiments, and redistribution terms.
- [x] 2. Create the standalone repository and pin the builder revision.
- [x] 3. Package board settings, DTSI changes, kernel options, and bootloader patches.
- [x] 4. Integrate the front panel and boot light into new images.
- [x] 5. Generate every available Ubuntu and Debian desktop profile, plus server profiles.
- [x] 6. Prepare Debian packages for the alternative PanVK and libmali experiments.
- [x] 7. Prepare release collection, checksums, manifests, and GitHub workflows.
- [x] 8. Validate installation, profiles, patches, package builds, and secret exclusions.
- [x] 9. Finish publication instructions and record remaining hardware checks.

Ten Ubuntu 26.04 images and Debian Forky minimal complete image builds.
GitHub publication follows the checklist below.

## GitHub publication

- [x] 1. Check repository access, files, and existing licences.
- [x] 2. Complete English and Russian build instructions.
- [x] 3. Add licence texts and contribution templates.
- [x] 4. Run local validation and check publication files.
- [x] 5. Push main and configure the GitHub repository.
- [x] 6. Check GitHub Actions.

Repository publication is complete.
GitHub Actions passes for commit `606dd6e4088f6ef298cd41f04a82bc672493d198`.
A fresh GitHub clone passes the installation check against the pinned builder.
The graphics experiment release is public. Image and kernel releases remain deferred.

## Graphics experiment release

- [x] 1. Select and verify graphics packages and corresponding sources.
- [x] 2. Prepare and verify the release manifest and checksums.
- [x] 3. Upload the prerelease and verify GitHub assets.

Published: [experiments-v0.1.0](https://github.com/relil/h96-max-v58-armbian-unofficial/releases/tag/experiments-v0.1.0).
The prerelease contains 12 graphics packages and three corresponding source archives.
All 25 GitHub assets match local checksums.
GitHub Actions passes for release commit `9617893e28f537c679e33b9a071fc3773fe622f1`.

## Completed preparation

Date: 2026-11-30.
Repository: relil/h96-max-v58-armbian-unofficial.
Validation covers 46 profiles, 114 desktop tiers, and 128 kernel options.
The package directory contains 13 graphics and runtime packages.
The prepared release also collects historical builder packages and corresponding sources.

## Deferred work

- Publish kernel packages and images after the user's request.
- Build desktop and server images.
- Boot each new image and validate its desktop session.
- Build and boot the new libmali kernel package family.
- Validate automatic media user selection in a fresh image.
- Test boot-light behaviour after a complete reboot.
- Test bootloader USB order on hardware.

## MaskROM recovery

- [x] 1. Inspect installed firmware, reboot support, and Recovery button ADC values.
- [x] 2. Add the board DTSI and a board-specific U-Boot button fix.
- [x] 3. Compile and check the DTB, control DT, SPL, and U-Boot image.
- [x] 4. Test software recovery on hardware; confirm `Maskrom` with rkdeveloptool.
- [x] 5. Test cold-start button recovery on hardware.
- [x] 6. Document commands, limitations, and recovery artifacts.

## Infrared remotes

- [x] 1. Inspect the receiver, pinmux, and kernel options.
- [x] 2. Extract vendor tables and add common remote profiles.
- [x] 3. Add kernel options, keymaps, and automatic loading to every image profile.
- [x] 4. Validate DTB, scancode conversion, all 17 profiles, and automatic loading.
- [x] 5. Install support on the test unit and document hardware limits.

Physical button and cold-start tests remain pending. No remote is available.

## First-boot board support

- [x] 1. Audit builder state and existing board services.
- [x] 2. Add persistent controls for IR, the front panel, and the boot light.
- [x] 3. Integrate controls and feature flags into every image profile.
- [x] 4. Update both local builders; preserve five legacy files and replaced payloads.
- [x] 5. Validate 16 tests, eight overlay cases, runtime controls, and first-boot integration.
- [x] 6. Publish changes and updated GitHub instructions.

First-boot support is public in commit `a335b181d8ea6c21bb4cf3072110c3be536a9634`.
[GitHub Actions passes](https://github.com/relil/h96-max-v58-armbian-unofficial/actions/runs/46484294481).

## User overlays

- [x] 1. Archive the former DTSI sources and DTB patches.
- [x] 2. Add four DTBO files and automatic activation.
- [x] 3. Preserve feature controls and retire installed DTB patches safely.
- [x] 4. Validate overlays against base DTBs and staged images.
- [x] 5. Update both builders, packages, and GitHub instructions.

Validation passes: 29 published tests, 15 overlay cases, and staged installation of support package 1.1.0.
Both builders contain 84 support files and pass profile checks.
The test unit remains unchanged. A new image boot remains untested.

## Local image builds

- [x] 1. Preserve local automation outside Git.
- [x] 2. Remove image build workflows and their release workflow from the published tree.
- [x] 3. Remove bulk build instructions.
- [x] 4. Disable the GitHub workflows and publish the changes.

GitHub retains support validation. Image builds run locally.

## Forky package compatibility

- [x] 1. Confirm eleven failures share the unavailable `iotop` package.
- [x] 2. Select `iotop-c` for standard and desktop profiles.
- [x] 3. Validate eight aggregation cases and all 98 standard rootfs packages with ARM64 APT.
- [x] 4. Update both builders and publish the compatibility files.
- [x] 5. Stop the retry at the user's request.

The original run retains all ten Ubuntu images and the Debian Forky minimal image.
Image builds remain stopped at the user's request.
Fresh image boot tests remain pending.

## Debian Cinnamon image fix

- [x] Find the failure after successful Cinnamon installation: Docker cannot access the free loop device.
- [x] Patch loop allocation and update the local builder.
- [x] Reproduce the failure and verify the patch with a temporary read-only file.
- [x] Complete static checks and publish the fix. Do not start an image build.

## Debian Cinnamon release addition

- [x] Verify the completed image, matching kernel packages, and XZ integrity.
- [x] Add Cinnamon to release v2026.12.02 and update both release notes.
- [x] Verify 22 unique images, 35 assets, and matching GitHub SHA256 digests.
- [x] Update release counts and build status in both READMEs.

Existing binary assets and the release tag remain unchanged. No image build runs during publication.
