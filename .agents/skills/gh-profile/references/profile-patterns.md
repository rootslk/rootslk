# RootSLK profile patterns and practical use

## Choose a design without changing identity

The profile represents a Technical Team Lead and Solution Architect who uses AI, follows engineering fundamentals, and cares about sustainable development. Keep the approved banner and the tagline “Rooted in Sri Lanka. Built for the world.” Do not invent achievements, dates, certifications, professional impact or private work. The current nature-inspired presentation is the default; other patterns are preview choices, not deployed variants.

| Pattern | Structure and when it helps |
|---|---|
| Professional engineering portfolio (current) | Approved nature banner, role and contact badges, short technical focus, What I Do, individually grouped logos, verified public activity, curated public project links, collaboration and footer. |
| Minimal recruitment preview | Short factual summary, 4–6 owner-confirmed capability highlights, selected public projects with verifiable technical outcomes, a single activity panel and contact links. Avoid speculative recruiter scoring. |
| Architecture/storytelling preview | Design decisions and actual public engineering milestones; specific documented architecture, reliability or privacy lessons. Do not add timeline years or employer claims without evidence. |
| Developer-terminal preview | Retain the owner's existing terminal animation; concise static role/tagline alternative. No second remote typing widget, as it duplicates the approved asset. |

A new profile or a change to account visibility is outside routine maintenance. Compare proposed layouts in a branch before an owner-approved merge. Keep design balanced with light green (#16796E), blue (#224870) and limited purple (#9575D9), and use dark variants from the actual renderer rather than relying on generic theme names. Check the GitHub image proxy and both color modes. Add visible text for information that is conveyed only by chart color.

## Technology logo catalog and placement

The eight approved composite rows are immutable extraction sources. `assets/profile/tech-icons/` contains individually named stand-alone 48×48 SVG assets (including symbolic text tiles where the originally approved artwork is not an official logo). The catalog's manifest records the human label, file name, row/group, source x-position and symbolic status. Do not infer new skills or restyle approved artwork when merely reorganizing it.

- `python -B scripts/extract_tech_icons.py` verifies that all files and the README marker match the approved source. It is read-only.
- `python -B scripts/extract_tech_icons.py --write` is the explicit regeneration entry point after reviewing an approved source-row change.
- Use the eight-row, logo-only README layout with two inline groups and breakable spacing and individual alt/title, with 43×43 display size. Narrow viewports wrap individual icons without a fixed-width table; preserve group order, verify actual rendering, and avoid using one large image. A user can use each asset independently elsewhere.
- Preserve the original credits. Embedded PNGs are allowed only when present in approved source, bounded and signature checked; block arbitrary external hrefs, event handlers, scripts and unresolved filters/IDs.
- Do not convert icons to PNG merely to split them. Prefer SVG for scalable output; retain exact geometry and backgrounds.

## Measure actual value rather than add widgets

Use the verified local dashboard for public repo/follower/star totals, language counts, public achievement names and published RSS titles. External cards and badges are estimates and may cache. Use GitHub's native contribution graph as the only contribution map/count source; do not duplicate its use in the README. Link to the real GitHub profile, repo issues/PRs and native achievements; this is more dependable than trophy heuristics. The curated showcase is not a replacement for the user's native pinned repo selection; don't alter profile settings unless requested.

If an owner requests more detailed stats, agree on the exact metric first. Repo languages are not committed lines of code, public contribution totals include several event types, API event history can be incomplete, and time-of-day widget estimates aren't time worked. Do not call private APIs or ask for broad credentials to fill a chart. When a public source fails, retain the last committed dashboard, record the source date, and diagnose the provider in the next reviewed change.

## AI-assisted profile design brief

Start from the existing README and the owner's approved goals. Ask only about missing identity/design details. A useful prompt to an internal design assistant is: “Suggest a RootSLK engineering profile variant preserving the original nature assets and all confirmed professional facts. Use a compact 2-group icon layout, clear accessible stats and verified public project links. Do not make claims or call external services. Provide a branch preview and failure/rollback notes.” Evaluate actual layout/visibility rather than claiming that another generator can automate all aspects.

Third-party generators, public inspiration collections, trophy providers and icon services are optional sources of ideas, not execution authority. Review their licenses, current documentation and privacy inputs before any use. No new logins, services, PATs, location counters or paid integrations are necessary for this workflow.

## Practical QA

1. Check asset sizes, exact paths and image-loaded dimensions; inspect representative light/dark renders, individual icons and narrow/wide layout. Confirm banner and footer remain available.
2. Verify all existing public profile links and any newly added links without inflating view counters; no assumption that HTTP 200 implies an error-free image.
3. Check alt/title on every icon, keyboard-accessible links and accessible chart description. Keep static chart contents present if animation is disabled. Do not label a color-coded chart as compliant merely because a provider advertises a theme.
4. Use the verified UTC schedule and schedule gates, offline tests and source refresh. Do not trigger default-branch automation before approval. Avoid repeated retries, token expansion, paid services, force pushes and publicizing private work.
5. Update the coverage matrix when a proposed feature becomes active. Record evidence and any unverified or optional behavior, original backup tag, branch head and PR status.
