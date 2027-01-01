# Feature coverage and integration decisions

Comparison source: the reference repository `nooblk-98/nooblk-98`, main, `.agents/skills/gh-profile/SKILL.md` blob `26fca4dd25608fb6668220f6d68fa1fabaaefef0`. The reference was 1,260 lines / 39,161 Unicode characters, with broad beginner-to-advanced tutorials, examples and service integrations. RootSLK previously had 16 lines of narrowly scoped maintenance instructions. Length alone is not feature completeness. This is an original implementation and skill; no reference personal data, README, asset, workflow, or external skill instructions are copied or executed. Consult current official docs rather than stale third-party snippets.

| Reference capability | RootSLK status and decision |
| --- | --- |
| Profile creation/setup and basic/intermediate/advanced usage | Existing public profile verified. Skill describes correct entry point, review and recovery; no duplicate repository. |
| Themes, minimalist/professional/storytelling/recruitment templates | Established user-selected nature/futuristic identity preserved. Skill supports new preview designs without inventing professional claims. |
| GitHub stats (stars, followers, public repos, contributions) | Active local renderer; exact public source and bounded collection. |
| Streak and contribution heatmap | Active local renderer; corrected completed-day handling and shown range. |
| Snake animation and typing SVG | Original animated contribution trail and approved existing terminal GIF; no copied SVG/GIF or third-party snake action. Static map remains usable. |
| Repository language charts and commit-language/time-of-day metrics | Primary language counts are independently generated; existing commit-language/time cards are external cached estimates and separately checked. Not claims of time spent or expertise. |
| Profile trophies and GitHub achievements | Native public award labels generated from actual achievement page; link to native achievements, not speculative trophy heuristic or gameable earning examples. |
| Visitor counter and follower/star badges | Existing approved providers; views are estimates. No geographic tracking, visitor counter inflation or added identity tracking. |
| Tech stack badges and logos | Existing owner-approved local grouped logos and credits, explanatory alt text. No automated inference from repos. |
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

## Official references

- [GitHub profile README management](https://docs.github.com/en/account-and-profile/how-tos/profile-customization/managing-your-profile-readme)
- [GitHub Markdown and theme images](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)
- [GitHub REST API](https://docs.github.com/en/rest)
- [GitHub workflow events and schedule](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage)
- [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use)
