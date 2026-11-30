# Publish the repository

Create an empty GitHub repository named `relil/h96-max-v58-armbian-unofficial`.
Choose the repository visibility in GitHub.
The local `origin` points to that repository.

Run from this repository:

```bash
git status --short
git push -u origin main
```

The initial preparation keeps binaries under the ignored `dist/` directory.
Upload release assets with the commands in [RELEASES.md](docs/RELEASES.md).
The release tool creates a draft.
Image builds remain deferred.
