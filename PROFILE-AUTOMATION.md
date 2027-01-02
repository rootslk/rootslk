# RootSLK profile automation

## What the profile automation maintains

The owner-approved original banner, profile identity, contact badges, local tech-stack tiles (95 separate SVGs organized in eight two-group rows), biography, public demo project showcase and nature footer are preserved. The previous broken duplicate footer image was removed; the actual approved footer remains. The optimized local activity dashboard now shows public repository/follower/star counts, primary language counts, verified native achievements, and the titles of up to three published engineering notes. Light and dark SVGs are self-contained static images. GitHub's native contribution graph is the sole contribution calendar; no generated or third-party contribution totals, streaks or heatmaps remain in the README. The previous static achievement labels are replaced by verified live labels in the generated dashboard and a direct native GitHub achievements link.

The [icon catalog](assets/profile/tech-icons/INDEX.md) lists all 95 stand-alone assets, their two-group row assignments and symbolic tiles. Original composite row sources remain unchanged. Run `python -B scripts/extract_tech_icons.py` to verify exact reproduction; use `--write` only after an approved row change.

The repo-local [gh-profile skill](.agents/skills/gh-profile/SKILL.md) covers profile maintenance from audit to release. Its [feature coverage](.agents/skills/gh-profile/references/feature-coverage.md) and [validation and recovery](.agents/skills/gh-profile/references/validation-recovery.md) references document the comparison against the public reference repo, operational boundaries and troubleshooting. These are original, task-specific instructions rather than a third-party skill copy. See README for the visible profile.

## Sources and metric meanings

- Public unauthenticated GitHub REST endpoints: owner account, bounded owned public repo pagination. Public repo and follower counts are validated; all stars are summed for owned public repos; primary languages count owned non-fork public repos, not committed lines or expertise. No private repo data, personal access token, cookies or additional credentials.
- GitHub native contribution graph: the authoritative graph is supplied by GitHub on the profile page, outside the README. Counts depend on visibility and viewer access. The refresh does not fetch the contribution calendar or repeat counts or streaks.
- Public native achievements HTML: checks the account and route before accepting labels attached to the matching account achievement links. No guessed award names, thresholds or trophy scores.
- Public RSS at `https://rootslk.github.io/rss.xml`: validates feed identity, rejects DTD/entity declarations, accepts only on-site article links and uses up to three published titles. An empty valid feed is normal; nothing is published by the workflow.
- Existing provider-backed profile views, followers/stars and project badges remain. Views are not verified unique visitors. Four original analytics images (summary statistics, languages by repository, languages by commit, Sri Lanka commit-hour distribution) remain with explicit provider-scope labels. External totals from those cards are cached estimates, not total native contributions. Never misrepresent these as usage time or comprehensive private contribution analysis.

The public GitHub achievements HTML format is not a stable API contract; markup can change. Every new source is narrowly allowlisted, redirects denied before contact, response type checked, response size and timeout bounded. If a source is unavailable, malformed, stale or contradictory, the generation fails before committing; the previous committed images remain. No periodic polling by a local assistant, new tracking or paid APIs. No data is fetched from private projects.

## Test and operate

```text
python -B -m unittest discover -s scripts -p "test_*.py"
python -B scripts/refresh_profile.py
git diff --check
```

The first command is offline. The second requires Internet access only to the allowed public endpoints. Generated SVGs are verified before writing; both variants need to be rendered on GitHub for complete visual verification. Review exact files/diffs before pushing. The feature branch has read-only PR/push validation; the writer is skipped intentionally. On default branch after owner approves merging, the writer runs at 00:23 UTC / 05:53 Sri Lanka time, or via manual workflow dispatch. GitHub may delay scheduled runs or disable them after prolonged inactivity. It uses standard free public hosted runners, pinned official checkout, validates independently, and only stages `assets/profile/generated/dashboard-light.svg` and `dashboard-dark.svg`. A normal git push respects protections/concurrent changes; no force-push. No new account secrets, billing or subscription changes.

Owner-requested pre-cleanup backup tag: [profile-before-contribution-cleanup-20270102](https://github.com/rootslk/rootslk/tree/profile-before-contribution-cleanup-20270102), dereferencing to main `4b4ad3ecb3da284afb432870f5de68e52da4bcc3`. Preserve this tag.

Owner-requested pre-automation backup tag: [profile-before-automation-20270102](https://github.com/rootslk/rootslk/tree/profile-before-automation-20270102), dereferencing to original main `400b4d81bf9c35b975985c364e6b480e9025dcf8`. Do not overwrite the tag. A merge is a separate owner decision. If the workflow is not desired after merge, disable the specific workflow or revert the reviewed feature via normal PR; never reset main or move tags destructively.

Reference repo: [nooblk-98/nooblk-98](https://github.com/nooblk-98/nooblk-98). Official references: [GitHub REST API](https://docs.github.com/en/rest), [workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows), [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage). No reference personal details, assets, README or workflow code copied.