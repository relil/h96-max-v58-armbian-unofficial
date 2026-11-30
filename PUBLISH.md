# Publish the repository

The public repository is `relil/h96-max-v58-armbian-unofficial`.
The local `origin` points to that repository.
Commit changes before pushing.

Run from this repository:

```bash
git status --short
python3 tools/validate.py
python3 -m unittest discover -s tests -v
git push -u origin main
```

The initial preparation keeps binaries under the ignored `dist/` directory.
Upload release assets with the commands in [RELEASES.md](docs/RELEASES.md).
The release tool creates a draft.
Mark experimental package releases as prereleases after reviewing the draft.
Image builds remain deferred.
