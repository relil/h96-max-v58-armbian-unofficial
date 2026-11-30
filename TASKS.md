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

Image builds remain deferred at the user's request.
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
