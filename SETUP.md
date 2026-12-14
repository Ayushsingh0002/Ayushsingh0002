# Install profile V4

First finish any existing rebase and ensure `git status` is clean. In the existing local profile repository, run `git pull --rebase origin main` BEFORE copying the new files. If a rebase is already in progress, resolve it first; do not start another pull.

Copy README.md, SETUP.md, assets/, scripts/ and .github/ from this ZIP into the existing repository, replacing matching files. Then run:

```powershell
git add README.md SETUP.md assets/ scripts/ .github/
git commit -m "Add most used languages and four-direction bug arcade"
git pull --rebase origin main
git push origin main
```

If a rebase conflict occurs, stop and check `git status`; do not force push. GitHub Actions may have generated new SVGs meanwhile.

Open Actions > Refresh bug arcade > Run workflow > main > Run workflow. The workflow also triggers automatically when its script or configuration changes and refreshes daily. It needs repository contents write permission. Both graphics are stored inside your repository; no external image-hosting service is needed for them. No personal API token is included. The supplied bug image is a labeled demo; the language card displays a pending message until actual data arrives. A failed data request preserves the previous graphic. The language card measures code bytes in your public non-fork repositories (excluding the profile repository), not coding time or skill level. The animated bug travels vertically and horizontally, turns at adjacent squares, and automatically replays. It does not modify real contributions and is not keyboard controlled.

The existing third-party profile view badge and skill icons are unchanged. GitHub's built-in contribution calendar is not controlled by this README.
