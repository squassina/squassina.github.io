# PNG screenshot fix — project pages

This bundle fixes the two project-page screenshots that were still stored/referenced as WebP.

## Files

- `assets/img/projects/agent-flow/agent-configuration.png` — the latest user-supplied Agent Flow capture, preserved at 1690 × 1381 px.
- `assets/img/projects/techjobscout-lite/candidate-profile.png` — existing Candidate-step crop, preserved at 720 × 540 px.
- `apply.sh` — installs both PNG files, updates PT/EN image paths and the screenshot manifest, removes the old WebP assets, and runs `git diff --check`.

## Apply

Extract this folder into the repository checkout, then run from anywhere inside that checkout:

```bash
bash /path/to/agent-flow-png-fix/apply.sh
```

The script only runs on `feat/executive-website-refresh`. It does not commit, push, create a PR, or touch `master`.

After reviewing the changes:

```bash
git status --short
git diff --check
git add projects.md projects_en.md assets/img/projects
git commit -m "assets: use PNG project screenshots"
git push origin feat/executive-website-refresh
```

**Privacy note:** The TechJobScout capture contains the real name and CV-derived profile details already visible in the supplied screenshot. Review or replace those details before making the website public.
