#!/usr/bin/env python3
"""Build web/ multi-page static site from snapshots.db + curated registry.

Usage: SITE_URL=https://license-drift-watch.pages.dev python3 build_web.py
Generates: home, packages index + one page per package, license guides,
relicensing timeline, FAQ, methodology, sitemap, robots, data.json,
OG image, login/signup/account pages. Accounts: Supabase Auth via
web_src/auth.js + supabase-config.js (placeholder = local-only mode);
free and open source (MIT); no paid plans.
"""
import html, json, os, re, shutil, sqlite3
from pathlib import Path
from compare_content import COMPARE_PAGES

HERE = Path(__file__).parent
WEB = HERE / "web"
SITE_URL = os.environ.get("SITE_URL", "https://license-drift-watch.pages.dev").rstrip("/")
BRAND = "Clausedrift"            # product brand; descriptor keeps the SEO keywords
DESCRIPTOR = "License Drift Watch"

def esc(x): return html.escape(str(x))
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

# ---------------------------------------------------------------- metadata
# key -> (display, category, blurb, caution or "")
META = {
 "go:github.com/hashicorp/terraform": ("Terraform", "Infrastructure as code",
   "HashiCorp's infrastructure-as-code tool. The flagship BUSL case: MPL-2.0 until v1.5.x, BUSL-1.1 from v1.6.0 — while registry labels still say MPL-2.0.",
   "Registry label is wrong for v1.6.0+. OpenTofu is the MPL-2.0 fork."),
 "go:github.com/hashicorp/vault": ("HashiCorp Vault", "Secrets management",
   "Secrets management server. MPL-2.0 until v1.14.x, BUSL-1.1 from v1.15.0.",
   "Registry labels still show MPL-2.0/MIT for BUSL releases. OpenBao is the MPL-2.0 fork."),
 "go:github.com/hashicorp/consul": ("HashiCorp Consul", "Service mesh / discovery",
   "Service discovery and mesh. MPL-2.0 until v1.16.x, BUSL-1.1 from v1.17.0.",
   "Registry label for recent releases reads MIT — the most misleading label in our watchlist."),
 "go:github.com/hashicorp/nomad": ("HashiCorp Nomad", "Workload orchestration",
   "Workload orchestrator. MPL-2.0 until v1.6.x, BUSL-1.1 from v1.7.0.",
   "Registry label still reads MPL-2.0 for BUSL releases."),
 "go:github.com/hashicorp/packer": ("HashiCorp Packer", "Image building",
   "Machine-image builder. MPL-2.0 until v1.9.x, BUSL-1.1 from v1.10.0.",
   "Registry label for recent releases reads MIT, hiding the BUSL terms entirely."),
 "go:github.com/grafana/grafana": ("Grafana", "Observability",
   "Dashboards and observability. Apache-2.0 until v7.x, AGPLv3 (dual with commercial) from v8.0.",
   "deps.dev Go metadata is stale (default version years old) — we flag it instead of trusting it."),
 "go:github.com/cockroachdb/cockroach": ("CockroachDB", "Database",
   "Distributed SQL database. Apache-2.0 until 19.1, BUSL-1.1 from 19.2, CockroachDB Software License from 24.3 (Nov 2024); new-version source no longer published since the Sep 2026 announcement.",
   "Go-module metadata is sparse/stale; curated record is the reliable source here."),
 "go:github.com/minio/minio": ("MinIO", "Object storage",
   "S3-compatible object storage. Apache-2.0 until May 2021, AGPLv3 after — and the registry label does show AGPL, a case where detection works.",
   "Modified network use triggers AGPL source-disclosure duties."),
 "go:github.com/opentofu/opentofu": ("OpenTofu", "Infrastructure as code",
   "Community fork of Terraform created after the BUSL move. MPL-2.0, governed by the Linux Foundation.",
   "The permissive-license escape hatch for Terraform users — watched for any drift."),
 "go:github.com/valkey-io/valkey": ("Valkey", "Cache / data store",
   "Community fork of Redis created after the RSALv2/SSPL move. BSD-3-Clause.",
   "deps.dev Go metadata is unreliable for this repo; curated record applies."),
 "npm:react": ("React", "Frontend library",
   "Meta's UI library. A real historical drift: MIT → BSD-3-Clause with a patent grant (15.x) → back to MIT (16.3+).",
   "Pinning an old 15.x/early-16.x version reintroduces the patent-grant terms."),
 "npm:vue": ("Vue.js", "Frontend framework",
   "Progressive frontend framework. MIT throughout its probed history — a stable baseline.",
   ""),
 "npm:@angular/core": ("Angular", "Frontend framework",
   "Google's frontend framework. MIT throughout its probed history.",
   ""),
 "npm:express": ("Express", "Web framework",
   "Node.js web framework. MIT throughout its probed history.",
   ""),
 "npm:lodash": ("Lodash", "Utility library",
   "JavaScript utility library. MIT throughout its probed history.",
   ""),
 "npm:@elastic/elasticsearch": ("Elasticsearch JS client", "Search client",
   "Official JavaScript client for Elasticsearch. Apache-2.0 — note the server it talks to is Elastic-2.0/SSPL/AGPL. Driver label ≠ server license.",
   "An SBOM sees Apache-2.0; your legal exposure sits in the server you run."),
 "npm:@opensearch-project/opensearch": ("OpenSearch JS client", "Search client",
   "JavaScript client for OpenSearch, the Apache-2.0 fork of Elasticsearch. Apache-2.0.",
   ""),
 "npm:mongodb": ("MongoDB Node.js driver", "Database driver",
   "Official Node.js driver. Apache-2.0 — while MongoDB Server is SSPL-1.0. The driver label hides the server terms.",
   "Check the server license separately; the driver will never tell you."),
 "npm:redis": ("Redis Node.js client", "Cache client",
   "Official Redis client for Node.js. MIT — while Redis Server moved BSD → RSALv2/SSPL → tri-license with AGPLv3.",
   "Client MIT does not make the server MIT."),
 "npm:@sentry/node": ("Sentry Node SDK", "Error tracking SDK",
   "Sentry SDK for Node.js. MIT/BSD-3-Clause history; the Sentry server itself is FSL-1.1.",
   "SDK is permissive; self-hosting Sentry is source-available."),
 "pypi:requests": ("Requests", "HTTP library",
   "Python HTTP library. ISC early, Apache-2.0 in modern releases; 'non-standard' labels in between are registry noise.",
   ""),
 "pypi:sentry-sdk": ("Sentry Python SDK", "Error tracking SDK",
   "Sentry SDK for Python. BSD-2-Clause → MIT; the Sentry server is FSL-1.1.",
   "SDK is permissive; self-hosting Sentry is source-available."),
 "pypi:pymongo": ("PyMongo", "Database driver",
   "Official MongoDB Python driver. Apache-2.0 — MongoDB Server is SSPL-1.0.",
   "Driver label hides server terms."),
 "pypi:redis": ("redis-py", "Cache client",
   "Redis Python client. MIT — Redis Server terms changed three times since 2024.",
   "Client MIT does not make the server MIT."),
 "pypi:elasticsearch": ("Elasticsearch Python client", "Search client",
   "Official Python client. Apache-2.0 — the server is Elastic-2.0/SSPL/AGPL tri-licensed.",
   "SBOM sees Apache-2.0; exposure is in the server."),
 "pypi:django": ("Django", "Web framework",
   "Python web framework. BSD-3-Clause in modern releases.",
   ""),
 "pypi:flask": ("Flask", "Web framework",
   "Python micro-framework. BSD-3-Clause; intermittent 'non-standard' labels are registry noise, not relicensing.",
   ""),
 "pypi:numpy": ("NumPy", "Scientific computing",
   "Numerical computing library. Compound permissive expression (0BSD/BSD-3-Clause/CC0/MIT/Zlib) in recent releases.",
   "Compound SPDX expressions break naive single-license parsers."),
 "maven:org.elasticsearch:elasticsearch": ("Elasticsearch (server artifact)", "Search server",
   "The Elasticsearch server artifact itself. Apache-2.0 → Elastic-2.0/SSPL (7.11) → AGPLv3 added (8.16). The registry label tracks this one correctly.",
   "Tri-license: you choose Elastic-2.0, SSPL, or AGPLv3 terms — the choice has consequences."),
 "maven:com.typesafe.akka:akka-actor_2.13": ("Akka", "Actor framework",
   "JVM actor framework. Apache-2.0 until 2.6.x, BUSL-1.1 from 2.7 — and Maven metadata shows BUSL correctly.",
   "Production use above small-company thresholds needs a commercial license."),
 "maven:org.apache.kafka:kafka-clients": ("Apache Kafka clients", "Streaming client",
   "Kafka Java client. Apache-2.0 throughout its probed history.",
   ""),
 "cargo:tokio": ("Tokio", "Async runtime",
   "Rust async runtime. MIT (dual Apache-2.0/MIT expression in early versions).",
   ""),
 "go:github.com/treeverse/lakefs": ("lakeFS", "Data version control",
   "Git-like versioning for data lakes. Apache-2.0 until v1.86.x, BUSL-1.1 from v1.87.0 (Sep 2026).",
   "Registry label for v1.89.0 reads BSD-3-Clause/MIT — no BUSL. A fresh mismatch."),
 "go:github.com/dragonflydb/dragonfly": ("Dragonfly", "Cache / data store",
   "Redis-compatible in-memory store. BUSL-1.1 from day one (never OSI open source); DSAL with a 100-vCPU free production cap from 2.1 (Nov 2026).",
   "Registry labels probed releases BSD-3-Clause — that is not the server license."),
 "go:github.com/redpanda-data/redpanda": ("Redpanda", "Streaming platform",
   "Kafka-compatible streaming. BUSL-1.1 since its Nov 2020 launch; from 26.3.1 (Nov 2026) no longer source-available, Community Edition License with a 50-core cap.",
   "Registry labels probed dev versions Apache-2.0 — Redpanda core never was."),
 "npm:typescript": ("TypeScript", "Language / compiler",
   "Microsoft's typed JavaScript superset. Apache-2.0 throughout its probed history — a stable baseline.",
   ""),
 "pypi:sqlalchemy": ("SQLAlchemy", "Database toolkit",
   "Python SQL toolkit and ORM. MIT throughout its probed history.",
   ""),
 "pypi:fastapi": ("FastAPI", "Web framework",
   "Python API framework. MIT throughout its probed history.",
   ""),
 "maven:org.liquibase:liquibase-core": ("Liquibase Community", "Database migrations",
   "Database change management. Apache-2.0 until 4.33.0, FSL-1.1-ALv2 from 5.0.0 (Sep 2025), converting back to Apache-2.0 two years after each release.",
   "Registry label for 5.0.5 reads 'non-standard' — FSL is invisible to SPDX-only tooling."),
 "maven:org.springframework.boot:spring-boot": ("Spring Boot", "Application framework",
   "Java application framework. Apache-2.0 throughout its probed history.",
   ""),
 "cargo:serde": ("Serde", "Serialization library",
   "Rust serialization framework. Dual Apache-2.0 OR MIT expression in modern releases.",
   ""),
}

LICENSES = [
 # slug, name, spdx, class, one-liner, can, cannot/must, used-by, watch-out
 ("busl-1-1", "Business Source License 1.1", "BUSL-1.1", "source-available",
  "Source-available with a time bomb in your favor: restricted now, converts to an open-source license on a set date.",
  ["Read, modify and use the source internally", "Use in production within the Additional Use Grant (varies by vendor)", "Wait for the Change Date, when that version becomes Apache-2.0/MPL-2.0"],
  ["Offer a competing hosted/managed service if the grant forbids it", "Assume it is 'open source' — OSI does not recognize BUSL", "Ignore per-vendor parameters: each BUSL grant is different"],
  "Terraform, Vault, Consul, Nomad, Packer (HashiCorp), Akka, lakeFS, ArangoDB (source); formerly CockroachDB, Sentry (2019–2023), Dragonfly and Redpanda (pre-2026-11)",
  "Registry labels routinely still show the old MPL/Apache/MIT license. BUSL is the single most mislabeled license in our snapshots."),
 ("sspl-1-0", "Server Side Public License", "SSPL-1.0", "source-available",
  "AGPL-like copyleft plus a service clause: offer it as a service and you must open-source your whole service stack.",
  ["Use internally, including commercially", "Modify and redistribute under SSPL terms"],
  ["Offer the software as a hosted service without releasing your management, monitoring, backup and orchestration code under SSPL", "Treat it as OSI open source — it is not"],
  "MongoDB Server, Elasticsearch (one of three options), Redis 7.4–7.8 (one of two options)",
  "Drivers stay Apache-2.0/MIT, so dependency scanners never surface SSPL. It hides in the server you deploy, not the library you import."),
 ("fsl-1-1", "Functional Source License", "FSL-1.1", "source-available",
  "Sentry's BUSL successor: two years of source-available restriction per release, then Apache-2.0 (or MIT).",
  ["Use, copy and modify for any purpose except a competing use", "Rely on automatic conversion to Apache-2.0 two years after each release"],
  ["Offer a competing product or service built on it during the two-year window", "Call it open source during that window"],
  "Sentry (since Nov 2023), Liquibase Community (since 5.0, Sep 2025)",
  "The rolling conversion means the version you pin matters: a two-year-old release may already be Apache-2.0."),
 ("elastic-license-2-0", "Elastic License 2.0", "Elastic-2.0", "source-available",
  "Elastic's own source-available license: free to use, but no hosted-service resale and no circumventing license keys.",
  ["Use, copy, modify and redistribute", "Build products on top of it"],
  ["Provide it to third parties as a hosted/managed service with substantial features", "Circumvent license-key functionality or remove notices"],
  "Elasticsearch and Kibana (one of three options since 8.16, alongside SSPL and AGPLv3)",
  "Since 2024 you can choose AGPLv3 instead — but choosing is an act with obligations, not a default."),
 ("rsalv2", "Redis Source Available License v2", "RSALv2", "source-available",
  "Redis's 2024 source-available license: use it, but do not sell it as a database/cache service.",
  ["Use and modify Redis internally and in your products"],
  ["Commercialize Redis as a hosted database, cache, stream or search service", "Treat Redis 7.4–7.8 as BSD — it is not"],
  "Redis 7.4–7.8 (dual with SSPL); Redis 8+ (tri-license with SSPL and AGPLv3)",
  "Redis 8 added AGPLv3, so current Redis is open source again — under copyleft, not the old BSD terms."),
 ("agpl-3-0", "GNU Affero GPL v3", "AGPL-3.0", "strong-copyleft",
  "GPL plus the network clause: run a modified version as a network service and users get the source.",
  ["Use, modify and distribute, including commercially", "Run unmodified versions as a service"],
  ["Run a modified version over a network without offering its source to users", "Combine with proprietary code in ways GPL forbids"],
  "Grafana, MinIO, MongoDB (pre-2018), Redis 8+ and Elasticsearch 8.16+ (as an option)",
  "AGPL is OSI-approved open source — unlike BUSL/SSPL — but many corporate policies ban it outright. A move to AGPL is still a compliance event."),
 ("mpl-2-0", "Mozilla Public License 2.0", "MPL-2.0", "weak-copyleft",
  "File-level copyleft: MPL files stay MPL, your surrounding code can stay proprietary.",
  ["Use in proprietary products", "Combine with code under other licenses"],
  ["Take MPL-covered files proprietary — modifications to those files must stay MPL", "Assume HashiCorp tools are still MPL — they left in 2023"],
  "OpenTofu, Firefox; formerly Terraform/Vault/Consul/Nomad/Packer",
  "MPL-2.0 is the stale label registries still attach to BUSL HashiCorp releases. Seeing MPL on Terraform means your data is wrong."),
 ("apache-2-0", "Apache License 2.0", "Apache-2.0", "permissive",
  "The permissive workhorse: use it almost anywhere, keep notices, patent grant included.",
  ["Commercial use, modification, distribution, sublicensing", "Keep your own code proprietary"],
  ["Remove copyright/license notices", "Use contributor trademarks"],
  "Kafka, Elasticsearch clients, MongoDB drivers, OpenSearch, TypeScript, Spring Boot; formerly Elasticsearch, Grafana, Akka, CockroachDB, MinIO, Liquibase, lakeFS",
  "Apache-2.0 is what projects relicense *from*. A package that was Apache for a decade can change with one release."),
 ("mit-bsd", "MIT & BSD licenses", "MIT / BSD-3-Clause", "permissive",
  "Minimal permissive licenses: do almost anything, keep the copyright notice, no warranty.",
  ["Commercial use, modification, distribution, private use"],
  ["Remove the copyright notice", "Assume the whole product is MIT because the client library is"],
  "React, Vue, Angular, Express, Lodash, Redis clients, Sentry SDKs, Django/Flask (BSD)",
  "MIT labels on Consul/Packer registry entries are false — proof that even the simplest label can be stale."),
]

FAQS = [
 ("Can I still use Terraform for free?",
  "Yes for most internal and commercial use — BUSL-1.1 is not a paywall. What it restricts is offering a competing hosted/managed Terraform-like service. But it is no longer open source, and your compliance policy may treat source-available differently. Terraform v1.5.x and earlier remain MPL-2.0 forever; OpenTofu is the MPL-2.0 fork."),
 ("What is the last open-source version of Terraform / Vault / Consul?",
  "Terraform v1.5.x, Vault v1.14.x, Consul v1.16.x, Nomad v1.6.x and Packer v1.9.x are the last MPL-2.0 lines. The first BUSL releases are Terraform v1.6.0, Vault v1.15.0, Consul v1.17.0, Nomad v1.7.0 and Packer v1.10.0 (announced 2023-08-10)."),
 ("Why does my SBOM say Terraform is MPL-2.0?",
  "Because SBOM and compliance tools inherit registry license labels, and the label never changed. In our latest deps.dev snapshots every probed Terraform release from v1.6.0 onward is still labeled MPL-2.0, Consul and Packer read MIT, and Vault/Nomad read MPL-2.0 — all of them are BUSL-1.1 in reality. That gap is exactly what Clausedrift measures."),
 ("Is BUSL / SSPL / FSL open source?",
  "No. The Business Source License, Server Side Public License, Functional Source License, Elastic License 2.0 and RSALv2 are source-available licenses: you can read and usually use the source, but they restrict competing hosted services and are not OSI-approved. AGPLv3, by contrast, is OSI-approved open source with strong copyleft."),
 ("Redis changed license twice — what applies now?",
  "Redis ≤7.2 is BSD-3-Clause. Redis 7.4–7.8 is dual RSALv2/SSPL source-available. Redis 8+ is tri-licensed RSALv2 / SSPL / AGPLv3, so it is open source again if you choose AGPLv3 terms. Valkey, the community fork, stayed BSD-3-Clause throughout."),
 ("Elasticsearch: is it open source again?",
  "Since 8.16 (announced August 2024) Elasticsearch is tri-licensed: Elastic License 2.0, SSPL, or AGPLv3. Choosing AGPLv3 makes it OSI open source with copyleft duties. Versions 7.11–8.15 were Elastic-2.0/SSPL only; ≤7.10 was Apache-2.0. OpenSearch remains Apache-2.0."),
 ("My driver is Apache-2.0 — am I safe with MongoDB/Elastic/Redis?",
  "The driver license covers the driver only. MongoDB Server is SSPL, the Elasticsearch server is tri-licensed, and Redis Server terms depend on version. Dependency scanners see the permissive driver and report green while the server you deploy carries the restrictive terms."),
 ("How does Clausedrift detect license changes?",
  "We snapshot license labels from the deps.dev API (Open Source Insights) across versions of watched packages, classify risk (permissive < weak copyleft < strong copyleft < source-available), and cross-check against a curated registry of vendor-announced relicensing events with effective dates and first-affected versions. A mismatch — registry label disagreeing with the curated record — is the alert that matters."),
 ("How accurate is the version probing?",
  "We probe up to 16 versions per package (earliest, default, first of each major.minor), so a detected transition is reported honestly as 'between probe A and B'. The curated registry supplies the exact first-affected version from the vendor announcement. Where registry metadata is stale (Grafana, CockroachDB, Valkey Go modules), we flag it unreliable instead of presenting it as fact."),
 ("Is this legal advice?",
  "No. This is an automated summary of registry labels and vendor announcements, not legal advice. Always verify against the license file in the exact version you ship, and get counsel for policy decisions."),
 ("Is Terraform still open source?",
  "No. Terraform v1.6.0+ is BUSL-1.1 source-available, not OSI-approved open source. v1.5.x remains MPL-2.0, and OpenTofu is the MPL-2.0 fork. Internal/commercial production use is still permitted within the BUSL Additional Use Grant; competing hosted offerings are restricted."),
 ("Terraform vs OpenTofu: what is the license difference?",
  "Terraform v1.6.0+ is BUSL-1.1 (source-available, competing hosted services restricted). OpenTofu is MPL-2.0 (OSI-approved, Linux Foundation governed) forked from the last MPL Terraform code."),
 ("BUSL vs MPL-2.0: what is the difference?",
  "MPL-2.0 is OSI open source with file-level copyleft and no field-of-use restriction. BUSL-1.1 is source-available: production use within a per-vendor Additional Use Grant, competing hosted offerings restricted, converting to an open-source license on a Change Date."),
 ("SSPL vs AGPL: what is the difference?",
  "AGPLv3 is OSI open source; its network clause covers modified versions of the program. SSPL is source-available and adds a service clause: offer the software as a service and your whole surrounding stack must be released under SSPL."),
 ("Redis vs Valkey: which license applies?",
  "Redis 7.2.x and earlier is BSD-3-Clause, 7.4-7.8 is RSALv2/SSPL source-available, and Redis 8+ is tri-licensed with an AGPLv3 option. Valkey is BSD-3-Clause on every release."),
 ("What does source-available mean?",
  "You can read and usually use the source, but the license restricts some uses (typically competing hosted services), so it is not OSI-approved open source. BUSL, SSPL, FSL, Elastic-2.0 and RSALv2 are source-available; AGPL, MPL, Apache and MIT are open source."),
 ("Is CockroachDB still open source / source-available?",
  "Neither for new versions. CockroachDB was Apache-2.0, then BUSL-1.1 (19.2), then the CockroachDB Software License from 24.3 (Nov 2024, free under $10M revenue). In Sep 2026 Cockroach Labs announced new-version source will no longer be published at all; the public repo is an unmaintained snapshot."),
 ("Is Liquibase still open source?",
  "Liquibase Community 5.0+ is FSL-1.1-ALv2 source-available (Sep 2025): free production use, no competing commercialization, converting to Apache-2.0 two years after each release. 4.33.0 and earlier remain Apache-2.0."),
 ("Is Dragonfly open source? What about Redpanda?",
  "Neither was ever OSI open source: both launched under BUSL-1.1. In Nov 2026 Dragonfly 2.1 moved to the DSAL (free production up to 100 vCPUs) and Redpanda 26.3.1 stopped being source-available (Community Edition License, 50-core cap). Registry labels still read BSD-3-Clause and Apache-2.0 respectively in our snapshots."),
 ("Can I check my own package.json / requirements.txt / go.mod?",
  "Yes — the dependency check at /check.html parses package.json, requirements.txt, go.mod, Cargo.toml and pom.xml entirely in your browser and matches the entries against the 41-package watchlist. Nothing you paste is uploaded or stored. Entries outside the 41 packages are reported as not covered, which means no conclusion, not a clean bill of health."),
 ("Is Clausedrift free?",
  "Yes. Clausedrift is free and open source under the MIT license. All public data, the dependency checker and the watchlist are free; there are no paid plans. Source: https://github.com/shjeon0708/clausedrift"),
]

RISK_LABEL = {"permissive": "Permissive", "weak-copyleft": "Weak copyleft",
              "strong-copyleft": "Strong copyleft", "source-available": "Source-available",
              "unknown": "Unknown"}

CSS = """
:root{
--bg:#ffffff;--soft:#fafafa;--card:#ffffff;--ink:#111113;--ink2:#27272a;
--muted:#5c5c66;--faint:#8a8a94;--line:#e4e4e7;--line2:#d4d4d8;
--accent:#067647;--accent-dark:#05603a;--accent-soft:#ecfdf3;
--red:#b42318;--redbg:#fef3f2;--amber:#b54708;--amberbg:#fffaeb;
--green:#067647;--greenbg:#ecfdf3;--blue:#175cd3;--bluebg:#eff8ff;
--purple:#6941c6;--purplebg:#f4f3ff;
--radius:10px;--shadow:0 1px 2px rgba(16,24,40,.05),0 12px 32px -16px rgba(16,24,40,.18);
--mono:ui-monospace,"SF Mono",SFMono-Regular,Menlo,Consolas,"Liberation Mono",monospace;
--sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue",Arial,sans-serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;font-family:var(--sans);background:var(--bg);color:var(--ink);
line-height:1.62;font-size:16px;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
::selection{background:#d3f8df}
a{color:var(--accent-dark);text-decoration:none}
a:hover{text-decoration:underline;text-underline-offset:3px}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px;border-radius:4px}
img{max-width:100%}
.wrap{max-width:1120px;margin:0 auto;padding:0 24px}
.mono{font-family:var(--mono)}

/* ---------- header ---------- */
header.site{position:sticky;top:0;z-index:50;background:rgba(255,255,255,.88);
backdrop-filter:saturate(1.4) blur(12px);-webkit-backdrop-filter:saturate(1.4) blur(12px);
border-bottom:1px solid var(--line)}
.nav{display:flex;align-items:center;gap:28px;min-height:60px;max-width:1120px;
margin:0 auto;padding:0 24px}
.logo{display:inline-flex;align-items:center;gap:10px;color:var(--ink);flex:none}
.logo:hover{text-decoration:none}
.logo svg{display:block}
.wordmark{font-size:17px;font-weight:650;letter-spacing:-.03em}
.logo .descriptor{font-size:13px;color:var(--faint);border-left:1px solid var(--line2);
padding-left:10px;margin-left:2px;letter-spacing:0;font-weight:500;white-space:nowrap}
.nav nav{display:flex;gap:4px;margin-left:auto;align-items:center}
.nav nav a{color:var(--muted);font-size:14px;font-weight:500;padding:7px 10px;border-radius:7px;white-space:nowrap}
.nav nav a:hover{color:var(--ink);background:var(--soft);text-decoration:none}
.nav nav a[aria-current="page"]{color:var(--ink);font-weight:600}
.authnav{display:flex;align-items:center;gap:8px;flex:none}
.authnav a{color:var(--ink2);font-size:14px;font-weight:500;padding:7px 10px;border-radius:7px;white-space:nowrap}
.authnav a:hover{background:var(--soft);text-decoration:none}
.navcta{background:var(--ink);color:#fff!important;padding:8px 14px!important;border-radius:8px;font-weight:600!important}
.navcta:hover{background:#2c2c30!important}
.navbtn{background:#fff;border:1px solid var(--line2);color:var(--ink2);padding:7px 12px;
border-radius:8px;cursor:pointer;font-size:14px;font-weight:550;font-family:inherit}
.navbtn:hover{border-color:#a1a1aa}

/* ---------- hero ---------- */
.hero{border-bottom:1px solid var(--line);background:
linear-gradient(180deg,#fcfcfd 0%,#ffffff 100%);padding:72px 0 64px;overflow:hidden}
.hero-grid{display:grid;grid-template-columns:minmax(0,1.02fr) minmax(0,.98fr);
gap:56px;align-items:center}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-family:var(--mono);
font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);
border:1px solid var(--line);background:#fff;padding:5px 12px;border-radius:999px;margin-bottom:22px}
.eyebrow .dot{width:7px;height:7px;border-radius:50%;background:var(--red);flex:none}
.hero h1{font-size:clamp(36px,4.6vw,54px);line-height:1.06;letter-spacing:-.035em;
font-weight:700;margin:0 0 20px}
.hero h1 .strike{color:var(--faint);text-decoration:line-through;text-decoration-thickness:3px;
text-decoration-color:#fda29b}
.hero p.lead{font-size:17.5px;line-height:1.65;color:var(--muted);max-width:560px;margin:0 0 30px}
.hero-cta{display:flex;gap:12px;flex-wrap:wrap;align-items:center}
.hero-meta{margin-top:22px;font-size:13.5px;color:var(--faint)}
.hero-meta a{color:var(--muted);text-decoration:underline;text-underline-offset:3px}
.hero-visual{position:relative;padding-bottom:44px}
.hero-visual figure{margin:0}
.hero-visual img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;
border:1px solid var(--line);border-radius:16px}
.hero-visual .photo-credit{text-align:right}
.photo-credit{font-size:11.5px;color:var(--faint);margin-top:8px}
.photo-credit a{color:var(--faint);text-decoration:underline;text-underline-offset:2px}
.feedcard{position:absolute;left:-24px;bottom:0;width:min(380px,92%);background:#fff;
border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow);padding:16px 18px}
.feedcard h2{font-size:12px;font-family:var(--mono);letter-spacing:.08em;text-transform:uppercase;
color:var(--muted);margin:0 0 10px;font-weight:600}
.feedrow{display:flex;align-items:baseline;gap:8px;font-size:13.5px;padding:7px 0;
border-top:1px solid #f0f0f2}
.feedrow:first-of-type{border-top:0}
.feedrow .pkg{font-weight:600;min-width:86px}
.feedrow .from{color:var(--faint);text-decoration:line-through;font-family:var(--mono);font-size:12.5px}
.feedrow .arrow{color:var(--faint)}
.feedrow .to{font-family:var(--mono);font-size:12.5px;font-weight:650;color:var(--red)}
.stats{display:grid;grid-template-columns:repeat(5,1fr);gap:0;margin-top:64px;
border-top:1px solid var(--line)}
.stat{padding:20px 20px 4px 0}
.stat b{display:block;font-size:27px;font-weight:700;letter-spacing:-.03em;
font-variant-numeric:tabular-nums;line-height:1.15}
.stat span{color:var(--muted);font-size:13px;line-height:1.45;display:block;margin-top:3px}

/* ---------- buttons ---------- */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:var(--ink);
color:#fff;padding:11px 20px;border-radius:9px;font-weight:600;border:1px solid var(--ink);
cursor:pointer;font-size:15px;font-family:inherit;line-height:1.35;transition:background .15s,border-color .15s}
.btn:hover{background:#2c2c30;border-color:#2c2c30;text-decoration:none}
.btn:active{transform:translateY(1px)}
.btn.ghost{background:#fff;color:var(--ink);border-color:var(--line2)}
.btn.ghost:hover{background:var(--soft);border-color:#a1a1aa}
.btn[disabled],.btn.is-disabled{background:#f4f4f5;color:#a1a1aa;border-color:var(--line);cursor:not-allowed}
.btn.is-disabled:hover{background:#f4f4f5}
.btn.is-current{background:var(--greenbg);color:var(--green);border-color:#a6f4c5;cursor:default}
.btn.block{display:flex;width:100%}
.btn.small{padding:7px 13px;font-size:13.5px}
.btn.ghost-dark{background:#fff;border-color:var(--line2);color:var(--ink2)}
.btn.ghost-dark:hover{background:var(--soft);border-color:#a1a1aa}

/* ---------- content ---------- */
main{padding:56px 0 88px}
main p{max-width:78ch}
h2{font-size:clamp(25px,3.2vw,33px);letter-spacing:-.028em;font-weight:700;
margin:72px 0 12px;line-height:1.18}
h2:first-child{margin-top:0}
h3{font-size:18.5px;font-weight:650;letter-spacing:-.015em;margin:38px 0 8px;line-height:1.35}
.section-eyebrow{font-family:var(--mono);font-size:12px;font-weight:600;letter-spacing:.09em;
text-transform:uppercase;color:var(--accent);margin:72px 0 -58px}
.section-eyebrow+h2{margin-top:72px}
.sub{color:var(--muted);font-size:16.5px;max-width:720px;margin:0 0 26px}
.meta{font-size:13px;color:var(--muted)}
.crumbs{font-size:13px;color:var(--faint);margin-bottom:18px;font-family:var(--mono)}
.crumbs a{color:var(--muted)}
ul,ol{padding-left:22px}li{margin:5px 0}li::marker{color:#b6b6be}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:24px;margin:18px 0}
.alert{background:var(--redbg);border:1px solid #fecdca;border-left:3px solid var(--red);
border-radius:12px;padding:26px;margin:18px 0}
.alert h2,.alert h3{margin-top:0}
.note{background:var(--amberbg);border:1px solid #fedf89;border-radius:12px;padding:18px 22px;margin:18px 0}
.okbox{background:var(--greenbg);border:1px solid #a6f4c5;border-radius:12px;padding:18px 22px;margin:18px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:16px;margin:20px 0}
.pcard{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px;
display:flex;flex-direction:column;gap:9px;transition:border-color .15s}
.pcard:hover{border-color:#c9c9d1}
.pcard h3{margin:0;font-size:16.5px}
.pcard h3 a{color:var(--ink)}
.pcard h3 a:hover{text-decoration:underline;text-underline-offset:3px}
.pcard p{margin:0;color:var(--muted);font-size:14.5px;line-height:1.6;flex:1}
.pcard .meta{font-variant-numeric:tabular-nums}
.step-num{font-family:var(--mono);font-size:12px;font-weight:650;color:var(--accent);
letter-spacing:.08em}
.badge{display:inline-block;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:600;
white-space:nowrap;font-family:var(--mono);letter-spacing:.01em;vertical-align:1px}
.b-permissive{background:var(--greenbg);color:var(--green)}
.b-weak-copyleft{background:var(--bluebg);color:var(--blue)}
.b-strong-copyleft{background:var(--amberbg);color:var(--amber)}
.b-source-available{background:var(--purplebg);color:var(--purple)}
.b-unknown{background:#f4f4f5;color:#71717a}
.b-mismatch{background:var(--redbg);color:var(--red)}
.b-sys{background:#f4f4f5;color:#52525b}

/* photo bands */
.photo-band{display:grid;grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr);gap:44px;
align-items:center;margin:28px 0 8px}
.photo-band figure{margin:0}
.photo-band img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;
border:1px solid var(--line);border-radius:14px}
.photo-band h3{margin-top:0}
.cta-band{position:relative;border-radius:16px;overflow:hidden;margin:72px 0 0;
border:1px solid var(--line);background:#111113;color:#fff}
.cta-band img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.42}
.cta-band .inner{position:relative;padding:48px;max-width:640px}
.cta-band h2{margin:0 0 12px;color:#fff}
.cta-band p{color:#d4d4d8;margin:0 0 26px}
.cta-band .btn{background:#fff;color:var(--ink);border-color:#fff}
.cta-band .btn:hover{background:#e4e4e7}
.cta-band .photo-credit{position:relative;padding:0 48px 20px;color:#a1a1aa}
.cta-band .photo-credit a{color:#a1a1aa}

/* ---------- tables ---------- */
.compare-table td:first-child{font-weight:650;width:21%}
.compare-table th.us,.compare-table td.us{background:var(--accent-soft)}
.tblwrap{overflow-x:auto;border:1px solid var(--line);border-radius:12px;background:#fff;margin:16px 0;
-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;width:100%;font-size:14.5px;min-width:560px;
font-variant-numeric:tabular-nums}
th,td{padding:11px 16px;text-align:left;border-bottom:1px solid #f0f0f2;vertical-align:top}
th{background:var(--soft);font-size:11.5px;text-transform:uppercase;letter-spacing:.07em;
color:var(--muted);font-weight:650;font-family:var(--mono);border-bottom:1px solid var(--line)}
tbody tr:hover td{background:#fcfcfd}
tr:last-child td{border-bottom:0}
code{background:#f4f4f5;border:1px solid #ececef;padding:1px 6px;border-radius:6px;
font-size:.88em;font-family:var(--mono);word-break:break-all}

/* ---------- search / filters ---------- */
.searchbar{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0 14px;align-items:center}
.searchbar input[type=search]{flex:1;min-width:240px;padding:11px 16px;border:1px solid var(--line2);
border-radius:9px;font-size:15px;background:#fff;font-family:inherit;color:var(--ink)}
.searchbar input[type=search]:focus{outline:2px solid var(--accent);outline-offset:1px;border-color:transparent}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{padding:8px 14px;border:1px solid var(--line);background:#fff;border-radius:999px;
cursor:pointer;font-size:13.5px;font-weight:550;color:var(--muted);font-family:inherit}
.chip:hover{border-color:#a1a1aa;color:var(--ink)}
.chip.on{background:var(--ink);color:#fff;border-color:var(--ink)}

/* ---------- timeline ---------- */
.timeline{list-style:none;margin:24px 0;padding:0 0 0 20px;border-left:1px solid var(--line2)}
.timeline li{position:relative;padding:0 0 28px 18px;margin:0}
.timeline li::before{content:"";position:absolute;left:-25px;top:7px;width:9px;height:9px;
border-radius:50%;background:#fff;border:2px solid var(--ink)}
.timeline .when{font-size:12px;font-weight:650;color:var(--accent);font-family:var(--mono);
letter-spacing:.06em}
.timeline h3{margin:3px 0 5px;font-size:17px}
.timeline p{margin:0 0 4px;color:var(--muted)}

/* ---------- cards ---------- */
.pricegrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;margin:26px 0;align-items:stretch}
.plan{background:#fff;border:1px solid var(--line);border-radius:14px;padding:28px;display:flex;flex-direction:column}
.plan.featured{border:1.5px solid var(--ink);box-shadow:var(--shadow)}
.plan h3{margin:6px 0 14px;font-size:17px}
.plan .price{font-size:42px;font-weight:700;letter-spacing:-.035em;line-height:1;
font-variant-numeric:tabular-nums}
.plan .price small{font-size:15px;color:var(--muted);font-weight:500;letter-spacing:0}
.plan ul{list-style:none;padding:0;margin:20px 0 26px;flex:1}
.plan li{padding:6px 0 6px 26px;position:relative;color:var(--ink2);font-size:14.5px;margin:0}
.plan li::before{content:"✓";position:absolute;left:2px;color:var(--accent);font-weight:700}
.plan li.no{color:#a1a1aa}.plan li.no::before{content:"—";color:#d4d4d8}
.lock{font-size:11.5px;font-weight:650;color:var(--muted);text-transform:uppercase;
letter-spacing:.08em;font-family:var(--mono)}
.plan.featured .lock{color:var(--accent)}

/* ---------- faq / details ---------- */
details{background:#fff;border:1px solid var(--line);border-radius:12px;padding:4px 22px;margin:10px 0}
details summary{font-weight:600;cursor:pointer;font-size:16px;padding:14px 0;list-style:none;
display:flex;justify-content:space-between;gap:16px;align-items:baseline}
details summary::-webkit-details-marker{display:none}
details summary::after{content:"+";color:var(--faint);font-size:20px;font-weight:400;flex:none}
details[open] summary::after{content:"–"}
details p{color:var(--muted);margin:0 0 18px}
.kv{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:20px 0}
.kv .card{margin:0;padding:18px}
.kv b{display:block;font-size:11.5px;text-transform:uppercase;letter-spacing:.07em;
color:var(--faint);margin-bottom:6px;font-family:var(--mono);font-weight:650}

/* ---------- footer ---------- */
footer.site{border-top:1px solid var(--line);background:var(--soft);color:var(--muted);
padding:56px 0 40px;font-size:14px}
footer.site a{color:var(--muted)}
footer.site a:hover{color:var(--ink)}
.fcols{display:grid;grid-template-columns:1.6fr repeat(3,1fr);gap:36px;margin-bottom:40px}
.fcols h4{color:var(--ink);margin:0 0 12px;font-size:13.5px;font-weight:650}
.fcols ul{list-style:none;padding:0;margin:0}.fcols li{padding:4px 0;margin:0}
.fbrand{display:inline-flex;align-items:center;gap:10px;color:var(--ink);margin-bottom:12px}
.fbrand:hover{text-decoration:none}
.fnote{max-width:340px;line-height:1.6;margin:0}
.fbottom{border-top:1px solid var(--line);padding-top:22px;display:flex;gap:16px;
flex-wrap:wrap;justify-content:space-between;font-size:13px;color:var(--faint)}
.fbottom p{margin:0;max-width:760px}

/* ---------- auth / account ---------- */
.authnav .badge{margin:0 2px}
.watchbtn{margin-top:auto;align-self:flex-start;background:#fff;border:1px solid var(--line2);
color:var(--ink2);padding:7px 15px;border-radius:999px;cursor:pointer;font-size:13.5px;
font-weight:600;font-family:inherit;transition:border-color .15s,background .15s}
.watchbtn:hover{border-color:var(--ink)}
.watchbtn.on{background:var(--amberbg);border-color:#fdb022;color:#93370d}
.watchrow{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:20px 0;
padding:18px 20px;border:1px solid var(--line);border-radius:12px;background:var(--soft)}
.watchrow .watchbtn{margin-top:0;font-size:14.5px;padding:10px 18px;background:#fff}
.watchrow .watchbtn.on{background:var(--amberbg)}
.authgrid{display:grid;grid-template-columns:minmax(0,440px);justify-content:center;padding-top:16px}
.formcard{background:var(--card);border:1px solid var(--line);border-radius:14px;
padding:32px;margin:18px 0;box-shadow:var(--shadow)}
.formcard h2{margin-top:0;font-size:24px}
.field{margin:16px 0}
.field label{display:block;font-weight:600;font-size:14px;margin-bottom:7px}
.field input,.field select{width:100%;padding:11px 14px;border:1px solid var(--line2);
border-radius:9px;font-size:15px;background:#fff;color:var(--ink);font-family:inherit}
.field input:focus,.field select:focus{outline:2px solid var(--accent);outline-offset:1px;border-color:transparent}
.field input:disabled,.field select:disabled{background:#f4f4f5;color:#a1a1aa}
.field .hint{font-size:13px;color:var(--muted);margin-top:6px}
.formmsg{border-radius:10px;padding:12px 16px;margin:14px 0;font-size:14.5px;background:#f4f4f5;color:var(--ink2)}
.formmsg.error{background:var(--redbg);color:#7a271a;border:1px solid #fecdca}
.formmsg.ok{background:var(--greenbg);color:#054f31;border:1px solid #a6f4c5}
.formmsg.note{background:var(--amberbg);color:#7a2e0e;border:1px solid #fedf89}
.meter{height:6px;background:#f0f0f2;border-radius:999px;margin-top:10px;overflow:hidden}
.meter span{display:block;height:100%;background:var(--accent);border-radius:999px}
.switch{display:inline-flex;align-items:center;gap:8px;cursor:pointer;font-weight:550;font-size:14.5px}
.switch input{width:17px;height:17px;accent-color:var(--accent)}
.locked{opacity:.72}
.lockbadge{font-size:11.5px;font-weight:650;color:var(--amber);text-transform:uppercase;
letter-spacing:.06em;font-family:var(--mono)}
.unlocked .lockbadge{color:var(--green)}
.toast{position:fixed;left:50%;bottom:24px;transform:translate(-50%,16px);background:var(--ink);
color:#fff;padding:13px 20px;border-radius:10px;font-size:14.5px;max-width:min(92vw,560px);
text-align:center;opacity:0;pointer-events:none;transition:opacity .2s,transform .2s;z-index:100;
box-shadow:var(--shadow)}
.toast.show{opacity:1;transform:translate(-50%,0)}

/* ---------- responsive ---------- */
@media(max-width:1020px){
 .logo .descriptor{display:none}
 .nav{gap:16px}
 .nav nav a{padding:7px 7px}
}
@media(max-width:880px){
 .hero{padding:48px 0 52px}
 .hero-grid{grid-template-columns:1fr;gap:44px}
 .hero p.lead{max-width:640px}
 .feedcard{left:12px}
 .stats{grid-template-columns:repeat(3,1fr);margin-top:48px}
 .stat{padding-bottom:16px}
 .photo-band{grid-template-columns:1fr;gap:24px}
 .fcols{grid-template-columns:1fr 1fr}
}
@media(max-width:1180px){
 .nav{flex-wrap:wrap;padding-top:10px;padding-bottom:10px;row-gap:6px}
 .nav nav{order:3;width:100%;margin-left:0;overflow-x:auto;padding-bottom:4px;scrollbar-width:none}
 .nav nav::-webkit-scrollbar{display:none}
 .authnav{margin-left:auto}
}
@media(max-width:720px){
 .nav{flex-wrap:wrap;padding-top:10px;padding-bottom:10px;row-gap:6px}
 .nav nav{order:3;width:100%;margin-left:0;overflow-x:auto;padding-bottom:4px;
  scrollbar-width:none}
 .nav nav::-webkit-scrollbar{display:none}
 .authnav{margin-left:auto}
 .authnav a{padding:7px 8px}
 .navcta{padding:8px 12px!important}
 main{padding:36px 0 64px}
 h2{margin-top:52px}
 .section-eyebrow{margin-top:52px}
 .section-eyebrow+h2{margin-top:52px}
 .card,.alert,.formcard{padding:20px}
 .cta-band .inner{padding:32px 24px 8px}
 .cta-band .photo-credit{padding:0 24px 18px}
 table{min-width:520px}
 th,td{padding:10px 13px}
}
@media(max-width:520px){
 .wrap{padding:0 18px}
 .nav{padding-left:18px;padding-right:18px}
 .wordmark{font-size:16px}
 .authnav a[href="/login.html"]{display:none}
 .hero h1{font-size:34px}
 .hero-cta .btn{width:100%}
 .stats{grid-template-columns:repeat(2,1fr)}
 .feedcard{position:relative;left:0;width:100%;margin-top:-36px}
 .hero-visual{padding-bottom:0}
 .grid{grid-template-columns:1fr}
 .fcols{grid-template-columns:1fr;gap:28px}
 .watchrow{align-items:flex-start;flex-direction:column}
}
/* ---------- overflow hardening / checker ---------- */
html,body{overflow-x:clip}
@supports not (overflow:clip){html,body{overflow-x:hidden}}
.wrap{width:100%}
.nav{flex-wrap:wrap;row-gap:6px}
.nav nav{min-width:0;overflow-x:auto;scrollbar-width:none}
.nav nav::-webkit-scrollbar{display:none}
.authnav{flex:none}
@media(max-width:1320px){.logo .descriptor{display:none}}
.grid{grid-template-columns:repeat(auto-fill,minmax(min(310px,100%),1fr))}
.pricegrid{grid-template-columns:repeat(auto-fit,minmax(min(280px,100%),1fr))}
.kv{grid-template-columns:repeat(auto-fit,minmax(min(200px,100%),1fr))}
.authgrid{grid-template-columns:minmax(0,min(440px,100%))}
.hero-grid>*,.photo-band>*,.grid>*,.pricegrid>*,.kv>*,.fcols>*,.stats>*{min-width:0}
h1,h2,h3,p,li,td,th,.meta,.crumbs,.sub,.pcard p{overflow-wrap:break-word}
code{overflow-wrap:anywhere}
.tblwrap{max-width:100%;min-width:0}
.tblwrap:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
td,th{overflow-wrap:anywhere}
.feedrow{flex-wrap:wrap}
.searchbar input[type=search]{min-width:min(240px,100%)}
.chips{max-width:100%}
.eyebrow{max-width:100%;flex-wrap:wrap}
img{height:auto}
.check-form textarea{width:100%;max-width:100%;min-height:220px;padding:14px 16px;
border:1px solid var(--line2);border-radius:10px;font-family:var(--mono);font-size:13.5px;
line-height:1.55;background:#fff;color:var(--ink);resize:vertical}
.check-form textarea:focus{outline:2px solid var(--accent);outline-offset:1px;border-color:transparent}
.check-actions{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:14px 0}
.check-actions .field{margin:0}
.check-actions select{width:auto;max-width:100%}
.b-check-mismatch{background:var(--redbg);color:var(--red);white-space:normal}
.b-check-curated,.b-check-curated-unknown,.b-check-server-note{background:var(--amberbg);color:var(--amber);white-space:normal}
.b-check-watched{background:var(--greenbg);color:var(--green);white-space:normal}
.b-check-not-covered{background:#f4f4f5;color:#71717a;white-space:normal}
.check-table td:first-child{width:27%}
.coverage-note{border:1px solid var(--line);background:var(--soft);border-radius:12px;
padding:16px 20px;margin:28px 0 0;font-size:14.5px;color:var(--ink2)}
.coverage-note strong{color:var(--ink)}
@media(max-width:720px){
 .check-table{min-width:0}
 .check-table,.check-table tbody,.check-table tr,.check-table td{display:block;width:100%}
 .check-table tr:first-child{display:none}
 .check-table tr{border-bottom:1px solid var(--line);padding:8px 0}
 .check-table td{border-bottom:0;padding:6px 14px}
 .check-table td:first-child{width:100%}
 .feedrow .pkg{min-width:0}
 .navcta{white-space:normal;text-align:center}
 .authnav{min-width:0}
 .hero-visual{padding-bottom:0}
 .feedcard{position:relative;left:0;width:100%;margin-top:14px}
}
@media(max-width:420px){
 .logo{gap:7px}
 .authnav a{padding:7px 6px}
 .navcta{padding:8px 10px!important}
 .stat b{font-size:23px}
}
@media(prefers-reduced-motion:reduce){
 html{scroll-behavior:auto}
 *,*::before,*::after{transition:none!important}
}
"""

JS = """
document.addEventListener('DOMContentLoaded',function(){
 var path=location.pathname;
 document.querySelectorAll('.nav nav a').forEach(function(a){
  var href=a.getAttribute('href');
  var on = href==='/' ? path==='/' :
    (href.slice(-1)==='/' ? path.indexOf(href)===0 : path===href);
  if(on)a.setAttribute('aria-current','page');});
 document.querySelectorAll('.tblwrap').forEach(function(w){
  if(!w.hasAttribute('tabindex'))w.setAttribute('tabindex','0');});
 var q=document.getElementById('pkg-search');if(!q)return;
 var cards=[].slice.call(document.querySelectorAll('[data-search]'));
 var chips=[].slice.call(document.querySelectorAll('.chip[data-filter]'));
 var active='all';
 function apply(){var term=q.value.toLowerCase();var shown=0;
  cards.forEach(function(c){var ok=(active==='all'||c.dataset.risk===active||c.dataset.sys===active)
   &&c.dataset.search.indexOf(term)>-1;c.style.display=ok?'':'none';if(ok)shown++;});
  var n=document.getElementById('pkg-count');if(n)n.textContent=shown+' packages shown';}
 q.addEventListener('input',apply);
 chips.forEach(function(ch){ch.addEventListener('click',function(){
  chips.forEach(function(x){x.classList.remove('on')});ch.classList.add('on');
  active=ch.dataset.filter;apply();});});
});
"""

# Clausedrift mark: one line that forks -- the old terms run straight on in
# grey, the new terms drift up to the amber dot. Plain vector, no illustration.
LOGO_MARK = (
 '<svg width="28" height="28" viewBox="0 0 64 64" role="img" aria-label="Clausedrift logo">'
 '<rect width="64" height="64" rx="14" fill="#111113"/>'
 '<path d="M12 36 H30" stroke="#ffffff" stroke-width="5.5" stroke-linecap="round"/>'
 '<path d="M30 36 H50" stroke="#71717a" stroke-width="5.5" stroke-linecap="round"/>'
 '<path d="M30 36 L45 21" stroke="#ffffff" stroke-width="5.5" stroke-linecap="round"/>'
 '<circle cx="49" cy="17" r="5" fill="#f79009"/></svg>')
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
 '<rect width="64" height="64" rx="14" fill="#111113"/>'
 '<path d="M12 36 H30" stroke="#ffffff" stroke-width="5.5" stroke-linecap="round"/>'
 '<path d="M30 36 H50" stroke="#71717a" stroke-width="5.5" stroke-linecap="round"/>'
 '<path d="M30 36 L45 21" stroke="#ffffff" stroke-width="5.5" stroke-linecap="round"/>'
 '<circle cx="49" cy="17" r="5" fill="#f79009"/></svg>\n')

def badge(risk): return f'<span class="badge b-{esc(risk)}">{esc(RISK_LABEL.get(risk, risk))}</span>'

def watch_btn(system, name, disp, url):
    return (f'<button type="button" class="watchbtn" data-watch data-system="{esc(system)}" '
            f'data-name="{esc(name)}" data-display="{esc(disp)}" data-url="{esc(url)}" '
            f'aria-pressed="false">☆ Watch</button>')

def layout(title, desc, path, body, jsonld=None, hero="", og="og.png", noindex=False):
    ld = ""
    if jsonld:
        items = jsonld if isinstance(jsonld, list) else [jsonld]
        ld = "\n".join('<script type="application/ld+json">'
                       + json.dumps(i, ensure_ascii=False) + "</script>" for i in items)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE_URL}{path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Clausedrift">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE_URL}{path}">
<meta property="og:image" content="{SITE_URL}/{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(title)}">
<meta name="robots" content="{"noindex,follow" if noindex else "index,follow"}">
<meta name="theme-color" content="#ffffff">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE_URL}/{og}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
{ld}
</head>
<body>
<header class="site"><div class="nav">
<a class="logo" href="/" aria-label="Clausedrift — License Drift Watch, home">{LOGO_MARK}<span class="wordmark">clausedrift</span><span class="descriptor">License Drift Watch</span></a>
<nav aria-label="Primary">
<a href="/packages/">Packages</a><a href="/check.html">Dependency check</a><a href="/compare/">Comparisons</a><a href="/timeline.html">Timeline</a>
<a href="/licenses/">License guides</a><a href="/faq.html">FAQ</a><a href="https://github.com/shjeon0708/clausedrift" rel="noopener">GitHub</a>
</nav>
<span class="authnav" id="auth-nav"><a href="/login.html">Sign in</a><a class="navcta" href="/signup.html">Create free account</a></span>
</div></header>
{hero}
<main><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
<div class="fcols">
<div><a class="fbrand" href="/">{LOGO_MARK}<span class="wordmark">clausedrift</span></a>
<p class="fnote">License Drift Watch: dependency license labels, snapshotted on a
scheduled collection and cross-checked against vendor-announced relicensing events.</p></div>
<div><h4>Product</h4><ul>
<li><a href="/packages/">Watched packages</a></li>
<li><a href="/check.html">Dependency check (paste, in-browser)</a></li>
<li><a href="/timeline.html">Relicensing timeline</a></li>
<li><a href="https://github.com/shjeon0708/clausedrift" rel="noopener">GitHub</a></li>
<li><a href="/signup.html">Create free account</a></li>
<li><a href="/account.html">My page</a></li></ul></div>
<div><h4>Guides</h4><ul>
<li><a href="/licenses/busl-1-1.html">BUSL-1.1</a></li><li><a href="/licenses/sspl-1-0.html">SSPL-1.0</a></li>
<li><a href="/licenses/fsl-1-1.html">FSL-1.1</a></li><li><a href="/licenses/agpl-3-0.html">AGPL-3.0</a></li>
<li><a href="/compare/is-terraform-still-open-source.html">Is Terraform still open source?</a></li>
<li><a href="/compare/">All comparisons</a></li></ul></div>
<div><h4>Data</h4><ul>
<li><a href="/data.json">Raw data (JSON)</a></li><li><a href="/methodology.html">Methodology</a></li>
<li><a href="/sample-report.html">Sample report</a></li>
<li><a href="/faq.html">FAQ</a></li>
<li><a href="https://blog.deps.dev/api/" rel="noopener">deps.dev API</a></li>
<li><a href="mailto:radarcheck.help@gmail.com">Contact / corrections</a></li></ul></div>
</div>
<div class="fbottom">
<p>Registry labels: <a href="https://blog.deps.dev/api/" rel="noopener">deps.dev API v3</a>
(Open Source Insights). Curated events link to vendor announcements. Automated summary,
not legal advice — verify against the license file in the exact version you ship.
Corrections and curated-registry requests:
<a href="mailto:radarcheck.help@gmail.com">radarcheck.help@gmail.com</a>.</p>
<p>Photos: <a href="https://www.pexels.com/photo/modern-computer-placed-near-server-racks-5092815/" rel="noopener">Brett Sayles</a>,
<a href="https://www.pexels.com/photo/light-on-computer-hardware-17489150/" rel="noopener">panumas nikhomkhai</a> and
<a href="https://www.pexels.com/photo/javascript-code-1972464/" rel="noopener">Markus Spiske</a>
via Pexels (Pexels License).</p>
</div>
</div></footer>
<script src="/assets/app.js" defer></script>
<script src="/assets/config.js"></script>
<script src="/assets/auth.js" defer></script>
</body>
</html>
"""

OG_CARDS = {
 "og.png": ("Clausedrift — License Drift Watch", "Your SBOM says MPL-2.0.", "Terraform is BUSL-1.1.",
            "Registry license labels vs. curated relicensing events."),
 "og-packages.png": ("Watched packages", "Packages, version by version.",
                     "Last open-source versions included.",
                     "Terraform - Redis - Elasticsearch - Liquibase - lakeFS"),
 "og-licenses.png": ("License guides", "BUSL, SSPL, FSL, AGPL -",
                     "explained in plain English.",
                     "What you can do, what you cannot, what to watch."),
 "og-compare.png": ("License comparisons", "BUSL vs MPL. SSPL vs AGPL.",
                    "Redis vs Valkey. Terraform vs OpenTofu.",
                    "The searches people run at every relicensing event."),
 "og-timeline.png": ("Relicensing timeline", "MongoDB 2018. Elastic 2021.",
                     "HashiCorp 2023. Redis 2024.",
                     "Every curated event with first-affected versions."),
}

def og_images():
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return
    def font(sz, bold=True):
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        try: return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", sz)
        except OSError: return ImageFont.load_default()
    for fname, (kicker, line1, line2, sub) in OG_CARDS.items():
        img = Image.new("RGB", (1200, 630), (255, 255, 255))
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, 1200, 10], fill=(17, 17, 19))
        # logo mark, drawn as plain geometry to match the SVG
        d.rounded_rectangle([70, 56, 142, 128], radius=16, fill=(17, 17, 19))
        d.line([(84, 97), (104, 97)], fill=(255, 255, 255), width=7)
        d.line([(104, 97), (128, 97)], fill=(113, 113, 122), width=7)
        d.line([(104, 97), (121, 80)], fill=(255, 255, 255), width=7)
        d.ellipse([120, 68, 134, 82], fill=(247, 144, 9))
        d.text((160, 72), "clausedrift", font=font(40), fill=(17, 17, 19))
        d.text((70, 176), kicker.upper(), font=font(26), fill=(6, 118, 71))
        def fit(text, size, bold=True):
            while size > 24 and d.textlength(text, font=font(size, bold)) > 1060:
                size -= 2
            return font(size, bold)
        d.text((70, 232), line1, font=fit(line1, 54), fill=(138, 138, 148))
        d.text((70, 306), line2, font=fit(line2, 54), fill=(17, 17, 19))
        d.text((70, 412), sub, font=fit(sub, 30, False), fill=(92, 92, 102))
        d.line([(70, 540), (1130, 540)], fill=(228, 228, 231), width=2)
        d.text((70, 562), "license-drift-watch.pages.dev", font=font(26, False), fill=(92, 92, 102))
        img.save(WEB / fname, optimize=True)

LIC_LINK = {"BUSL-1.1": "busl-1-1", "SSPL-1.0": "sspl-1-0", "FSL-1.1": "fsl-1-1",
            "Elastic-2.0": "elastic-license-2-0", "RSALv2": "rsalv2",
            "AGPL-3.0": "agpl-3-0", "AGPL-3.0-only": "agpl-3-0", "MPL-2.0": "mpl-2-0",
            "Apache-2.0": "apache-2-0", "MIT": "mit-bsd", "BSD-3-Clause": "mit-bsd",
            "BSD-2-Clause": "mit-bsd"}

def lic_html(lics):
    if not lics: return "—"
    out = []
    for lic in lics:
        s = LIC_LINK.get(lic)
        out.append(f'<a href="/licenses/{s}.html">{esc(lic)}</a>' if s else esc(lic))
    return ", ".join(out)

def main():
    con = sqlite3.connect(HERE / "snapshots.db"); con.row_factory = sqlite3.Row
    ts = con.execute("SELECT max(ts) t FROM snapshots").fetchone()["t"]
    rows = con.execute("SELECT * FROM snapshots WHERE ts=? ORDER BY system,name,published", (ts,)).fetchall()
    trans = [dict(t) for t in con.execute("SELECT * FROM transitions ORDER BY system,name,from_version")]
    total_snaps = con.execute("SELECT count(*) c FROM snapshots").fetchone()["c"]
    runs = con.execute("SELECT count(DISTINCT ts) c FROM snapshots").fetchone()["c"]
    curated = json.loads((HERE / "curated_transitions.json").read_text())

    pkgs = {}
    for r in rows:
        pkgs.setdefault((r["system"], r["name"]), []).append(dict(r))
    for v in pkgs.values():
        for r in v: r["licenses"] = json.loads(r["licenses"])

    # registry-vs-curated mismatches (fixed logic: options, -only, added-option)
    mismatches = []
    for c in curated:
        if "added" in c["new_license"]:
            continue
        options = {o.strip().removesuffix("-only").removesuffix("-or-later")
                   for o in c["new_license"].split("/")}
        for r in pkgs.get((c["system"], c["name"]), []):
            have = {x.removesuffix("-only").removesuffix("-or-later") for x in r["licenses"]}
            if r["licenses"] and r["published"] >= c["effective_date"] and not (options & have):
                mismatches.append({**c, "version": r["version"], "published": r["published"],
                                   "registry_says": r["licenses"]})
    mm_by_pkg = {}
    for m in mismatches: mm_by_pkg.setdefault((m["system"], m["name"]), []).append(m)
    tr_by_pkg = {}
    for t in trans: tr_by_pkg.setdefault((t["system"], t["name"]), []).append(t)
    cur_by_pkg = {}
    for c in curated: cur_by_pkg.setdefault((c["system"], c["name"]), []).append(c)

    def key(s, n): return f"{s}:{n}"
    def meta(s, n):
        return META.get(key(s, n), (n, s, f"Watched {s} package {n}.", ""))
    def pslug(s, n): return slug(f"{s}-{n}")
    def latest(v): return v[-1]

    if WEB.exists(): shutil.rmtree(WEB)
    (WEB / "packages").mkdir(parents=True)
    (WEB / "licenses").mkdir()
    (WEB / "assets").mkdir()
    (WEB / "assets" / "style.css").write_text(CSS)
    (WEB / "assets" / "app.js").write_text(JS)
    (WEB / "assets" / "auth.js").write_text((HERE / "web_src" / "auth.js").read_text())
    (WEB / "assets" / "check.js").write_text((HERE / "web_src" / "check.js").read_text())
    # Public Supabase config: env wins, else the placeholder source file.
    # (Anon key only - never the service_role key. See README.)
    if os.environ.get("SUPABASE_URL") and os.environ.get("SUPABASE_ANON_KEY"):
        (WEB / "assets" / "config.js").write_text(
            "window.LDW_CONFIG = " + json.dumps({
                "SUPABASE_URL": os.environ["SUPABASE_URL"],
                "SUPABASE_ANON_KEY": os.environ["SUPABASE_ANON_KEY"],
            }) + ";\n")
    else:
        (WEB / "assets" / "config.js").write_text((HERE / "supabase-config.js").read_text())
    (WEB / "favicon.svg").write_text(FAVICON)
    (WEB / "assets" / "logo.svg").write_text(FAVICON)
    # Stock photos (Pexels License; credits in README + footer). Source
    # files live in web_src/photos/ so every rebuild ships them.
    (WEB / "assets" / "photos").mkdir()
    for photo in sorted((HERE / "web_src" / "photos").glob("*.jpg")):
        shutil.copyfile(photo, WEB / "assets" / "photos" / photo.name)
    # Google Search Console ownership verification (must stay at zip root).
    (WEB / "googlee4b1c604332f721c.html").write_text(
        "google-site-verification: googlee4b1c604332f721c.html")
    og_images()
    (WEB / "compare").mkdir()

    pages = []  # (path, priority)
    def write(path, content, prio="0.7"):
        p = WEB / path.lstrip("/")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
        pages.append((path, prio))

    # ---------------------------------------------------------- data.json
    data = {"generated_from_snapshot": ts, "snapshot_rows_total": total_snaps,
            "collection_runs": runs, "site": SITE_URL,
            "packages": [{"system": s, "name": n, "display": meta(s, n)[0],
                          "url": f"{SITE_URL}/packages/{pslug(s, n)}.html",
                          "probes": len(v),
                          "latest_probed": {"version": latest(v)["version"],
                                            "published": latest(v)["published"],
                                            "licenses": latest(v)["licenses"],
                                            "risk": latest(v)["risk"]},
                          "mismatches": len(mm_by_pkg.get((s, n), []))}
                         for (s, n), v in sorted(pkgs.items())],
            "transitions": trans, "registry_curated_mismatches": mismatches,
            "curated_transitions": curated,
            "data_source": "deps.dev API v3 (api.deps.dev), unauthenticated"}
    (WEB / "data.json").write_text(json.dumps(data, indent=2, ensure_ascii=False))

    # ---------------------------------------------------------- home
    mm_products = sorted({m["product"] for m in mismatches})
    # Honest-coverage numbers, all derived from the actual data files:
    # ecosystems in the latest snapshot, distinct curated products, and the
    # vendors behind the mismatch products (HashiCorp's five products are
    # one vendor, so "30 mismatches" is 9 products from 5 vendors).
    from collections import Counter
    eco_counts = Counter(s for s, _ in pkgs)
    eco_label = {"go": "Go", "npm": "npm", "pypi": "PyPI", "maven": "Maven", "cargo": "Cargo"}
    eco_summary = ", ".join(f"{eco_label.get(s, s)} {eco_counts[s]}"
                            for s in ("go", "npm", "pypi", "maven", "cargo") if eco_counts.get(s))
    curated_products = sorted({c["product"] for c in curated})
    _vendor_map = {"github.com/hashicorp/": "HashiCorp",
                   "github.com/treeverse/": "lakeFS (Treeverse)",
                   "github.com/dragonflydb/": "Dragonfly",
                   "github.com/redpanda-data/": "Redpanda",
                   "org.liquibase:": "Liquibase"}
    def vendor_of(m):
        for prefix, vendor in _vendor_map.items():
            if m["name"].startswith(prefix):
                return vendor
        return m["product"]
    mm_vendors = sorted({vendor_of(m) for m in mismatches})
    coverage_note = (
        f"<strong>Coverage, stated plainly:</strong> this is a narrow watchlist, not a "
        f"scanner. It covers {len(pkgs)} packages ({eco_summary}) and {len(curated)} curated "
        f"relicensing events across {len(curated_products)} products. The "
        f"{len(mismatches)} mismatches in the latest snapshot ({esc(ts)}) are probed "
        f"<em>versions</em>, not {len(mismatches)} products: they span {len(mm_products)} "
        f"products from {len(mm_vendors)} vendors ({esc(', '.join(mm_vendors))}). "
        f"Anything outside the {len(pkgs)} packages gets no conclusion here.")
    hero = f"""<section class="hero"><div class="wrap">
<div class="hero-grid">
<div>
<span class="eyebrow"><span class="dot"></span>Latest snapshot {esc(ts[:10])} — {len(mm_products)} products from {len(mm_vendors)} vendors mislabeled</span>
<h1>Your SBOM says <span class="strike">MPL-2.0</span>.<br>Terraform is BUSL-1.1.</h1>
<p class="lead">When a project relicenses to BUSL, SSPL, FSL or AGPL, the registry
license label sometimes keeps saying the old permissive license. Clausedrift snapshots
labels for a deliberately narrow watchlist of {len(pkgs)} packages and cross-checks them
against a curated registry of {len(curated)} vendor-announced relicensing events across
{len(curated_products)} products — so a label that disagrees with the vendor's own
announcement is visible, with dates and versions.</p>
<div class="hero-cta">
<a class="btn" href="/signup.html">Create free account</a>
<a class="btn ghost" href="/check.html">Check your dependencies</a>
<a class="btn ghost" href="/packages/">Browse watched packages</a>
</div>
<p class="hero-meta">Public data free · free watchlist for 10 packages, no card ·
everything is free and open source (MIT); alert sending is not live yet.
Source: deps.dev API v3 labels + vendor announcements. Latest collection
{esc(ts)} · <a href="/data.json">raw data (JSON)</a> · <a href="/methodology.html">how detection works</a></p>
</div>
<div class="hero-visual">
<figure><img src="/assets/photos/data-center.jpg" width="1127" height="750" fetchpriority="high"
alt="Server racks and a workstation in a data center">
<figcaption class="photo-credit">Photo: <a href="https://www.pexels.com/photo/modern-computer-placed-near-server-racks-5092815/" rel="noopener">Brett Sayles on Pexels</a></figcaption></figure>
<div class="feedcard" aria-label="Examples of registry labels that disagree with the curated record">
<h2>Registry label vs. actual terms</h2>
<div class="feedrow"><span class="pkg">Terraform</span><span class="from">MPL-2.0</span><span class="arrow">→</span><span class="to">BUSL-1.1</span></div>
<div class="feedrow"><span class="pkg">Consul</span><span class="from">MIT</span><span class="arrow">→</span><span class="to">BUSL-1.1</span></div>
<div class="feedrow"><span class="pkg">lakeFS</span><span class="from">BSD / MIT</span><span class="arrow">→</span><span class="to">BUSL-1.1</span></div>
<div class="feedrow"><span class="pkg">Liquibase</span><span class="from">non-standard</span><span class="arrow">→</span><span class="to">FSL-1.1</span></div>
</div>
</div>
</div>
<div class="stats">
<div class="stat"><b>{len(pkgs)}</b><span>packages watched ({esc(eco_summary)})</span></div>
<div class="stat"><b>{len(mismatches)}</b><span>mismatched probed versions — {len(mm_products)} products, {len(mm_vendors)} vendors</span></div>
<div class="stat"><b>{len(curated)}</b><span>curated events across {len(curated_products)} products, source-linked</span></div>
<div class="stat"><b>{len(trans)}</b><span>recorded label transitions (incl. registry noise)</span></div>
<div class="stat"><b>{total_snaps:,}</b><span>snapshot rows over {runs} collection timestamps</span></div>
</div>
<div class="coverage-note">{coverage_note}</div>
</div></section>"""

    mm_rows = "".join(
        f'<tr><td><a href="/packages/{pslug(m["system"], m["name"])}.html">{esc(m["product"])}</a></td>'
        f'<td>{esc(m["version"])} <span class="meta">({esc(m["published"])})</span></td>'
        f'<td>{lic_html(m["registry_says"])}</td><td><strong>{esc(m["new_license"])}</strong></td></tr>'
        for m in mismatches)
    featured = [("go", "github.com/hashicorp/terraform"), ("maven", "org.elasticsearch:elasticsearch"),
                ("npm", "react"), ("go", "github.com/minio/minio"),
                ("maven", "com.typesafe.akka:akka-actor_2.13"), ("go", "github.com/opentofu/opentofu")]
    cards = ""
    for s, n in featured:
        if (s, n) not in pkgs: continue
        disp, cat, blurb, caution = meta(s, n)
        v = pkgs[(s, n)]; lat = latest(v)
        mm = len(mm_by_pkg.get((s, n), []))
        cards += f"""<article class="pcard"><div><span class="badge b-sys">{esc(s)}</span> {badge(lat['risk'])}
{'<span class="badge b-mismatch">label mismatch</span>' if mm else ''}</div>
<h3><a href="/packages/{pslug(s, n)}.html">{esc(disp)}</a></h3><p>{esc(blurb)}</p>
<div class="meta">Latest probed {esc(lat['version'])} · {lic_html(lat['licenses'])}</div>
{watch_btn(s, n, disp, f"/packages/{pslug(s, n)}.html")}</article>"""

    home_body = f"""
<section class="alert">
<h2>Latest snapshot ({esc(ts[:10])}): registry labels vs. curated record</h2>
<p>HashiCorp moved Terraform, Vault, Consul, Nomad and Packer from MPL-2.0 to the
<a href="/licenses/busl-1-1.html">Business Source License (BUSL-1.1)</a> in August 2023.
In our latest snapshot, deps.dev still labels every probed post-change HashiCorp release with
the old license — Consul and Packer even read <strong>MIT</strong> — and the same pattern now
shows for lakeFS (BSD/MIT, actually BUSL), Dragonfly (BSD, actually BUSL/DSAL), Redpanda
(Apache-2.0, actually BUSL/Community License) and Liquibase (non-standard, actually FSL).
That is <strong>{len(mismatches)} mismatched probed versions across {len(mm_products)}
products from {len(mm_vendors)} vendors</strong> ({esc(', '.join(mm_products))}) in the
latest collection. An SBOM or compliance tool that inherits these registry labels — rather
than reading the license file in the artifact — would report the old license for them.</p>
<div class="tblwrap" tabindex="0"><table><tr><th>Product</th><th>Version (published)</th>
<th>Registry says</th><th>Curated record says</th></tr>{mm_rows}</table></div>
<p class="meta">Full detail per product on its package page; every curated event links its
vendor announcement on the <a href="/timeline.html">timeline</a>. To see whether your own
manifest touches any of these, paste it into the
<a href="/check.html">in-browser dependency check</a> — it is not uploaded anywhere.</p>
</section>

<p class="section-eyebrow">Method</p>
<h2>How it works</h2>
<p class="sub">Three layers, because no single one is trustworthy alone.</p>
<div class="grid">
<article class="pcard"><span class="step-num">01</span><h3>Snapshot the labels</h3><p>We probe license labels across
versions of {len(pkgs)} packages via the deps.dev API and store every snapshot. History
accumulates from each collection run onward.</p></article>
<article class="pcard"><span class="step-num">02</span><h3>Curate the truth</h3><p>{len(curated)} vendor-announced
relicensing events (Redis, Elastic, MongoDB, HashiCorp, Sentry, Liquibase, lakeFS, Dragonfly, Redpanda, CockroachDB…) with
effective dates, first-affected versions and last open-source versions.</p></article>
<article class="pcard"><span class="step-num">03</span><h3>Flag the disagreement</h3><p>Where the registry label and the
curated record disagree, that is silent legal exposure. The mismatch feed is the product.</p></article>
</div>
<div class="photo-band">
<figure><img src="/assets/photos/server-rack.jpg" width="1127" height="615" loading="lazy"
alt="Close-up of server drive bays with status lights in a data center">
<figcaption class="photo-credit">Photo: <a href="https://www.pexels.com/photo/light-on-computer-hardware-17489150/" rel="noopener">panumas nikhomkhai on Pexels</a></figcaption></figure>
<div><h3>The server is where the terms live</h3>
<p>Your dependency list shows the client library. The restrictive terms sit in the
server you deploy — MongoDB under SSPL, Elasticsearch under Elastic/SSPL/AGPL, Redis
under RSAL/SSPL/AGPL. Clausedrift curates those server products even where no package
exists to scan, because that is where the exposure hides.</p>
<p><a href="/methodology.html">Read the methodology →</a></p></div>
</div>

<p class="section-eyebrow">Watchlist</p>
<h2>Packages people ask about</h2>
<p class="sub">Last open-source version, first restricted version, and whether the registry
label can be trusted — per package.</p>
<div class="grid">{cards}</div>
<p><a class="btn" href="/packages/">All {len(pkgs)} watched packages</a></p>

<p class="section-eyebrow">Blind spot</p>
<h2>The driver is permissive. The server is not.</h2>
<p class="sub">The most common blind spot: your dependency list shows an Apache-2.0 or MIT
client library, while the server it connects to carries SSPL, BUSL or AGPL terms.</p>
<div class="tblwrap"><table><tr><th>You import</th><th>Scanner sees</th><th>You deploy</th><th>Actual terms</th></tr>
<tr><td><a href="/packages/npm-mongodb.html">mongodb</a> / <a href="/packages/pypi-pymongo.html">pymongo</a></td><td>Apache-2.0</td><td>MongoDB Server</td><td><a href="/licenses/sspl-1-0.html">SSPL-1.0</a></td></tr>
<tr><td><a href="/packages/npm-elastic-elasticsearch.html">@elastic/elasticsearch</a></td><td>Apache-2.0</td><td>Elasticsearch</td><td>Elastic-2.0 / SSPL / AGPL-3.0</td></tr>
<tr><td><a href="/packages/npm-redis.html">redis</a> / <a href="/packages/pypi-redis.html">redis-py</a></td><td>MIT</td><td>Redis Server</td><td>RSALv2 / SSPL / AGPL-3.0 (8+)</td></tr>
<tr><td><a href="/packages/pypi-sentry-sdk.html">sentry-sdk</a></td><td>MIT</td><td>Sentry (self-hosted)</td><td><a href="/licenses/fsl-1-1.html">FSL-1.1</a></td></tr>
</table></div>

<p class="section-eyebrow">Positioning</p>
<h2>SCA platforms scan your codebase. Clausedrift watches the labels.</h2>
<p class="sub">FOSSA, Snyk and Mend are built to scan your repositories — dependency
graphs, vulnerabilities, license policy, SBOMs. That is a bigger job than ours, and
they are good at it. Clausedrift does one narrower thing they are not built around:
catching the moment a registry license label stops matching the vendor's actual
terms, with the relicensing history to prove it.</p>
<div class="tblwrap"><table class="compare-table">
<tr><th></th><th>FOSSA / Snyk / Mend (SCA platforms)</th><th class="us">Clausedrift</th></tr>
<tr><td>Primary job</td>
<td>Scan your code and dependency graph for vulnerabilities and license-policy
violations; generate SBOMs and attribution notices; gate CI</td>
<td class="us">Detect registry-label vs. actual-terms mismatches and track
relicensing events with first-affected and last-open-source versions</td></tr>
<tr><td>Coverage</td>
<td>Your whole graph at depth, containers, and (FOSSA) binary/snippet scanning add-ons</td>
<td class="us">{len(pkgs)} watched packages ({esc(eco_summary)}), {len(curated)} curated
events across {len(curated_products)} products, {len(mismatches)} mismatched probed
versions ({len(mm_products)} products, {len(mm_vendors)} vendors) in the latest snapshot —
narrow and deep on relicensing, not broad</td></tr>
<tr><td>History</td>
<td>Scan results for the code you connect</td>
<td class="us">Accumulated label snapshots ({total_snaps:,} rows over {runs} collection
timestamps) plus a dated, source-linked event registry</td></tr>
<tr><td>Driver vs. server</td>
<td>Licenses of the packages in your graph</td>
<td class="us">Server terms curated separately (MongoDB SSPL, Elastic tri-license,
Redis RSAL/AGPL) even when the driver you import is Apache-2.0 or MIT</td></tr>
<tr><td>Setup</td>
<td>Connect repositories, run their CLI/CI integrations</td>
<td class="us">No repository access and no code upload — public registry data
plus a watchlist</td></tr>
<tr><td>Price</td>
<td>FOSSA Business $20/project/mo billed annually; Snyk Team from
$25/contributing developer/mo (5-developer minimum); Mend AppSec up to
$1,000/developer/year</td>
<td class="us">Free and open source (MIT); no paid plans</td></tr>
</table></div>
<div class="note"><strong>Honest scope:</strong> if you need vulnerability scanning,
SBOM generation across your whole graph, attribution notices or CI policy gates,
use an SCA platform — Clausedrift does none of that. It covers the label-accuracy
gap underneath them: the SBOM is only as right as the labels it inherits.</div>
<p class="meta">Competitor pricing from their official pages, checked 2026-12-23:
<a href="https://fossa.com/pricing/" rel="noopener">FOSSA pricing</a> ·
<a href="https://snyk.io/plans/" rel="noopener">Snyk plans</a> ·
<a href="https://www.mend.io/pricing/" rel="noopener">Mend pricing</a>.
Plans and prices change; verify before buying. No affiliation or endorsement implied.</p>

<p class="section-eyebrow">Timeline</p>
<h2>Recent relicensing events</h2>
<p class="sub">From the curated registry — <a href="/timeline.html">full timeline</a>.</p>
<ul class="timeline">
{''.join(f'<li><span class="when">{esc(c["effective_date"])}</span><h3>{esc(c["product"])}: {esc(c["old_license"])} → {esc(c["new_license"])}</h3><p>First affected: {esc(c["first_affected_version"])}. {esc(c["note"])}</p></li>' for c in sorted(curated, key=lambda c: c["effective_date"], reverse=True)[:5])}
</ul>

<p class="section-eyebrow">Comparisons</p>
<h2>License comparisons people search for</h2>
<p class="sub">The questions that spike at every relicensing event, answered from the
curated registry — not from the stale label.</p>
<div class="grid">
<article class="pcard"><h3><a href="/compare/is-terraform-still-open-source.html">Is Terraform still open source?</a></h3><p>No — v1.6.0+ is BUSL-1.1. What that restricts, and why your SBOM disagrees.</p></article>
<article class="pcard"><h3><a href="/compare/busl-vs-mpl.html">BUSL vs MPL-2.0</a></h3><p>The exact swap HashiCorp made, side by side.</p></article>
<article class="pcard"><h3><a href="/compare/redis-vs-valkey-license.html">Redis vs Valkey license</a></h3><p>BSD to RSAL/SSPL to AGPL tri-license, vs the fork that never changed.</p></article>
<article class="pcard"><h3><a href="/compare/elasticsearch-vs-opensearch-license.html">Elasticsearch vs OpenSearch license</a></h3><p>Elastic/SSPL/AGPL tri-license vs plain Apache-2.0.</p></article>
<article class="pcard"><h3><a href="/compare/last-open-source-versions.html">Last open-source versions</a></h3><p>Every product, one table: pin, fork, pay, or accept.</p></article>
<article class="pcard"><h3><a href="/compare/source-available-vs-open-source.html">Source-available vs open source</a></h3><p>BUSL, SSPL, FSL, Elastic, RSAL — told apart in 30 seconds.</p></article>
<article class="pcard"><h3><a href="/compare/is-cockroachdb-open-source.html">Is CockroachDB open source?</a></h3><p>Apache to BUSL to proprietary to unpublished source — the full drift.</p></article>
<article class="pcard"><h3><a href="/compare/redis-vs-valkey-vs-dragonfly-license.html">Redis vs Valkey vs Dragonfly license</a></h3><p>BSD, AGPL option, and a 100-vCPU cap, compared.</p></article>
<article class="pcard"><h3><a href="/compare/is-liquibase-open-source.html">Is Liquibase still open source?</a></h3><p>Apache-2.0 to FSL in 5.0 — what changed for production use.</p></article>
</div>
<p><a href="/compare/">All license comparisons →</a></p>

<section class="cta-band">
<img src="/assets/photos/code-screen.jpg" width="1125" height="750" loading="lazy" alt="">
<div class="inner">
<h2>Watch your own stack, not just ours</h2>
<p>Save the packages you ship to a free watchlist. Clausedrift is free and open source (MIT).
Alert sending is not live yet — today you get the watchlist, the public data and the
<a href="/sample-report.html">sample report</a>; no alerts are sent and nothing is charged.</p>
<a class="btn" href="/signup.html">Create free account</a>
</div>
<p class="photo-credit">Photo: <a href="https://www.pexels.com/photo/javascript-code-1972464/" rel="noopener">Markus Spiske on Pexels</a></p>
</section>

{free_section()}
"""
    write("/index.html", layout(
        "Terraform license change & license drift tracker | Clausedrift",
        f"Snapshots of {len(pkgs)} packages' license labels vs a curated relicensing registry. "
        f"deps.dev still labels Terraform v1.6.0+ MPL-2.0 although HashiCorp moved it to BUSL-1.1; "
        f"{len(mismatches)} mismatched versions found in the latest run.",
        "/", home_body, hero=hero,
        jsonld={"@context": "https://schema.org", "@type": "WebSite",
                "name": "Clausedrift", "alternateName": "License Drift Watch", "url": SITE_URL + "/",
                "description": "Dependency license-change detection: registry labels vs curated relicensing events."}), "1.0")

    # ---------------------------------------------------------- packages index
    systems = sorted({s for s, _ in pkgs})
    chips = '<button class="chip on" data-filter="all">All</button>' + "".join(
        f'<button class="chip" data-filter="{esc(s)}">{esc(s)}</button>' for s in systems) + "".join(
        f'<button class="chip" data-filter="{r}">{RISK_LABEL[r]}</button>'
        for r in ("permissive", "weak-copyleft", "strong-copyleft", "source-available"))
    pcards = ""
    for (s, n), v in sorted(pkgs.items(), key=lambda kv: meta(*kv[0])[0].lower()):
        disp, cat, blurb, caution = meta(s, n)
        lat = latest(v); mm = len(mm_by_pkg.get((s, n), []))
        search = esc(f"{disp} {n} {s} {cat} {' '.join(lat['licenses'])}".lower())
        pcards += f"""<article class="pcard" data-search="{search}" data-risk="{esc(lat['risk'])}" data-sys="{esc(s)}">
<div><span class="badge b-sys">{esc(s)}</span> {badge(lat['risk'])}
{'<span class="badge b-mismatch">mismatch</span>' if mm else ''}</div>
<h3><a href="/packages/{pslug(s, n)}.html">{esc(disp)}</a></h3>
<p>{esc(blurb)}</p>
<div class="meta">{esc(cat)} · latest probed {esc(lat['version'])} ({esc(lat['published'])}) ·
{lic_html(lat['licenses'])} · {len(v)} probes</div>
{watch_btn(s, n, disp, f"/packages/{pslug(s, n)}.html")}</article>"""
    write("/packages/index.html", layout(
        f"Package license checker: {len(pkgs)} packages, history by version | Clausedrift",
        f"License history, last open-source versions and registry-label mismatches for {len(pkgs)} "
        "packages across Go, npm, PyPI, Maven and Cargo: Terraform, Redis clients, Elasticsearch, Akka and more.",
        "/packages/", f"""
<p class="crumbs"><a href="/">Home</a> / Packages</p>
<h2>Watched packages</h2>
<p class="sub">{len(pkgs)} packages ({esc(eco_summary)}), probed via deps.dev and
cross-checked against {len(curated)} curated relicensing events across
{len(curated_products)} products. That is the whole coverage — a package not listed here
is not checked. Paste your own manifest into the
<a href="/check.html">dependency check</a> to match it against this list in your browser. A
<span class="badge b-mismatch">mismatch</span> badge means the registry label disagrees with
the vendor-announced license — trust the curated record, not the label.</p>
<div class="searchbar"><input type="search" id="pkg-search" placeholder="Search packages, licenses, ecosystems…" aria-label="Search packages">
<div class="chips">{chips}</div></div>
<p class="meta" id="pkg-count">{len(pkgs)} packages shown</p>
<div class="grid">{pcards}</div>
<p>Looking for a specific cutoff? See the <a href="/compare/last-open-source-versions.html">last open-source versions table</a> or <a href="/compare/">license comparisons</a>.</p>
<p class="meta">Probing samples up to 16 versions per package; see <a href="/methodology.html">methodology</a>
for what that can and cannot prove. Latest collection {esc(ts)}.</p>
""", og="og-packages.png",
        jsonld={"@context": "https://schema.org", "@type": "ItemList",
                "name": "Watched packages",
                "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                     "name": meta(s2, n2)[0],
                                     "url": f"{SITE_URL}/packages/{pslug(s2, n2)}.html"}
                                    for i, (s2, n2) in enumerate(sorted(pkgs))]}), "0.9")

    # ---------------------------------------------------------- package pages
    for (s, n), v in sorted(pkgs.items()):
        disp, cat, blurb, caution = meta(s, n)
        lat = latest(v); mm = mm_by_pkg.get((s, n), [])
        trs = tr_by_pkg.get((s, n), []); curs = cur_by_pkg.get((s, n), [])
        # server-side curated events relevant by product word
        extra_cur = [c for c in curated if c not in curs and
                     c["product"].split()[0].lower() in disp.lower()]
        timeline_rows = "".join(
            f'<tr><td><code>{esc(r["version"])}</code></td><td>{esc(r["published"])}</td>'
            f'<td>{lic_html(r["licenses"])}</td><td>{badge(r["risk"])}</td></tr>' for r in v)
        tr_html = ""
        if trs:
            tr_html = "<h3>Label transitions detected</h3><div class='tblwrap'><table>" \
                "<tr><th>From</th><th>License</th><th>To</th><th>License</th></tr>" + "".join(
                f'<tr><td><code>{esc(t["from_version"])}</code></td>'
                f'<td>{lic_html(json.loads(t["from_licenses"]))}</td>'
                f'<td><code>{esc(t["to_version"])}</code></td>'
                f'<td>{lic_html(json.loads(t["to_licenses"]))}</td></tr>' for t in trs) + \
                "</table></div><p class='meta'>Transitions are between probed versions; " \
                "the curated registry below gives exact first-affected versions where known. " \
                "<code>non-standard</code> is registry noise, not a license.</p>"
        cur_html = ""
        for c in curs + extra_cur:
            cur_html += f"""<div class="card"><h3 style="margin-top:0">{esc(c['product'])}:
{esc(c['old_license'])} → {esc(c['new_license'])}</h3>
<p>{esc(c['note'])}</p>
<p class="meta">Announced {esc(c['effective_date'])} · first affected
<strong>{esc(c['first_affected_version'])}</strong> · last open-source line
<strong>{esc(c['last_open_version'])}</strong> ·
<a href="{esc(c['source_url'])}" rel="noopener">vendor announcement</a><br>
Verification: {esc(c['verification'])}</p></div>"""
        mm_html = ""
        if mm:
            mm_html = f"""<section class="alert"><h3>Registry label mismatch ({len(mm)} probed versions)</h3>
<p>The registry label for these releases disagrees with the vendor-announced license.
An SBOM built from registry data will report the wrong license for {esc(disp)}.</p>
<div class="tblwrap"><table><tr><th>Version</th><th>Published</th><th>Registry says</th><th>Actual</th></tr>
{''.join(f'<tr><td><code>{esc(m["version"])}</code></td><td>{esc(m["published"])}</td><td>{lic_html(m["registry_says"])}</td><td><strong>{esc(m["new_license"])}</strong></td></tr>' for m in mm)}
</table></div></section>"""
        related = [(s2, n2) for (s2, n2) in pkgs if (s2, n2) != (s, n)
                   and (meta(s2, n2)[1] == cat or n2.split("/")[1:2] == n.split("/")[1:2] and "/" in n)]
        cmp_map = [("terraform", "is-terraform-still-open-source", "Is Terraform still open source?"),
                   ("opentofu", "terraform-vs-opentofu-license", "Terraform vs OpenTofu license"),
                   ("vault", "hashicorp-license-change", "HashiCorp license change"),
                   ("consul", "hashicorp-license-change", "HashiCorp license change"),
                   ("nomad", "hashicorp-license-change", "HashiCorp license change"),
                   ("packer", "hashicorp-license-change", "HashiCorp license change"),
                   ("valkey", "redis-vs-valkey-license", "Redis vs Valkey license"),
                   ("redis", "redis-vs-valkey-license", "Redis vs Valkey license"),
                   ("elasticsearch", "elasticsearch-vs-opensearch-license", "Elasticsearch vs OpenSearch license"),
                   ("opensearch", "elasticsearch-vs-opensearch-license", "Elasticsearch vs OpenSearch license"),
                   ("mongo", "is-mongodb-open-source", "Is MongoDB open source?"),
                   ("pymongo", "is-mongodb-open-source", "Is MongoDB open source?"),
                   ("grafana", "agpl-vs-apache-2-0", "AGPL vs Apache-2.0"),
                   ("minio", "agpl-vs-apache-2-0", "AGPL vs Apache-2.0"),
                   ("akka", "busl-vs-mpl", "BUSL vs MPL-2.0"),
                   ("cockroach", "busl-vs-mpl", "BUSL vs MPL-2.0"),
                   ("sentry", "source-available-vs-open-source", "Source-available vs open source")]
        cmp_links = []
        for kw, cslug, label in cmp_map:
            if kw in disp.lower() and (cslug, label) not in cmp_links:
                cmp_links.append((cslug, label))
        if curs:
            cmp_links.append(("last-open-source-versions", "Last open-source versions table"))
        cmp_html = ""
        if cmp_links:
            cmp_html = "<h3>License comparisons</h3><ul>" + "".join(
                f'<li><a href="/compare/{cs}.html">{esc(lb)}</a></li>' for cs, lb in cmp_links) + "</ul>"
        rel_html = ""
        if related:
            rel_html = "<h3>Related packages</h3><ul>" + "".join(
                f'<li><a href="/packages/{pslug(s2, n2)}.html">{esc(meta(s2, n2)[0])}</a> '
                f'<span class="meta">({esc(s2)} · {esc(meta(s2, n2)[1])})</span></li>'
                for s2, n2 in related[:6]) + "</ul>"
        title = (f"{disp} license: is it still open source? | Clausedrift"
                 if curs or mm else
                 f"{disp} license ({(lat['licenses'][0].split(' AND ')[0] if lat['licenses'] else 'unknown')}) by version | Clausedrift")
        desc = (f"{disp} ({s}:{n}): latest probed {lat['version']} labeled "
                f"{', '.join(lat['licenses']) or 'unknown'} ({RISK_LABEL.get(lat['risk'], lat['risk'])}). "
                + (f"{len(mm)} probed versions are mislabeled vs the curated record. " if mm else "")
                + blurb)[:300]
        body = f"""
<p class="crumbs"><a href="/">Home</a> / <a href="/packages/">Packages</a> / {esc(disp)}</p>
<h2>{esc(disp)} license history</h2>
<p class="sub">{esc(blurb)}</p>
<div class="kv">
<div class="card"><b>Package</b><code>{esc(s)}:{esc(n)}</code></div>
<div class="card"><b>Category</b>{esc(cat)}</div>
<div class="card"><b>Latest probed</b>{esc(lat['version'])} ({esc(lat['published'])})</div>
<div class="card"><b>Registry label</b>{lic_html(lat['licenses'])} {badge(lat['risk'])}</div>
<div class="card"><b>Probes / mismatches</b>{len(v)} probed · {len(mm)} mismatched</div>
</div>
<div class="watchrow">{watch_btn(s, n, disp, f"/packages/{pslug(s, n)}.html")}
<span class="meta">Save {esc(disp)} to your free watchlist
(alert sending is not live yet, so no email is sent today).
<a href="/account.html">Your watchlist</a> · <a href="https://github.com/shjeon0708/clausedrift" rel="noopener">GitHub</a></span></div>
{f'<div class="note"><strong>Watch out:</strong> {esc(caution)}</div>' if caution else ''}
{mm_html}
{('<h3>Curated relicensing record</h3>' + cur_html) if cur_html else '<div class="okbox">No curated relicensing event on record for this package. That means no vendor-announced license change we have verified — not a guarantee. Your free watchlist can track this package.</div>'}
{tr_html}
<h3>Probed version timeline</h3>
<p class="meta">Up to 16 sampled versions from deps.dev (earliest, default, first of each
major.minor). Snapshot {esc(ts)}. <a href="/methodology.html">How probing works</a>.</p>
<div class="tblwrap"><table><tr><th>Version</th><th>Published</th><th>Registry license</th><th>Risk class</th></tr>
{timeline_rows}</table></div>
<h3>What to check before you upgrade</h3>
<ul>
<li>Compare the license file in the exact version you ship — not the registry label.</li>
<li>If a curated event above applies, note the last open-source line and decide: pin, fork, pay, or accept the new terms.</li>
<li>Check whether your policy bans source-available (BUSL/SSPL/FSL) or strong copyleft (AGPL) — they are different risks.</li>
<li>For client libraries, check the server license separately.</li>
</ul>
{cmp_html}
{rel_html}
<p><a href="/packages/">← All watched packages</a> · <a href="/licenses/">License guides</a> ·
<a href="/signup.html">Free watchlist</a></p>
"""
        write(f"/packages/{pslug(s, n)}.html", layout(title, desc, f"/packages/{pslug(s, n)}.html", body,
              jsonld={"@context": "https://schema.org", "@type": "BreadcrumbList",
                      "itemListElement": [
                          {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
                          {"@type": "ListItem", "position": 2, "name": "Packages", "item": SITE_URL + "/packages/"},
                          {"@type": "ListItem", "position": 3, "name": disp,
                           "item": f"{SITE_URL}/packages/{pslug(s, n)}.html"}]}), "0.8")

    # ---------------------------------------------------------- license guides
    lic_cards = "".join(f"""<article class="pcard"><div>{badge(cls)}</div>
<h3><a href="/licenses/{lslug}.html">{esc(name)}</a></h3><p>{esc(one)}</p>
<div class="meta">{esc(spdx)} · {esc(used)}</div></article>"""
                        for lslug, name, spdx, cls, one, can, cannot, used, watch in LICENSES)
    write("/licenses/index.html", layout(
        "BUSL, SSPL, FSL, AGPL licenses explained — commercial use rules | Clausedrift",
        "Plain-English guides to the licenses behind relicensing events: BUSL-1.1, SSPL-1.0, FSL-1.1, "
        "Elastic License 2.0, RSALv2, AGPL-3.0, MPL-2.0, Apache-2.0 and MIT/BSD — what you can and cannot do.",
        "/licenses/", f"""
<p class="crumbs"><a href="/">Home</a> / License guides</p>
<h2>License guides</h2>
<p class="sub">The licenses that show up when a project relicenses — plus the permissive ones
they relicense <em>from</em>. Source-available is not open source; AGPL is open source but
strong copyleft. That distinction drives most policy decisions.</p>
<div class="grid">{lic_cards}</div>
""", og="og-licenses.png"), "0.9")
    for lslug, name, spdx, cls, one, can, cannot, used, watch in LICENSES:
        users = [c for c in curated if spdx.split()[0] in c["new_license"] or spdx.split()[0] in c["old_license"]]
        users_html = ""
        if users:
            users_html = "<h3>Relicensing events involving this license</h3><ul>" + "".join(
                f'<li>{esc(c["effective_date"])} — <strong>{esc(c["product"])}</strong>: '
                f'{esc(c["old_license"])} → {esc(c["new_license"])} '
                f'(first affected {esc(c["first_affected_version"])})</li>' for c in
                sorted(users, key=lambda c: c["effective_date"], reverse=True)) + \
                '</ul><p><a href="/timeline.html">Full relicensing timeline →</a></p>'
        others = "".join(f'<li><a href="/licenses/{o[0]}.html">{esc(o[1])}</a> '
                         f'<span class="meta">({esc(o[2])})</span></li>'
                         for o in LICENSES if o[0] != lslug)
        lic_titles = {
            "busl-1-1": "BUSL-1.1 license explained: is it open source?",
            "sspl-1-0": "SSPL license explained — is MongoDB's license open source?",
            "fsl-1-1": "FSL-1.1 license explained: Sentry Functional Source",
            "elastic-license-2-0": "Elastic License 2.0 explained: restrictions",
            "rsalv2": "RSALv2 license explained — Redis Source Available License",
            "agpl-3-0": "AGPL-3.0 license explained: network copyleft",
            "mpl-2-0": "MPL-2.0 license explained: Mozilla Public License",
            "apache-2-0": "Apache-2.0 license explained: commercial use",
            "mit-bsd": "MIT vs BSD license explained — permissive licenses compared"}
        write(f"/licenses/{lslug}.html", layout(
            f"{lic_titles.get(lslug, name + ' explained')} | Clausedrift",
            f"{one} Used by: {used}. What you can do, what you cannot, and what to watch for.",
            f"/licenses/{lslug}.html", f"""
<p class="crumbs"><a href="/">Home</a> / <a href="/licenses/">License guides</a> / {esc(name)}</p>
<h2>{esc(name)} <span class="meta">({esc(spdx)})</span> {badge(cls)}</h2>
<p class="sub">{esc(one)}</p>
<div class="kv"><div class="card"><b>Risk class</b>{RISK_LABEL[cls]}</div>
<div class="card"><b>OSI-approved open source</b>{'Yes' if cls != 'source-available' else 'No — source-available'}</div>
<div class="card"><b>Seen in</b>{esc(used)}</div></div>
<h3>You can</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in can)}</ul>
<h3>You cannot / must</h3><ul>{''.join(f'<li>{esc(x)}</li>' for x in cannot)}</ul>
<div class="note"><strong>Watch out:</strong> {esc(watch)}</div>
{users_html}
<h3>Compare this license</h3><ul>
<li><a href="/compare/busl-vs-mpl.html">BUSL vs MPL-2.0</a></li>
<li><a href="/compare/sspl-vs-agpl.html">SSPL vs AGPL</a></li>
<li><a href="/compare/agpl-vs-apache-2-0.html">AGPL vs Apache-2.0</a></li>
<li><a href="/compare/source-available-vs-open-source.html">Source-available vs open source</a></li></ul>
<h3>Other license guides</h3><ul>{others}</ul>
<p class="meta">Plain-English summary, not legal advice. Read the actual license text for the
version you ship.</p>
""", og="og-licenses.png",
            jsonld={"@context": "https://schema.org", "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
                        {"@type": "ListItem", "position": 2, "name": "License guides", "item": SITE_URL + "/licenses/"},
                        {"@type": "ListItem", "position": 3, "name": name,
                         "item": f"{SITE_URL}/licenses/{lslug}.html"}]}), "0.8")


    # ---------------------------------------------------------- compare (long-tail)
    def tbl_html(head, rows):
        return ("<div class='tblwrap'><table><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head)
                + "</tr>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>"
                                    for r in rows) + "</table></div>")
    cmp_cards = "".join(
        f"""<article class="pcard"><h3><a href="/compare/{c['slug']}.html">{esc(c['h1'])}</a></h3>
<p>{esc(c['desc'])}</p></article>""" for c in COMPARE_PAGES)
    write("/compare/index.html", layout(
        "License comparisons — BUSL vs MPL, SSPL vs AGPL, Redis vs Valkey | Clausedrift",
        "Side-by-side license comparisons and 'is it still open source?' answers: Terraform, "
        "OpenTofu, Redis, Valkey, Elasticsearch, OpenSearch, MongoDB, BUSL, SSPL, AGPL, MPL.",
        "/compare/", f"""
<p class="crumbs"><a href="/">Home</a> / Comparisons</p>
<h2>License comparisons</h2>
<p class="sub">The searches people run when a project relicenses — answered from our
curated registry and snapshots, with the version cutoffs that matter.</p>
<div class="grid">{cmp_cards}</div>
""", og="og-compare.png"), "0.9")
    for c in COMPARE_PAGES:
        secs = ""
        if c.get("special") == "last_open":
            rows = []
            for e in sorted(curated, key=lambda e: e["product"]):
                pkg_link = (f'<a href="/packages/{pslug(e["system"], e["name"])}.html">{esc(e["product"])}</a>'
                            if (e["system"], e["name"]) in pkgs else esc(e["product"]))
                rows.append([pkg_link, esc(e["old_license"]), f"<strong>{esc(e['last_open_version'])}</strong>",
                             esc(e["new_license"]), esc(e["first_affected_version"]),
                             esc(e["effective_date"]),
                             f'<a href="{esc(e["source_url"])}" rel="noopener">announcement</a>'])
            secs += "<h3>Last open-source / pre-change version by product</h3>" + tbl_html(
                ["Product", "Old license", "Last old-terms line", "New license",
                 "First affected", "Announced", "Source"], rows)
            secs += ("<p class='meta'>'Last old-terms line' is the last version under the "
                     "previous license; for AGPL-option events (Elasticsearch 8.16, Redis 8) "
                     "open source returned under AGPL-3.0 instead. Full detail on the "
                     "<a href='/timeline.html'>timeline</a>.</p>")
        for head, paras, table in c["sections"]:
            secs += f"<h3>{esc(head)}</h3>"
            for para in paras or []:
                secs += f"<p>{para}</p>"
            if table:
                secs += tbl_html(table[0], [[esc(cell) for cell in r] for r in table[1]])
        faq_items = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>"
                            for q, a in c["faqs"])
        rel = "".join(f'<li><a href="{esc(href)}">{esc(label)}</a></li>'
                      for label, href in c["related"])
        body = f"""
<p class="crumbs"><a href="/">Home</a> / <a href="/compare/">Comparisons</a> / {esc(c['h1'])}</p>
<h2>{esc(c['h1'])}</h2>
<p class="sub">{c['lede']}</p>
{secs}
<div class="okbox"><strong>Bottom line:</strong> {c['verdict']}</div>
<h3>Frequently asked</h3>
{faq_items}
<h3>Related</h3><ul>{rel}</ul>
<p class="meta">Facts from the curated registry ({len(curated)} vendor-announced events)
and deps.dev snapshots; latest collection {esc(ts)}. Automated summary, not legal advice —
verify against the license file in the exact version you ship.
<a href="/methodology.html">Methodology</a> · <a href="/signup.html">Free watchlist</a></p>
"""
        write(f"/compare/{c['slug']}.html", layout(
            f"{c['title']} | Clausedrift", c["desc"], f"/compare/{c['slug']}.html",
            body, og="og-compare.png",
            jsonld=[{"@context": "https://schema.org", "@type": "FAQPage",
                     "mainEntity": [{"@type": "Question", "name": q,
                                     "acceptedAnswer": {"@type": "Answer", "text": a}}
                                    for q, a in c["faqs"]]},
                    {"@context": "https://schema.org", "@type": "BreadcrumbList",
                     "itemListElement": [
                         {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
                         {"@type": "ListItem", "position": 2, "name": "Comparisons", "item": SITE_URL + "/compare/"},
                         {"@type": "ListItem", "position": 3, "name": c["h1"],
                          "item": f"{SITE_URL}/compare/{c['slug']}.html"}]}]), "0.85")

    # ---------------------------------------------------------- timeline
    tl = "".join(f"""<li><span class="when">{esc(c['effective_date'])}</span>
<h3>{esc(c['product'])}: {esc(c['old_license'])} → {esc(c['new_license'])}</h3>
<p>{esc(c['note'])}</p>
<p class="meta">First affected <strong>{esc(c['first_affected_version'])}</strong> · last open-source line
<strong>{esc(c['last_open_version'])}</strong> · <a href="{esc(c['source_url'])}" rel="noopener">vendor announcement</a>
{f' · <a href="/packages/{pslug(c["system"], c["name"])}.html">package page</a>' if (c['system'], c['name']) in pkgs else ''}</p></li>"""
                 for c in sorted(curated, key=lambda c: c["effective_date"], reverse=True))
    write("/timeline.html", layout(
        "Open-source relicensing timeline — Redis, Elastic, MongoDB, HashiCorp, Sentry | Clausedrift",
        f"{len(curated)} vendor-announced relicensing events with effective dates, first-affected and "
        "last open-source versions: MongoDB SSPL, Elastic, Grafana AGPL, HashiCorp BUSL, Redis RSAL/AGPL, Liquibase FSL, lakeFS BUSL, Dragonfly DSAL, Redpanda and CockroachDB going closed.",
        "/timeline.html", f"""
<p class="crumbs"><a href="/">Home</a> / Timeline</p>
<h2>Relicensing timeline</h2>
<p class="sub">Every curated event we track, newest first. Each entry carries the announcement
date, the first affected version and the last open-source line — the three facts you need when
deciding whether to pin, fork, pay or migrate. Registry labels for several of these still show
the old license; see the <a href="/">live mismatch feed</a> and the <a href="/compare/last-open-source-versions.html">last open-source versions table</a>.</p>
<ul class="timeline">{tl}</ul>
<p class="meta">Registry grows only with vendor-announced, source-linked entries.
<a href="/methodology.html">Verification rules</a>.</p>
""", og="og-timeline.png"), "0.9")

    # ---------------------------------------------------------- FAQ
    faq_html = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>"
                       for q, a in FAQS)
    write("/faq.html", layout(
        "FAQ — can I still use Terraform? BUSL vs SSPL vs AGPL | Clausedrift",
        "Answers: last open-source Terraform/Vault/Consul versions, why SBOMs mislabel BUSL as MPL-2.0, "
        "Redis and Elasticsearch license status, driver-vs-server traps, and how detection works.",
        "/faq.html", f"""
<p class="crumbs"><a href="/">Home</a> / FAQ</p>
<h2>Frequently asked questions</h2>
<p class="sub">The questions that spike at every relicensing event, answered from our snapshots
and the curated registry.</p>
{faq_html}
<h3>Go deeper</h3><ul>
<li><a href="/compare/is-terraform-still-open-source.html">Is Terraform still open source?</a></li>
<li><a href="/compare/busl-vs-mpl.html">BUSL vs MPL-2.0</a></li>
<li><a href="/compare/sspl-vs-agpl.html">SSPL vs AGPL</a></li>
<li><a href="/compare/last-open-source-versions.html">Last open-source versions table</a></li></ul>
<p style="margin-top:26px"><a class="btn" href="/packages/">Check your packages</a>
<a class="btn ghost" href="https://github.com/shjeon0708/clausedrift" rel="noopener">GitHub (MIT)</a></p>
""", jsonld={"@context": "https://schema.org", "@type": "FAQPage",
             "mainEntity": [{"@type": "Question", "name": q,
                             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]}), "0.8")

    # ---------------------------------------------------------- sample report
    write("/sample-report.html", layout(
        "Sample license drift report | Clausedrift",
        f"Free sample report from the latest collection ({ts}): {len(mismatches)} registry/curated "
        f"mismatches across {len(mm_products)} products, {len(pkgs)} packages, {len(curated)} curated "
        "events. Free and open source (MIT).",
        "/sample-report.html", f"""
<p class="crumbs"><a href="/">Home</a> / Sample report</p>
<h2>Sample report</h2>
<p class="sub">This is a real sample, generated from the latest collection
(<strong>{esc(ts)}</strong>). Clausedrift is free and open source (MIT);
alert sending is not live yet. Automated summary, not legal advice.</p>
<div class="kv">
<div class="card"><b>Packages watched</b>{len(pkgs)} ({esc(eco_summary)})</div>
<div class="card"><b>Curated events</b>{len(curated)} across {len(curated_products)} products</div>
<div class="card"><b>Mismatches</b>{len(mismatches)} probed versions, {len(mm_products)} products, {len(mm_vendors)} vendors</div>
<div class="card"><b>Snapshot history</b>{total_snaps:,} rows, {runs} collection timestamps</div>
</div>
<div class="coverage-note">{coverage_note}</div>
<h3>1 · Registry label vs. curated record (all mismatches in the latest snapshot)</h3>
<p>Each row is a probed version whose deps.dev registry label disagrees with the
vendor-announced license. Rows touching <em>your</em> watchlist are the ones to review first.</p>
<div class="tblwrap"><table><tr><th>Product</th><th>Version (published)</th>
<th>Registry says</th><th>Curated record says</th></tr>{mm_rows}</table></div>
<h3>2 · What you would do with each finding</h3>
<ul>
<li><strong>Pin</strong> to the last open-source line (see the
<a href="/compare/last-open-source-versions.html">last open-source versions table</a>), or</li>
<li><strong>Fork</strong> to the community replacement where one exists (OpenTofu, Valkey, OpenSearch), or</li>
<li><strong>Accept</strong> the source-available terms after checking the vendor grant, or</li>
<li><strong>Pay</strong> the vendor for a commercial license — from knowledge, not from a surprise audit.</li>
</ul>
<p class="meta">Sources: registry labels from the deps.dev API v3; curated events link their
vendor announcement on the <a href="/timeline.html">timeline</a>; method and limitations on
the <a href="/methodology.html">methodology page</a>. Latest collection {esc(ts)}.
Corrections: <a href="mailto:radarcheck.help@gmail.com">radarcheck.help@gmail.com</a>.</p>
<p><a class="btn" href="/signup.html">Create free account</a>
<a class="btn ghost" href="https://github.com/shjeon0708/clausedrift" rel="noopener">GitHub (MIT)</a></p>
"""), "0.7")

    # ---------------------------------------------------------- methodology
    write("/methodology.html", layout(
        "Methodology — how license drift detection works | Clausedrift",
        "How we snapshot deps.dev license labels across versions, classify risk, curate vendor-announced "
        "relicensing events, and flag registry/curated mismatches — including honest limitations.",
        "/methodology.html", f"""
<p class="crumbs"><a href="/">Home</a> / Methodology</p>
<h2>Methodology</h2>
<p class="sub">Detection you can audit. Every number on this site comes from the pipeline below;
the raw output is public in <a href="/data.json">data.json</a>.</p>
<h3>1 · Collect</h3>
<p>For each of {len(pkgs)} watched packages ({esc(eco_summary)}) we query the
<a href="https://blog.deps.dev/api/" rel="noopener">deps.dev API v3</a> (Open Source Insights,
no key required) and probe up to 16 versions: earliest, registry default, and the first release
of each major.minor line, stride-capped. Probing every version is infeasible — Terraform alone
has ~8,000 — so transitions are reported honestly as “between probe A and B”.</p>
<h3>2 · Classify</h3>
<p>Labels are classified permissive (MIT, Apache-2.0, BSD) &lt; weak copyleft (MPL-2.0, LGPL)
&lt; strong copyleft (GPL, AGPL) &lt; source-available (BUSL, SSPL, FSL, Elastic-2.0, RSALv2).
Compound SPDX expressions (<code>MIT OR Apache-2.0</code>) are split before classifying.
<code>non-standard</code> labels are registry noise and treated as unknown.</p>
<h3>3 · Curate</h3>
<p>The curated registry holds {len(curated)} vendor-announced relicensing events across
{len(curated_products)} products, each with
effective date, first-affected version, last open-source line and a source link. Entries are
added only with a vendor announcement — never from label changes alone. Server products
(MongoDB, Redis, Sentry) are curated even though only their client libraries exist as packages,
because the driver-vs-server gap is where exposure hides.</p>
<h3>4 · Cross-check</h3>
<p>A mismatch is flagged when a probed version published on/after a curated effective date
carries none of the curated license options (normalizing <code>-only</code>/<code>-or-later</code>
suffixes). “Added option” events (Elastic/Redis adding AGPLv3) never flag, because the old
options remain valid. Latest run ({esc(ts)}): <strong>{len(mismatches)} mismatched probed
versions</strong> across {len(mm_products)} products from {len(mm_vendors)} vendors
({esc(', '.join(mm_products))}).</p>
<div class="coverage-note">{coverage_note}</div>
<h3>Limitations, stated plainly</h3>
<ul>
<li>Probe sampling can miss the exact transition version; curated first-affected versions fill that gap for known events.</li>
<li>Some Go-module metadata on deps.dev is stale (Grafana, CockroachDB, Valkey defaults are years old; Dragonfly/Redpanda Go metadata lags their server releases). We flag those packages instead of presenting stale labels as current.</li>
<li>Registry labels describe metadata, not the license file in the artifact. Always verify the exact version you ship.</li>
<li>This is an automated summary, not legal advice.</li>
</ul>
<div class="photo-band">
<figure><img src="/assets/photos/server-rack.jpg" width="1127" height="615" loading="lazy"
alt="Close-up of server drive bays with status lights in a data center">
<figcaption class="photo-credit">Photo: <a href="https://www.pexels.com/photo/light-on-computer-hardware-17489150/" rel="noopener">panumas nikhomkhai on Pexels</a></figcaption></figure>
<div><h3>Why snapshots, not just scans</h3>
<p>A scan tells you what the label says today. A snapshot history proves when it
changed — and whether it ever matched the vendor announcement. That history cannot be
recreated after the fact, which is why collection is scheduled to run whether or not
anyone is looking. The dataset so far is {runs} collection timestamps
({total_snaps:,} rows); several early timestamps were same-day reruns, so treat the
history as starting 2026-12-23, not as a long daily series.</p></div>
</div>
<h3>Current dataset</h3>
<div class="kv">
<div class="card"><b>Latest collection</b>{esc(ts)}</div>
<div class="card"><b>Collection timestamps</b>{runs}</div>
<div class="card"><b>Snapshot rows</b>{total_snaps:,}</div>
<div class="card"><b>Packages / events</b>{len(pkgs)} / {len(curated)} ({len(curated_products)} products)</div>
</div>
<p><a href="/check.html">Dependency check (in-browser)</a> · <a href="/data.json">Download raw data (JSON)</a> · <a href="/packages/">Browse packages</a> ·
<a href="/sample-report.html">Sample report</a></p>
<h3>Corrections and contact</h3>
<p>Spotted a wrong label, a missing relicensing event, or a stale curated entry? Email
<a href="mailto:radarcheck.help@gmail.com">radarcheck.help@gmail.com</a> with the package,
version and vendor source link. Curated entries are only added or changed with a vendor
announcement. Note: alert <em>sending</em> is not live yet — watchlists record preferences
only; Clausedrift is free and open source (MIT).</p>
"""), "0.7")


    # ---------------------------------------------------------- dependency check
    # Client-side only: web_src/check.js parses the pasted manifest in the
    # browser and matches it against the watchlist data embedded below.
    # The pasted text is never sent to a server (no fetch in check.js).
    def _threshold(ev):
        m = re.search(r"v?(\d+\.\d+(?:\.\d+)?)", ev["first_affected_version"])
        return m.group(1) if m else None
    check_data = {"snapshot": ts, "packages": [
        {"system": s2, "name": n2, "display": meta(s2, n2)[0],
         "url": f"/packages/{pslug(s2, n2)}.html",
         "caution": meta(s2, n2)[3],
         "serverNote": (s2, n2) in {
             ("npm", "@elastic/elasticsearch"), ("npm", "mongodb"),
             ("npm", "redis"), ("npm", "@sentry/node"),
             ("pypi", "sentry-sdk"), ("pypi", "pymongo"),
             ("pypi", "redis"), ("pypi", "elasticsearch")},
         "probes": len(v2),
         "latest": {"version": latest(v2)["version"],
                    "published": latest(v2)["published"],
                    "licenses": latest(v2)["licenses"],
                    "risk": latest(v2)["risk"]},
         "mismatchCount": len(mm_by_pkg.get((s2, n2), [])),
         "mismatchVersions": [m["version"] for m in mm_by_pkg.get((s2, n2), [])],
         "events": [{"product": c["product"], "oldLicense": c["old_license"],
                     "newLicense": c["new_license"],
                     "effectiveDate": c["effective_date"],
                     "firstAffected": c["first_affected_version"],
                     "lastOpen": c["last_open_version"],
                     "threshold": _threshold(c),
                     "thresholdAll": c["old_license"].strip().startswith("—")}
                    for c in cur_by_pkg.get((s2, n2), [])]}
        for (s2, n2), v2 in sorted(pkgs.items())]}
    check_json = json.dumps(check_data, ensure_ascii=False).replace("</", "<\\/")
    watch_rows = "".join(
        f'<tr><td><span class="badge b-sys">{esc(s2)}</span></td>'
        f'<td><a href="/packages/{pslug(s2, n2)}.html">{esc(meta(s2, n2)[0])}</a><br>'
        f'<code>{esc(s2)}:{esc(n2)}</code></td>'
        f'<td>{esc(latest(v2)["version"])}</td>'
        f'<td>{lic_html(latest(v2)["licenses"])}</td>'
        f'<td>{len(mm_by_pkg.get((s2, n2), [])) or "—"}</td></tr>'
        for (s2, n2), v2 in sorted(pkgs.items(), key=lambda kv: meta(*kv[0])[0].lower()))
    write("/check.html", layout(
        "Dependency license check — paste package.json, requirements.txt or go.mod | Clausedrift",
        f"Paste a dependency manifest and match it, entirely in your browser, against the "
        f"{len(pkgs)}-package Clausedrift watchlist: known registry-label mismatches, curated "
        f"relicensing cutoffs, and an honest not-covered count. Nothing is uploaded.",
        "/check.html", f"""
<p class="crumbs"><a href="/">Home</a> / Dependency check</p>
<h2>Check your dependencies against the watchlist</h2>
<p class="sub">Paste a <code>package.json</code>, <code>requirements.txt</code>,
<code>go.mod</code>, <code>Cargo.toml</code> or <code>pom.xml</code> (or a plain list like
<code>npm:react@19.1.0</code>, one per line). The checker parses it
<strong>entirely in your browser</strong> and matches each entry against the
{len(pkgs)} packages Clausedrift watches ({esc(eco_summary)}), flagging known
registry-label mismatches and curated relicensing cutoffs.</p>
<div class="okbox"><strong>Your pasted text stays on this device.</strong> Parsing and
matching run in JavaScript on this page against watchlist data embedded in the page.
The checker makes no network request with your text, uploads nothing, and stores
nothing. (Loading this page itself, like any web page, fetches its HTML/CSS/JS.)</div>
<div class="coverage-note">{coverage_note}</div>
<form class="check-form" id="dep-check-form">
<div class="field"><label for="dep-input">Dependency file contents</label>
<textarea id="dep-input" rows="12" spellcheck="false" autocomplete="off"
placeholder="Paste package.json, requirements.txt, go.mod, Cargo.toml or pom.xml contents here…"></textarea>
<p class="hint">Direct dependencies as written in the file. Transitive dependencies,
lockfile resolution, <code>replace</code> directives and workspace-inherited versions
are not resolved — a range like <code>^1.6.0</code> is checked against the version
written in the spec, and the result says so.</p></div>
<div class="check-actions">
<div class="field"><label for="dep-format">Format</label>
<select id="dep-format">
<option value="auto">Auto-detect</option>
<option value="package.json">package.json</option>
<option value="requirements.txt">requirements.txt</option>
<option value="go.mod">go.mod</option>
<option value="Cargo.toml">Cargo.toml</option>
<option value="pom.xml">pom.xml</option>
<option value="plain">Plain list</option>
</select></div>
<button class="btn" type="submit">Check against the {len(pkgs)}-package watchlist</button>
<button class="btn ghost" type="button" id="dep-clear">Clear</button>
</div>
<p class="meta">No manifest handy? Load a sample:
<button class="btn ghost small" type="button" data-sample="package.json">package.json</button>
<button class="btn ghost small" type="button" data-sample="requirements.txt">requirements.txt</button>
<button class="btn ghost small" type="button" data-sample="go.mod">go.mod</button></p>
</form>
<div id="dep-results" aria-live="polite"></div>
<script type="application/json" id="ldw-check-data">{check_json}</script>
<script src="/assets/check.js" defer></script>
<h3>How to read the result</h3>
<ul>
<li><strong>Known registry-label mismatch</strong> — in the latest snapshot
({esc(ts)}), probed versions of this product carry a deps.dev label that disagrees with
the vendor-announced license. That is {len(mismatches)} probed versions across
{len(mm_products)} products from {len(mm_vendors)} vendors in total, not a claim about
every version ever released.</li>
<li><strong>Curated license change applies</strong> — your parsed version is at or past
the first-affected version of a vendor-announced relicensing event
({len(curated)} events across {len(curated_products)} products). The registry label may
or may not have caught up; the package page shows both.</li>
<li><strong>Watched, no curated event / predates the change</strong> — the package is in
the {len(pkgs)} and nothing curated applies to the parsed version. Not a guarantee:
verify the license file in the exact version you ship, and for client libraries check
the server license separately.</li>
<li><strong>Not covered</strong> — outside the {len(pkgs)}-package watchlist. The checker
has no data and draws no conclusion.</li>
</ul>
<h3>The whole watchlist ({len(pkgs)} packages)</h3>
<p class="sub">Everything the checker knows, so the coverage limit is visible before you
paste anything. Latest collection {esc(ts)}.</p>
<div class="tblwrap" tabindex="0"><table>
<tr><th>Ecosystem</th><th>Package</th><th>Latest probed</th><th>Registry label</th><th>Mismatched probes</th></tr>
{watch_rows}</table></div>
<p class="meta">Method and limitations: <a href="/methodology.html">methodology</a> ·
raw data: <a href="/data.json">data.json</a> · free and open source (MIT),
no account needed.</p>
"""), "0.9")


    # ---------------------------------------------------------- accounts
    # Login / signup / my page. Behaviour lives in web_src/auth.js;
    # backend is Supabase (supabase/schema.sql) once supabase-config.js
    # is filled in, localStorage-only until then. noindex + excluded
    # from the sitemap below.
    write("/login.html", layout(
        "Sign in | Clausedrift",
        "Sign in to your Clausedrift account to manage your package watchlist and license-change alerts.",
        "/login.html", """
<p class="crumbs"><a href="/">Home</a> / Sign in</p>
<div class="authgrid"><div class="formcard">
<h2>Sign in</h2>
<p class="sub">Your watchlist, alert signups and plan status live on
<a href="/account.html">My page</a>.</p>
<div class="formmsg" id="login-msg" hidden></div>
<form id="login-form" novalidate>
<div class="field"><label for="login-email">Email</label>
<input type="email" id="login-email" autocomplete="email" required placeholder="you@example.com"></div>
<div class="field"><label for="login-password">Password</label>
<input type="password" id="login-password" autocomplete="current-password" required></div>
<button class="btn block" type="submit">Sign in</button>
</form>
<p class="meta" style="margin-top:16px"><a href="/login.html#forgot" id="forgot-link">Forgot password?</a>
· No account yet? <a href="/signup.html">Create a free account</a></p>
</div></div>
""", noindex=True), "0.1")

    write("/signup.html", layout(
        "Create free account | Clausedrift",
        "Free Clausedrift account and watchlist. Free and open source (MIT); alert sending is not live yet.",
        "/signup.html", """
<p class="crumbs"><a href="/">Home</a> / Create free account</p>
<div class="authgrid"><div class="formcard">
<h2>Create free account</h2>
<p class="sub">Free account and watchlist. Clausedrift is free and open source (MIT) — no paid plans. Alert sending is not live yet.</p>
<div class="formmsg" id="signup-msg" hidden></div>
<form id="signup-form" novalidate>
<div class="field"><label for="signup-email">Email</label>
<input type="email" id="signup-email" autocomplete="email" required placeholder="you@example.com">
<p class="hint">Used for sign-in and, once alert delivery is live and verified, alerts.
We do not sell email addresses.</p></div>
<div class="field"><label for="signup-password">Password</label>
<input type="password" id="signup-password" autocomplete="new-password" required minlength="8">
<p class="hint">At least 8 characters.</p></div>
<div class="field"><label for="signup-password2">Repeat password</label>
<input type="password" id="signup-password2" autocomplete="new-password" required></div>
<button class="btn block" type="submit">Create free account</button>
</form>
<p class="meta" style="margin-top:16px">Already have an account?
<a href="/login.html">Sign in</a> · Packages you watched as a guest on this device
move into your account automatically.</p>
</div></div>
""", noindex=True), "0.1")

    write("/account.html", layout(
        "My page - watchlist | Clausedrift",
        "Your free Clausedrift watchlist and alert preferences.",
        "/account.html", """
<p class="crumbs"><a href="/">Home</a> / My page</p>
<div id="account-root">
<h2>My page</h2>
<div class="note" id="acct-banner">Loading your account…</div>
<div class="kv" id="acct-summary"></div>

<h3>Your watchlist</h3>
<div id="acct-watchlist"><div class="card">Loading…</div></div>

<div class="card">
<h3 style="margin-top:0">Add a package</h3>
<p class="sub">Any dependency, not just the public list — e.g. <code>npm:react</code>,
<code>go:github.com/hashicorp/terraform</code>, <code>pypi:requests</code>.</p>
<div class="formmsg" id="acct-add-msg" hidden></div>
<form id="acct-add-form">
<div class="field"><label for="add-system">Ecosystem</label>
<select id="add-system">
<option value="npm">npm</option><option value="go">Go</option>
<option value="pypi">PyPI</option><option value="maven">Maven</option>
<option value="cargo">Cargo</option><option value="nuget">NuGet</option>
<option value="rubygems">RubyGems</option><option value="other">Other</option>
</select></div>
<div class="field"><label for="add-name">Package name</label>
<input type="text" id="add-name" placeholder="react" autocomplete="off"></div>
<button class="btn" type="submit">Add to watchlist</button>
</form>
</div>

<div id="acct-guest" hidden>
<div class="card">
<h3 style="margin-top:0">Alert signup</h3>
<p class="sub">Alert sending is not live yet, so no email will be sent today. Leave the
email for alerts; it is stored on this device only until you create a free account
with the same email, which carries your watchlist over.</p>
<div class="formmsg" id="guest-alert-msg" hidden></div>
<form id="guest-alert-form">
<div class="field"><label for="guest-alert-email">Email</label>
<input type="email" id="guest-alert-email" autocomplete="email" placeholder="you@example.com"></div>
<button class="btn" type="submit">Save alert email</button>
</form>
</div>
</div>

<div id="acct-member" hidden>
<h3>Alert preferences</h3>
<div class="card">
<div class="formmsg" id="acct-prefs-msg" hidden></div>
<form id="acct-prefs-form">
<div class="field"><label class="switch">
<input type="checkbox" id="pref-alert-email"> Email me when a watched package changes</label>
<p class="hint">Master switch for when alert delivery goes live; no alert email is sent
yet. Per-package switches are in the watchlist table above.</p></div>
<div class="field">
<label for="pref-webhook">Webhook / Slack URL <span class="lockbadge" data-lock-badge></span></label>
<input type="url" id="pref-webhook" placeholder="https://hooks.slack.com/services/…">
<p class="hint">Webhook delivery is not live yet; when it ships,
alerts will be POSTed as JSON to this URL.</p></div>
<button class="btn" type="submit">Save preferences</button>
</form>
</div>

<h3>Account</h3>
<div class="card">
<div class="formmsg" id="acct-password-msg" hidden></div>
<form id="acct-password-form">
<div class="field"><label for="acct-new-password">New password</label>
<input type="password" id="acct-new-password" autocomplete="new-password" minlength="8">
<p class="hint">At least 8 characters. Also how you finish a password-reset link.</p></div>
<button class="btn ghost-dark" type="submit">Change password</button>
</form>
<p style="margin-top:18px"><button class="btn ghost-dark" type="button" id="acct-signout">Sign out</button></p>
</div>
</div>
</div>
""", noindex=True), "0.1")

    # ---------------------------------------------------------- 404 + sitemap
    write("/404.html", layout("Page not found | Clausedrift",
          "That page does not exist. Browse watched packages, the relicensing timeline, or license guides.",
          "/404.html", """
<h2>404 — page not found</h2>
<p class="sub">That license may have drifted. Try the
<a href="/packages/">watched packages</a>, <a href="/timeline.html">relicensing timeline</a>,
or <a href="/licenses/">license guides</a>.</p>
<p><a class="btn" href="/">Back to home</a></p>"""), "0.1")
    pages = [(p, pr) for p, pr in pages if "404" not in p
             and p not in ("/login.html", "/signup.html", "/account.html")]
    lastmod = ts[:10]
    def canon(p):
        return "/" if p == "/index.html" else p.removesuffix("index.html")
    urls = "".join(f'  <url><loc>{SITE_URL}{canon(p)}</loc>'
                   f'<lastmod>{lastmod}</lastmod><priority>{pr}</priority></url>\n'
                   for p, pr in pages)
    (WEB / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    (WEB / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"built web/: {len(pkgs)} packages, {len(pages)} pages, {len(trans)} transitions, "
          f"{len(mismatches)} mismatches, {len(curated)} curated, SITE_URL={SITE_URL}")

def free_section():
    return """
<p class="section-eyebrow">Free &amp; open source</p>
<h2>Free for everyone, MIT licensed</h2>
<p class="sub">Clausedrift has no paid plans. Use the public data, dependency checker
and watchlist for free, or run the code yourself from GitHub.</p>
<p><a class="btn" href="https://github.com/shjeon0708/clausedrift" rel="noopener">View source on GitHub</a>
<a class="btn ghost" href="/signup.html">Create free account</a></p>
"""

if __name__ == "__main__":
    main()
