# Update the profile

Copy README.md, assets/, scripts/, and .github/ into the root of your existing Ayushsingh0002 profile repository. The .github directory is essential and may be hidden. Do not delete the repository's .git directory.

From PowerShell in the existing clone:

```powershell
git pull --ff-only origin main
git add README.md assets/ scripts/ .github/workflows/contributions.yml SETUP.md
git commit -m "Upgrade profile design and contribution arcade"
git push origin main
```

Open the repository on GitHub, choose Actions, select Refresh contribution graphics, and choose Run workflow on main if the push did not trigger it. Enable Actions if prompted. If a push permission error occurs, check Settings > Actions > General > Workflow permissions and repository branch rules. The workflow requests contents: write and uses the built-in GitHub token, no extra secret required for public data. It refreshes daily, and preserves existing graphics if GitHub cannot supply a complete calendar.

The initial local images are placeholders, not invented statistics. Once the workflow succeeds, they are replaced with a real 12-month calendar, current and longest streak in the displayed period, 30-day activity, and an animated ladybug that consumes contribution cells. Counts reflect what GitHub makes available to the workflow; private activity may differ from your signed-in profile. GitHub may cache images. Other icons and general GitHub statistics still use external services.
