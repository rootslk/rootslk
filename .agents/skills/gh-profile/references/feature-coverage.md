# Feature coverage and integration decisions

Comparison source: the reference repository `nooblk-98/nooblk-98`, main, `.agents/skills/gh-profile/SKILL.md` blob `26fca4dd25608fb6668220f6d68fa1fabaaefef0`. The reference was 1,260 lines / 39,161 Unicode characters, with broad beginner-to-advanced tutorials, examples and service integrations. RootSLK previously had 16 lines of narrowly scoped maintenance instructions. Length alone is not feature completeness. This is an original implementation and skill; no reference personal data, README, asset, workflow, or external skill instructions are copied or executed. Consult current official docs rather than stale third-party snippets.

| Reference capability | RootSLK status and decision |
| --- | --- |
| Profile creation/setup and basic/intermediate/advanced usage | Existing public profile verified. Skill describes correct entry point, review and recovery; no duplicate repository. |
| Themes, minimalist/professional/storytelling/recruitment templates | Established user-selected nature/futuristic identity preserved. Skill supports new preview designs without inventing professional claims. |
| GitHub stats (stars, followers, public repos, contributions) | Active local renderer; exact public source and bounded collection. |
| Streak and contribution heatmap | Active local renderer; corrected completed-day handling and shown range. Preserve original external streak and heatmap cards separately. |
| Snake animation and typing SVG | Original animated contribution trail and approved existing terminal GIF; no copied SVG/GIF or third-party snake action. Static map remains usable. |
| Repository language charts and commit-language/time-of-day metrics | Primary language counts are independently generated; all four original summary/repository-language/commit-language/time cards are external cached estimates and separately checked. Not claims of time spent or expertise. |
| Profile trophies and GitHub achievements | Native public award labels generated from actual achievement page; link to native achievements, not speculative trophy heuristic or gameable earning examples. |
| Visitor counter and follower/star badges | Existing approved providers; views are estimates. No geographic tracking, visitor counter inflation or added identity tracking. |
| Tech stack badges and logos | 95 standalone tiles extracted from the eight owner-approved row SVGs, accessible individual alt/title, deterministic catalog and original credits. No automated inference from repos. |
| Featured project repository cards | Curated approved public projects retained; dynamic live star badges and links. No private projects or automatic broad republication. |
| Blog/RSS updates | Renderer reads verified public RootSLK RSS feed, validates site and item links, renders up to 3 titles. Empty feed correctly means no articles currently published. |
| WakaTime, LeetCode, Spotify | Optional, not configured: require owner confirmation, free scope, current official provider API and minimal credentials. Examples in reference do not establish functionality; one Spotify example uses a WakaTime action. Do not copy it. |
| AI profile generators/templates | Skill provides safe original customization guidance; avoid arbitrary generators requiring profile tokens. |
| Actions, scheduling, Python automation | Pinned checkout, Python standard library, read-only CI, default-branch-only scheduled writer, exact output allowlist; no unpinned external actions. |
| Optimization and rate limits | Bounded unauthenticated requests, no new paid services, no secret/PAT, no redirects, no repeated retries. |
| Security/accessibility/mobile | Source allowlisting, data consistency, valid SVG, themes, alt text, reduced-motion mode, branch preview and manual visual checks. |
| Troubleshooting and rollback | Documented verification, local asset repair, source failure diagnosis, tag-based rollback without destructive history operations. |

## Provider decisions

- The reference workflow runs a third-party snake action and commits broad asset globs. RootSLK's original renderer creates only two files, does not fetch private data, and verifies exact generated content. We intentionally do not install the upstream `gh-profile` external package or invent a skills-lock hash; this is a repo-local authored skill.
- GitHub REST is the primary structured public source. GitHub calendar and achievement pages use public HTML whose markup can change and are treated as unstable, read-only sources; parsing fails closed. Do not silently switch providers or scrape private pages.
- The reference's generic "how to earn" achievement descriptions and templates aren't proof. Verify actual public achievement labels and make no false metrics claims.
- No new services or accounts were activated. An authorized public portfolio RSS feed is already published; fetching it is a read-only operation. No article creation or publication is involved.
- Existing external metrics and badges are independent of the scheduled generation. Their uptime and caches are outside RootSLK's control. Keep the native dashboard usable without them.

## Detailed gap assessment against the uploaded reference

The owner's uploaded full skill text (Jan 2, 2027) is the same content as the preceding reference blob after normalizing the final newline. All 145 heading-level topics were reviewed, not just the reference README. The following decisions fill previously implicit coverage; targeted guidance lives in [RootSLK profile patterns](profile-patterns.md).

| Specific reference feature | RootSLK decision and verification |
| --- | --- |
| Beginner quick-start and intermediate/advanced paths | RootSLK already has an established account; use a staged audit → design → source/asset verification → draft/CI → owner approval routine rather than a generic repo initializer. |
| Minimalist, recruitment and career storytelling variants | Keep current nature/engineering brand live. Offer those as distinct preview modes only, retaining factual identity, skills and projects. |
| Profile stats/pin cards and LOC/trends widgets | Native public dashboard and existing external estimates are useful. LOC and purported all-account commit totals are not currently measured. Do not infer them from repo language counts. |
| Native GitHub pinned repositories | Existing curated public project list stays independent of account pins. Guide selection of useful, verified public projects; actual profile pin/account changes need approval. |
| Themes, color choices and responsive layout | Preserve light RootSLK palette and dark counterpart; verify desktop/narrow viewport, contrast, grouping, alt text and keyboard links. No color-only source assertions. |
| Typing, contribution trail and ocean animation | Approved local terminal/banner/footer preserved plus self-contained trail. Avoid a second large GIF, unsupported or duplicated animation, and remote asset URLs hardcoded to main. |
| Achievement levels and earning examples | The dashboard shows public native labels only; link to GitHub for exact displayed levels. Never copy speculative earning thresholds or create fake activity. |
| Geographic visitor data | Declined: counter is existing approximate views, not unique people or precise location; do not add geographic tracking. |
| Technology icon generators and badges | 95 original 48×48 standalone SVG tiles under assets/profile/tech-icons, catalog and deterministic validator. README renders their separate assets in eight two-group rows; original composites and raw icons retained. Symbolic placeholders stay clearly identified in the catalog. |
| Profile generator collections and AI prompting | Use verified inputs and local original designs. Evaluate public examples for structure only; do not send professional or private data to an unapproved generator, import unknown scripts, or ask for a broad PAT. |
| Blog posts and advanced integrations | Existing RSS is implemented and verified; no publication, and empty feed is valid. WakaTime, LeetCode, Spotify and new trackers are unconfigured and unnecessary unless owner explicitly requests a verified relevant use case. |
| Cache/TTL, rate limits, token rotation | Scheduled generated images change only after successful validation. External provider caches are independent. No PAT exists to rotate. If a future integration is explicitly approved, document scope/expiry/rotation and keep tokens out of output. |
| Cron, Python and marker updates | Exact once-daily schedule plus authorized manual dispatch on main; read-only validation on PR; deterministic local script rebuilds only approved tech assets and README marker section when explicitly requested. Scheduled refresh still stages only two dashboards, never editorial README or logos. |
| Performance, security and accessibility | Local assets avoid new icon providers; verify media type/loaded dimensions, total image weight, individual alt/title, reduced motion, narrow desktop/mobile preview, and exact approved source. Reject external/unresolved SVG references; preserve only original bounded PNG embeds. |
| Common failures / troubleshooting | Local generator check, asset case, broken source, outdated provider caches, GitHub scheduler gates, invalid feeds, and owner-approved rollback are explicit. Never report a skipped job as executed or bypass normal branch protections. |

## RootSLK implementation acceptance checks

- Confirm the approved baseline tag and separate feature branch; no default-branch or visibility changes.
- Verify all 95 individual logo/symbol tiles have unique safe names, 48×48 native viewBox, matching original geometry, correct per-icon alt/title and the same eight left/right groups. Keep original source rows for reproducible recovery. Read [icon catalog](../../../../assets/profile/tech-icons/INDEX.md) for inventory; see actual repo README for placement.
- The public activity panel keeps exact data definitions. For additional metrics such as public repo forks, issue counts or code history, first specify a useful question and verify a public source; no fabricated numbers.
- Compare actual light/dark and narrow/wide branch previews. Report concrete rendering or caching limitations. Don't infer a user's expertise, awards, earnings or private activity from repository metadata.
- Use meaningful commits, independent review and verified CI; promotion and activation require owner approval.


## Official references

- [GitHub profile README management](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)
- [GitHub Markdown and theme images](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)
- [GitHub REST API](https://docs.github.com/en/rest)
- [GitHub workflow events and schedule](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage)
- [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)
