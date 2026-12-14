# Install profile V3

Copy README.md, assets/, scripts/ and .github/ into your existing profile repository (including the hidden .github folder). This version removes the separate GitHub statistics, streak, top languages and activity chart. It preserves your existing banner, About Me, skills and transitions.

From the existing repository in PowerShell:

```powershell
git pull --rebase origin main
git add README.md assets/ scripts/ .github/ SETUP.md
git rm --ignore-unmatch assets/streak.svg assets/activity.svg
git commit -m "Simplify profile and add bug arcade"
git push origin main
```

Then open Actions > Refresh bug arcade > Run workflow > main > Run workflow. If needed enable Actions in the repository settings. The workflow needs permission to write repository contents. It updates daily and uses the workflow token for GitHub GraphQL, with a public contribution calendar fallback. No personal access token is included or required for the fallback. If fetching fails, the existing preview/image remains intact; check the workflow log.

The included animation is a labeled sample preview, replaced by your actual contribution data after a successful run. The bug animation is automatic, not keyboard-controlled, and does not alter real contributions. GitHub profile READMEs do not run arbitrary JavaScript.

The new profile views badge uses Komarev (https://github.com/antonkomarev/github-profile-views-counter). It measures badge requests/views, not unique visitors; earlier counts from another service may not transfer. Rendering depends on the external service and GitHub's image cache.

GitHub's built-in contribution calendar is managed by GitHub; this update removes only the extra charts in your README.
