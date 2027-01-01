# Validation and recovery playbook

## Before updating

Record exact baseline default branch SHA, branch SHA, draft PR state, public visibility and any owner-approved safety tag. Compare the branch against the default branch and identify modified sources and generated output. Never publish a new email, employer project, access token, usage record or private repo metadata. When a separate branch is requested, do not alter main. The present backup tag is `profile-before-automation-20270102` (the commit preceding the profile automation). Verify its dereferenced remote commit before citing it.

## Offline testing

Run from repo root:

```text
python -B -m unittest discover -s scripts -p "test_*.py"
git diff --check
git status --short
```

The fixtures cover count bounds, duplicate/missing calendar days, tooltip date consistency, stale date, completed vs unfinished zero-day streak, public account/owned repository guards, malformed XML text, endpoint allowlist/redirect denial, verified achievement labels, and public blog link restrictions. Integrity checks confirm links and generated assets. A passing unit test does not prove that GitHub's live source is reachable or the final profile looks correct.

## Live public snapshot

Run `python -B scripts/refresh_profile.py` only in a reviewed clone with public Internet access. It should succeed without asking for credentials. Inspect each expected SVG, ensure XML parses, source dates are contiguous and current enough, and verify total daily contributions against displayed data. Use the calendar date and fetched UTC date, not today's local date as a claim about the source. Both modes should have identical public content and different contrast colors. RSS entries must already be published; an empty feed is normal. If a private/unrelated repo or unknown redirect is detected, stop. No retry with broader token.

Check local image path validity, preexisting external image Content-Type and body for rate-limit/error placeholders (do not fetch visitor counter to manufacture views), public project links, and native achievement link. A public view must use GitHub's actual rendering; local SVG XML validity does not prove the GitHub proxy animates it. Inspect the PR branch README in light/dark and narrow/wide layout where available. Report any sample-only or unverified rendering.

## GitHub actions and security

Read the workflow carefully. Verify the exact pinned checkout commit, conditional public repository writer, main-only schedule/dispatch, read-only PR validation and two-path stage allowlist. Check tests triggered on changes to skills, docs, scripts, generated assets, README and workflow. Source data is collected without tokens. Do not add arbitrary shell interpolations from source data. Do not use a PAT or external package registry when the script uses standard library. No secret edits, billing changes or paid subscriptions.

Push only the feature branch. Record both push/PR CI outcomes and head SHA. A skipped refresh job is intentional until the workflow reaches main. After explicit merge approval, verify the first scheduled/manual run, exact output files, failed or delayed source conditions and unchanged non-generated profile content. Do not claim schedule execution merely because syntax tests pass.

## Common failures and response

| Failure | Diagnosis and response |
| --- | --- |
| Profile not shown | Verify public username repo, root README on default branch and that branch preview is not being confused with live profile. |
| Old image remains visible | GitHub image caches may lag. Verify exact generated blob and run time first; do not churn URLs or create fake commits. |
| Missing/broken image | Validate tracked relative path/case. Replace broken duplicate with an already-approved asset or remove only the broken reference; review branch. |
| Source 403/429 | Public API rate limit, source outage, or network restriction. Stop and preserve committed dashboard; no aggressive retries or PAT. |
| Calendar/award/feed parse refusal | Verify actual public source format, add sanitized fixtures; improve parser through reviewed PR. Never treat failed parsing as zero activity. |
| Script completes but invalid XML | Reject and preserve old committed SVGs; run final XML parsing, test invalid source text and check both themes. |
| Write job skipped | Expected on feature pushes and PRs. Verify default branch and event, do not widen trigger to make it run. |
| Push fails | Respect branch protections/concurrent edits; rebase or review normally, no force-push. |
| Workflow disabled | GitHub may disable inactive scheduled jobs. Inspect repository settings and reactivate only when user wants the workflow operating. |
| Mobile/theme issues | Inspect actual GitHub preview; avoid fixed-width multiple panels and remove redundant widgets. |
| External cards fail | Confirm HTTP response and no error placeholder; maintain local dashboard as source of truth and label external estimates. |

## Rollback

The immutable pre-automation tag preserves original profile assets and README. Confirm with GitHub before using it. A tag is not permission to merge, force reset, delete branches or change visibility. If the automation itself needs removal after merge, propose reverting the reviewed feature commits or disabling the specific workflow, using the tag to confirm original layout. A later reviewed branch can restore selected content without losing unrelated newer changes.
