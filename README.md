# Clausedrift — License Drift Watch

**Free and open source (MIT).** No paid plans. Live site:
https://license-drift-watch.pages.dev · Source:
https://github.com/shjeon0708/clausedrift

Detect when a dependency's license changes across versions — and when the
registry label disagrees with the real (curated) license. Run it yourself:

```bash
python3 license_watch.py --out sample/report.md
python3 build_web.py
```

Brand: **Clausedrift** (wordmark `clausedrift`, descriptor "License Drift Watch"
kept in the header, page titles' keywords and the existing
license-drift-watch.pages.dev domain for SEO continuity). Logo: plain SVG fork
mark (one line splitting into grey old terms / amber-dot new terms), generated
by `build_web.py` as `web/favicon.svg` + `web/assets/logo.svg` and inlined in
the header/footer.

## Photos (real stock, no AI imagery)

All photos are Pexels stock under the Pexels License (free commercial use, no
attribution required; credited anyway in the site footer and captions).
Source files live in `web_src/photos/`; `build_web.py` copies them to
`web/assets/photos/` on every rebuild. Downloaded 2026-12-23, resized/
recompressed (server-rack also cropped to remove a visible hardware logo):

- `data-center.jpg` — Brett Sayles, "Modern Computer Placed near Server Racks",
  https://www.pexels.com/photo/modern-computer-placed-near-server-racks-5092815/
- `server-rack.jpg` — panumas nikhomkhai, "Light on Computer Hardware",
  https://www.pexels.com/photo/light-on-computer-hardware-17489150/
- `code-screen.jpg` — Markus Spiske, "Javascript Code",
  https://www.pexels.com/photo/javascript-code-1972464/

Detect when a dependency's license changes across versions — and when the
registry label **disagrees** with the real (curated) license.

## The verified problem (2026-12-23, live data)

deps.dev still reports **Terraform v1.6.0+ as `MPL-2.0`**, although
HashiCorp relicensed it to **BUSL-1.1** (source-available, not open
source) in Aug 2023. SBOM/compliance tools inherit registry labels, so
this mislabel is silent legal exposure. Automated detectors miss
BUSL/SSPL/FSL/Elastic-style relicensing because those licenses are not
standard SPDX open-source licenses. Catching it requires a **curated
transition registry + accumulated snapshots** — exactly the asset this
tool builds. An AI chat answer cannot tell you which version was last
under the old terms, or whether today's registry label is wrong.

Sample run (`sample/report.md`, originally 7 packages; watchlist expanded 2026-12-23 to 41 packages across Go/npm/PyPI/Maven/Cargo, 0 errors):
- Terraform: 7,992 versions, 16 probed, **6 registry/curated mismatches**
  (v1.6.0 → v1.17.3 all labeled MPL-2.0)
- React: real history detected — MIT → BSD-3-Clause (15.x) → MIT (16.3+)
- Grafana: registry metadata flagged unreliable (default version
  v6.1.6+incompatible is 2,795 days older than newest pseudo-version)
- `@elastic/elasticsearch`, `mongodb`, `requests`, `sentry-sdk`: probed,
  transitions/label-changes reported with dates

## How it works

```bash
python3 license_watch.py --out sample/report.md   # stdlib only, no API key
```

1. Reads `watchlist.json` (npm / PyPI / Go / Maven / Cargo / NuGet / RubyGems via deps.dev)
2. Probes ≤16 versions per package (earliest, default, first of each
   major.minor, stride-capped) — probing all 7,992 Terraform versions is
   infeasible, so transitions are reported honestly as "between probe A and B"
3. Classifies risk: permissive < weak-copyleft < strong-copyleft < source-available
4. Cross-checks `curated_transitions.json` → mismatch feed
5. Stores snapshots + transitions in SQLite (`snapshots.db`); re-runs
   dedupe (verified: 2nd run = 0 new transitions, 321 snapshot rows / 8 transitions)

## Competitive benchmark (checked 2026-12-23, official pricing pages)

- **FOSSA** — license compliance + SBOM/attribution, container scanning, snippet/
  binary add-ons. Free (5 projects/10 devs); Business $20/project/mo billed
  annually; Enterprise custom. https://fossa.com/pricing/
- **Snyk** — developer-first AppSec platform (SCA/SAST/container/IaC), license
  compliance on Team+. Team from $25/contributing developer/mo, 5-dev minimum;
  Enterprise credit-based. https://snyk.io/plans/
- **Mend** — AppSec platform (SAST/SCA/containers, reachability, Renovate fix
  PRs). AppSec up to $1,000/developer/year, sales-led. https://www.mend.io/pricing/

Their weapons: full-graph scanning, vulnerability databases, SBOM generation,
policy/CI gates, IDE/PR integrations, reachability, fix PRs, SSO/RBAC.
Clausedrift does not compete on those and says so on the home page. The wedge,
stated only where factually true: registry-label vs. actual-terms mismatch
detection (30 live), curated relicensing history with first-affected/last-open
versions (25 events), driver-vs-server curation, no repo access, and free and open source (MIT). Public methodology, raw data download,
source-linked claims.

## Business model (no-contact / light-contact, global)

- **Free**: GitHub repo + GitHub Marketplace Action ("fail CI if a
  dependency's license risk escalates") — platform inflow, zero sales calls
- **SEO pages**: "Terraform BUSL — can I still use it?", "last MPL version
  of X" — search demand spikes at every relicensing event
- Korea + overseas: same English-first product; Korean dev teams using
  Terraform/Elastic/Redis face the identical issue

## Moat vs. AI replication

The code is trivial; the asset is (1) the curated transition registry
with effective dates + first-affected versions, (2) daily snapshots
proving when labels changed, (3) the mismatch feed. None can be
regenerated retroactively by a competitor or an LLM.

## Grade: A−

Demand is real and the differentiation is *measured*, not claimed
(Terraform mislabel). Buyer (platform/legal-eng) pays for compliance.
Deductions: narrow buyer pool, enterprise sales would be contact-heavy
(so stay self-serve), curated registry needs ongoing human verification
— each entry must carry a checked source before public claims.

## Operations (verified 2026-12-23)

Daily collection + page rebuild + deploy package:

```bash
cd ~/workspace/pipeline-100/license-drift-watch
python3 license_watch.py --out sample/report.md 2>sample/run.log   # deps.dev, no API key
SITE_URL=https://license-drift-watch.pages.dev python3 build_web.py  # web/ (74 sitemap pages + auth/404) from snapshots.db; compare pages in compare_content.py
rm -f license-drift-watch-web.zip && (cd web && zip -r ../license-drift-watch-web.zip .)
unzip -l license-drift-watch-web.zip   # index.html must be at zip root
```

Verified run 2026-12-23 (expanded watchlist): 41/41 packages ok, 0 errors,
~100s; 30 registry/curated mismatches across 9 products — HashiCorp line
= 20 (Consul/Packer labeled MIT), lakeFS v1.89.0 BSD/MIT vs BUSL, Dragonfly
BSD vs BUSL/DSAL, Redpanda Apache-2.0 vs BUSL/Community License, Liquibase
5.0.5 "non-standard" vs FSL (empty labels excluded from mismatches).
Elastic Maven artifact correctly tri-licensed, Akka BUSL correct, MinIO
AGPL correct, Grafana stale-default flagged, React MIT→BSD-3→MIT detected.
Curated registry: 25 events (HashiCorp x5, Grafana, Elastic x2, MongoDB,
Redis x2, Sentry, CockroachDB x3 incl. 2024 license + 2026 source
unpublished, MinIO, Akka, ArangoDB, ScyllaDB, Liquibase, lakeFS, Dragonfly
x2, Redpanda x2). Overseas-launch pass 2026-12-23: +9 packages
(lakeFS/Dragonfly/Redpanda/TypeScript/SQLAlchemy/FastAPI/Liquibase/
Spring Boot/Serde), +10 curated events, +5 compare pages (CockroachDB,
Redis/Valkey/Dragonfly, Liquibase, lakeFS, Redpanda vs Kafka).
Site: 74 sitemap pages (home, 41 package pages, 9 license guides, 17 comparison/
long-tail pages under /compare/, timeline, FAQ, pricing, methodology) plus
login/signup/account (noindex, excluded from sitemap) and 404 +
sitemap/robots/data.json + 5 OG images (home/packages/licenses/compare/
timeline). SEO pass 2026-12-23: search-intent titles ("Terraform license:
is it still open source?", "BUSL vs MPL"), FAQ expanded to 20 questions with
FAQPage JSON-LD (compare pages carry their own FAQ+breadcrumb JSON-LD),
internal links nav/footer/home/package/license -> comparisons, sitemap uses
canonical directory URLs. Community intro draft (not posted): intro-draft.md. deps.dev needs
no key/account (https://blog.deps.dev/api/).

Redeploy order (manual, nothing auto-deployed):
1. Run the three commands above (SITE_URL defaults to
   https://license-drift-watch.pages.dev in build_web.py).
2. Upload `license-drift-watch-web.zip` (drag-and-drop accepts a zip
   with index.html at root: https://developers.cloudflare.com/pages/get-started/direct-upload/)
   or the `web/` folder contents to the static host.
3. Google Search Console: `googlee4b1c604332f721c.html` (content
   `google-site-verification: googlee4b1c604332f721c.html`) is written to the
   web/ root by `build_web.py` on every rebuild, so it is always at the zip
   root. Verify the property, then submit `sitemap.xml`.
4. Check the live page shows the new "Latest collection" timestamp.

## License

MIT — see [LICENSE](LICENSE).
