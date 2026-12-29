"""Long-tail search pages: license comparisons and 'is X still open source?'
questions people actually type into search engines. Pure data; build_web.py
renders these into /compare/. Facts come from curated_transitions.json and
the license guides — no new claims are introduced here."""

COMPARE_PAGES = [
 {
  "slug": "is-terraform-still-open-source",
  "title": "Terraform license change: is it still open source?",
  "h1": "Is Terraform still open source? The license change, explained",
  "desc": "No — Terraform v1.6.0+ is BUSL-1.1 source-available, not open source. "
          "v1.5.x was the last MPL-2.0 line. What the BUSL restricts, what it allows, "
          "and why registry labels still say MPL-2.0.",
  "lede": "Short answer: <strong>no</strong>. Since v1.6.0 (announced 2023-08-10) Terraform "
          "ships under the <a href=\"/licenses/busl-1-1.html\">Business Source License 1.1 "
          "(BUSL-1.1)</a>, a source-available license that is not OSI-approved open source. "
          "Terraform v1.5.x and earlier remain <a href=\"/licenses/mpl-2-0.html\">MPL-2.0</a> "
          "forever — a license change never applies retroactively.",
  "sections": [
   ("Terraform license by version", None,
    (["Version", "License", "Open source?"],
     [["v1.5.x and earlier", "MPL-2.0", "Yes (OSI-approved)"],
      ["v1.6.0 and later", "BUSL-1.1 (source-available)", "No"],
      ["OpenTofu (fork)", "MPL-2.0", "Yes (OSI-approved)"]])),
   ("Can I still use Terraform for free, including commercially?",
    ["For most teams, yes. BUSL is not a paywall: internal and commercial production use "
     "is permitted within the Additional Use Grant. What it restricts is offering a "
     "competing hosted or managed Terraform-like service to third parties. The catch is "
     "policy, not price — if your compliance rules require OSI-approved licenses, "
     "Terraform v1.6.0+ no longer qualifies, however free it is."],
    None),
   ("Why does my SBOM still say Terraform is MPL-2.0?",
    ["Because SBOM and compliance tools inherit registry license labels, and the label "
     "never changed. In our latest deps.dev snapshot, every probed Terraform release from "
     "v1.6.0 onward is still labeled MPL-2.0 — one of 20 mislabeled HashiCorp versions we "
     "found in a single run. The <a href=\"/packages/go-github-com-hashicorp-terraform.html\">"
     "Terraform package page</a> shows the version-by-version evidence."],
    None),
  ],
  "verdict": "Running Terraform against your own infrastructure: BUSL rarely blocks you. "
             "Selling a hosted Terraform-like product, or operating under an OSI-only "
             "policy: pin v1.5.x, move to <a href=\"/compare/terraform-vs-opentofu-license.html\">"
             "OpenTofu</a>, or get a commercial license — and do not trust the registry label.",
  "faqs": [
   ("What is the last open-source version of Terraform?",
    "Terraform v1.5.x is the last MPL-2.0 line. v1.6.0 is the first BUSL-1.1 release."),
   ("Is BUSL-1.1 an open-source license?",
    "No. BUSL-1.1 is source-available: you can read and usually use the source, but it "
    "restricts competing hosted services and is not OSI-approved."),
   ("Does the Terraform license change affect old versions?",
    "No. Versions released under MPL-2.0 stay MPL-2.0. The BUSL terms apply from v1.6.0 onward."),
  ],
  "related": [("Terraform vs OpenTofu license", "/compare/terraform-vs-opentofu-license.html"),
              ("BUSL vs MPL-2.0", "/compare/busl-vs-mpl.html"),
              ("HashiCorp license change: all five products", "/compare/hashicorp-license-change.html"),
              ("Terraform package page", "/packages/go-github-com-hashicorp-terraform.html")],
 },
 {
  "slug": "terraform-vs-opentofu-license",
  "title": "Terraform vs OpenTofu license: BUSL-1.1 vs MPL-2.0 compared",
  "h1": "Terraform vs OpenTofu: the license difference",
  "desc": "Terraform v1.6.0+ is BUSL-1.1 source-available; OpenTofu is the MPL-2.0 "
          "community fork. Side-by-side license comparison and who should care.",
  "lede": "OpenTofu exists because of one event: HashiCorp moved Terraform from "
          "<a href=\"/licenses/mpl-2-0.html\">MPL-2.0</a> to "
          "<a href=\"/licenses/busl-1-1.html\">BUSL-1.1</a> in August 2023, and the "
          "community forked the last MPL-2.0 code. The tools read the same configuration; "
          "the licenses do not read the same at all.",
  "sections": [
   ("License comparison", None,
    (["", "Terraform (v1.6.0+)", "OpenTofu"],
     [["License", "BUSL-1.1", "MPL-2.0"],
      ["OSI-approved open source", "No — source-available", "Yes"],
      ["Commercial production use", "Yes, within the Additional Use Grant", "Yes"],
      ["Competing hosted service", "Restricted", "Allowed"],
      ["Governance", "Single vendor", "Linux Foundation"],
      ["Registry label trust", "Still mislabeled MPL-2.0 in deps.dev", "MPL-2.0, correctly labeled"]])),
   ("Who actually needs to switch?",
    ["If you run Terraform internally, BUSL's restriction probably never touches you — "
     "the switch is about policy and principle, not capability. If you sell a hosted "
     "product built on Terraform, or your customers' questionnaires ask 'is your stack "
     "open source?', MPL-2.0 OpenTofu removes a question BUSL forces you to answer."],
    None),
  ],
  "verdict": "License-wise OpenTofu is the drop-in escape hatch: same MPL-2.0 terms "
             "Terraform had before 2023. Staying on Terraform is defensible for internal "
             "use — just make it a decision, not an accident of a stale SBOM label.",
  "faqs": [
   ("Is OpenTofu really open source?",
    "Yes. OpenTofu is MPL-2.0, an OSI-approved license, governed by the Linux Foundation."),
   ("Can I use Terraform commercially under BUSL?",
    "Yes for your own infrastructure and products within the Additional Use Grant. "
    "Offering a competing hosted/managed Terraform service is the restricted case."),
  ],
  "related": [("Is Terraform still open source?", "/compare/is-terraform-still-open-source.html"),
              ("BUSL vs MPL-2.0", "/compare/busl-vs-mpl.html"),
              ("OpenTofu package page", "/packages/go-github-com-opentofu-opentofu.html"),
              ("Terraform package page", "/packages/go-github-com-hashicorp-terraform.html")],
 },
 {
  "slug": "hashicorp-license-change",
  "title": "HashiCorp license change: last MPL version of each product",
  "h1": "The HashiCorp license change: five products, their last-MPL versions",
  "desc": "Terraform, Vault, Consul, Nomad and Packer all moved MPL-2.0 to BUSL-1.1 in "
          "August 2023. Last open-source and first BUSL version for each — and why "
          "Consul/Packer registry labels even say MIT.",
  "lede": "On 2023-08-10 HashiCorp moved its whole product line from "
          "<a href=\"/licenses/mpl-2-0.html\">MPL-2.0</a> to "
          "<a href=\"/licenses/busl-1-1.html\">BUSL-1.1</a>. It was not just Terraform — "
          "and in our latest snapshot, registry labels for all five products still show "
          "the old license (Consul and Packer read MIT, which they never were).",
  "sections": [
   ("Last open-source version of each HashiCorp product", None,
    (["Product", "Last MPL-2.0 line", "First BUSL-1.1 release", "Registry label today"],
     [["Terraform", "v1.5.x", "v1.6.0", "MPL-2.0 (wrong)"],
      ["Vault", "v1.14.x", "v1.15.0", "MPL-2.0 / MIT (wrong)"],
      ["Consul", "v1.16.x", "v1.17.0", "MIT (wrong)"],
      ["Nomad", "v1.6.x", "v1.7.0", "MPL-2.0 (wrong)"],
      ["Packer", "v1.9.x", "v1.10.0", "MIT (wrong)"]])),
   ("What BUSL means for HashiCorp users",
    ["Internal and commercial production use stays permitted within each product's "
     "Additional Use Grant; offering a competing hosted service is restricted. The "
     "practical risk we measure is different: compliance tooling that reads registry "
     "labels will report these BUSL products as MPL-2.0 or MIT and wave them through "
     "policies they no longer satisfy. Per-product evidence is on the "
     "<a href=\"/packages/\">package pages</a>."],
    None),
  ],
  "verdict": "Pin the last MPL line, adopt a fork (OpenTofu for Terraform, OpenBao for "
             "Vault), buy commercial terms, or accept BUSL knowingly — all four are "
             "legitimate. The only bad option is believing the MIT/MPL label.",
  "faqs": [
   ("What is the last open-source version of HashiCorp Vault?",
    "Vault v1.14.x is the last MPL-2.0 line; v1.15.0 is the first BUSL-1.1 release. "
    "OpenBao is the MPL-2.0 fork."),
   ("Why does Consul show an MIT license?",
    "The registry label is simply wrong: Consul was MPL-2.0 until v1.16.x and BUSL-1.1 "
    "from v1.17.0. It was never MIT — our snapshots flag this as a label mismatch."),
  ],
  "related": [("Is Terraform still open source?", "/compare/is-terraform-still-open-source.html"),
              ("BUSL vs MPL-2.0", "/compare/busl-vs-mpl.html"),
              ("Last open-source versions table", "/compare/last-open-source-versions.html"),
              ("Vault package page", "/packages/go-github-com-hashicorp-vault.html")],
 },
 {
  "slug": "busl-vs-mpl",
  "title": "BUSL vs MPL-2.0: what's the difference?",
  "h1": "BUSL vs MPL-2.0: what actually changed",
  "desc": "MPL-2.0 is OSI open source with file-level copyleft; BUSL-1.1 is "
          "source-available with a competing-service restriction and a conversion date. "
          "The difference that matters for Terraform, Vault, Akka and CockroachDB users.",
  "lede": "This is the exact swap HashiCorp made in 2023, and the one your SBOM is "
          "least likely to show you: <a href=\"/licenses/mpl-2-0.html\">MPL-2.0</a> "
          "(open source) out, <a href=\"/licenses/busl-1-1.html\">BUSL-1.1</a> "
          "(source-available) in — while the registry label kept saying MPL-2.0.",
  "sections": [
   ("Side by side", None,
    (["", "MPL-2.0", "BUSL-1.1"],
     [["OSI-approved open source", "Yes", "No — source-available"],
      ["Use in proprietary products", "Yes", "Yes, within the Additional Use Grant"],
      ["Competing hosted service", "Allowed", "Restricted (grant varies by vendor)"],
      ["Copyleft", "File-level: MPL files stay MPL", "None — instead, a use restriction"],
      ["Converts to open source", "Already open source", "Yes, on the Change Date per version"],
      ["Seen in", "OpenTofu, Firefox; formerly Terraform/Vault", "Terraform, Vault, Consul, Nomad, Packer, CockroachDB, Akka"]])),
   ("The clause that matters",
    ["MPL-2.0 never asks what business you are in. BUSL does: each vendor writes an "
     "Additional Use Grant defining which production uses are permitted, typically "
     "excluding a hosted offering that competes with the vendor's paid product. Two "
     "BUSL products can therefore have materially different terms — read the grant in "
     "the version you ship, not a summary of BUSL in general."],
    None),
  ],
  "verdict": "For internal use the practical difference is often zero; for hosted "
             "products and OSI-only policies it is the whole ballgame. And because "
             "registries still label BUSL HashiCorp releases as MPL-2.0, this is the "
             "comparison your tooling will not make for you.",
  "faqs": [
   ("Is the Business Source License open source?",
    "No. BUSL is source-available, not OSI-approved. Each release converts to an "
    "open-source license (often Apache-2.0 or MPL-2.0) on its Change Date."),
   ("Can I use BUSL software commercially?",
    "Usually yes, within the vendor's Additional Use Grant. The standard restriction "
    "targets competing hosted/managed offerings."),
  ],
  "related": [("Is Terraform still open source?", "/compare/is-terraform-still-open-source.html"),
              ("Source-available vs open source", "/compare/source-available-vs-open-source.html"),
              ("BUSL-1.1 guide", "/licenses/busl-1-1.html"),
              ("MPL-2.0 guide", "/licenses/mpl-2-0.html")],
 },
 {
  "slug": "sspl-vs-agpl",
  "title": "SSPL vs AGPL: difference between Server Side Public License and AGPLv3",
  "h1": "SSPL vs AGPL: similar shape, very different reach",
  "desc": "AGPLv3 is OSI open source with a network copyleft clause. SSPL adds a service "
          "clause covering your whole stack and is not open source. MongoDB, "
          "Elasticsearch and Redis users, this is your comparison.",
  "lede": "<a href=\"/licenses/sspl-1-0.html\">SSPL-1.0</a> was modeled on "
          "<a href=\"/licenses/agpl-3-0.html\">AGPLv3</a> and then went further — far "
          "enough that OSI does not recognize it as open source. If you run MongoDB, "
          "Elasticsearch or Redis 7.4–7.8, the difference is not academic.",
  "sections": [
   ("Side by side", None,
    (["", "AGPL-3.0", "SSPL-1.0"],
     [["OSI-approved open source", "Yes", "No — source-available"],
      ["Network-use copyleft", "Modified versions run over a network must offer source", "Yes, plus the service clause below"],
      ["Offer as a hosted service", "Allowed, with source offer for modifications", "Only if your whole service stack is SSPL"],
      ["Internal commercial use", "Yes", "Yes"],
      ["Seen in", "Grafana, MinIO; Redis 8+ and Elasticsearch 8.16+ as an option", "MongoDB Server; Elasticsearch/Redis as an option"]])),
   ("The service clause",
    ["AGPL's network clause covers the program itself. SSPL section 13 covers the "
     "service around it: offer the software as a service and you must release the "
     "management, monitoring, backup, storage and hosting software you use to offer "
     "it, under SSPL. That is why cloud providers forked (OpenSearch) or waited for "
     "an AGPL option (Elasticsearch 8.16+, Redis 8+) instead of complying."],
    None),
  ],
  "verdict": "AGPL is a compliance obligation; SSPL is, for hosted offerings, "
             "effectively a prohibition unless you open-source your stack. Treat a "
             "move to AGPL as a policy event and SSPL as a different category entirely.",
  "faqs": [
   ("Is SSPL open source?",
    "No. SSPL is source-available and not OSI-approved, unlike AGPLv3 which is "
    "OSI-approved open source with strong copyleft."),
   ("Can I use MongoDB commercially under SSPL?",
    "Internal commercial use is fine. Offering MongoDB as a hosted service triggers "
    "the SSPL service clause covering your surrounding stack."),
  ],
  "related": [("Is MongoDB open source?", "/compare/is-mongodb-open-source.html"),
              ("Elasticsearch vs OpenSearch license", "/compare/elasticsearch-vs-opensearch-license.html"),
              ("SSPL-1.0 guide", "/licenses/sspl-1-0.html"),
              ("AGPL-3.0 guide", "/licenses/agpl-3-0.html")],
 },
 {
  "slug": "redis-vs-valkey-license",
  "title": "Redis vs Valkey license: RSALv2/SSPL/AGPL vs BSD explained",
  "h1": "Redis vs Valkey: the license story in one page",
  "desc": "Redis went BSD to RSALv2/SSPL (7.4) to tri-license with AGPLv3 (8+). "
          "Valkey, the community fork, stayed BSD-3-Clause. Which license applies to "
          "the version you run.",
  "lede": "Redis changed its server license twice in fourteen months; "
          "<a href=\"/packages/go-github-com-valkey-io-valkey.html\">Valkey</a>, forked "
          "from the last BSD release, never changed at all. Meanwhile the client "
          "libraries stayed MIT the whole time — which is why scanners missed it.",
  "sections": [
   ("Redis license by version", None,
    (["Version", "License", "Open source?"],
     [["Redis 7.2.x and earlier", "BSD-3-Clause", "Yes"],
      ["Redis 7.4–7.8", "RSALv2 / SSPL-1.0 (dual)", "No — source-available"],
      ["Redis 8+", "RSALv2 / SSPL-1.0 / AGPL-3.0 (tri-license)", "Yes, if you choose AGPL-3.0"],
      ["Valkey (all versions)", "BSD-3-Clause", "Yes"]])),
   ("Which one should you run, license-wise?",
    ["Running an unmodified server behind your own app: every option above is "
     "workable. Modifying the server or shipping it in a product: AGPL asks for your "
     "modifications, RSALv2 forbids selling it as a managed service, BSD asks for "
     "nothing but the copyright notice. If your policy bans AGPL, Valkey's BSD terms "
     "are the zero-questions option; if AGPL is acceptable, Redis 8+ is open source "
     "again."],
    None),
  ],
  "verdict": "The dangerous versions are 7.4–7.8: source-available only, sitting "
             "between two open-source eras. Check which line you actually deploy — "
             "your MIT client library will not tell you.",
  "faqs": [
   ("Is Redis open source again?",
    "Redis 8+ is tri-licensed RSALv2 / SSPL / AGPLv3, so yes under AGPLv3 terms. "
    "Redis 7.4–7.8 remains source-available only; 7.2.x and earlier is BSD."),
   ("What license is Valkey?",
    "BSD-3-Clause on every release. Valkey forked from Redis 7.2.4 after the 2024 "
    "license change and is governed by the Linux Foundation."),
  ],
  "related": [("SSPL vs AGPL", "/compare/sspl-vs-agpl.html"),
              ("RSALv2 guide", "/licenses/rsalv2.html"),
              ("Valkey package page", "/packages/go-github-com-valkey-io-valkey.html"),
              ("redis-py package page", "/packages/pypi-redis.html")],
 },
 {
  "slug": "elasticsearch-vs-opensearch-license",
  "title": "Elasticsearch vs OpenSearch license compared",
  "h1": "Elasticsearch vs OpenSearch: license compared",
  "desc": "Elasticsearch went Apache-2.0 to Elastic-2.0/SSPL (7.11) to tri-license "
          "with AGPLv3 (8.16). OpenSearch stayed Apache-2.0. Version-by-version table.",
  "lede": "Elasticsearch and OpenSearch split over a license change in 2021, then "
          "Elasticsearch partially came back in 2024. The client libraries stayed "
          "Apache-2.0 throughout — the server terms are what moved.",
  "sections": [
   ("License by version", None,
    (["Version", "License", "Open source?"],
     [["Elasticsearch 7.10.x and earlier", "Apache-2.0", "Yes"],
      ["Elasticsearch 7.11–8.15", "Elastic-2.0 / SSPL-1.0 (dual)", "No — source-available"],
      ["Elasticsearch 8.16+", "Elastic-2.0 / SSPL-1.0 / AGPL-3.0 (tri-license)", "Yes, if you choose AGPL-3.0"],
      ["OpenSearch (all versions)", "Apache-2.0", "Yes"]])),
   ("Choosing is an act, not a default",
    ["Since 8.16 you may use Elasticsearch under AGPLv3 — but that means accepting "
     "AGPL copyleft duties, not silently becoming Apache-2.0 again. The registry "
     "label for the server artifact tracks this one correctly (our snapshots show "
     "the tri-license), which makes Elasticsearch the counterexample to the "
     "HashiCorp mislabeling: detection works when labels are maintained."],
    None),
  ],
  "verdict": "Need permissive terms with no copyleft questions: OpenSearch. Fine with "
             "AGPL or Elastic's terms: current Elasticsearch is usable, but record "
             "which of the three licenses you chose — 'Elasticsearch license' is no "
             "longer a single answer.",
  "faqs": [
   ("Is Elasticsearch open source again?",
    "Since 8.16 Elasticsearch is tri-licensed Elastic-2.0 / SSPL / AGPLv3. Choosing "
    "AGPLv3 makes it OSI open source with copyleft duties. It is not Apache-2.0."),
   ("What license is OpenSearch?",
    "Apache-2.0. OpenSearch forked from Elasticsearch 7.10, the last Apache-2.0 line."),
  ],
  "related": [("SSPL vs AGPL", "/compare/sspl-vs-agpl.html"),
              ("Elastic License 2.0 guide", "/licenses/elastic-license-2-0.html"),
              ("Elasticsearch server package page", "/packages/maven-org-elasticsearch-elasticsearch.html"),
              ("OpenSearch JS client page", "/packages/npm-opensearch-project-opensearch.html")],
 },
 {
  "slug": "is-mongodb-open-source",
  "title": "Is MongoDB open source? SSPL license explained",
  "h1": "Is MongoDB open source? No — it's SSPL",
  "desc": "MongoDB Server moved AGPL-3.0 to SSPL-1.0 in 2018. The drivers stayed "
          "Apache-2.0, so dependency scanners report green. What SSPL allows and forbids.",
  "lede": "MongoDB Server has not been open source since 2018, when it moved from "
          "<a href=\"/licenses/agpl-3-0.html\">AGPL-3.0</a> to the "
          "<a href=\"/licenses/sspl-1-0.html\">Server Side Public License (SSPL-1.0)</a>. "
          "The trap: the drivers you actually import — "
          "<a href=\"/packages/npm-mongodb.html\">mongodb</a>, "
          "<a href=\"/packages/pypi-pymongo.html\">pymongo</a> — are Apache-2.0, so "
          "your dependency list looks permissive while the server carries SSPL terms.",
  "sections": [
   ("What SSPL means in practice", None,
    (["Use", "Allowed?"],
     [["Run MongoDB internally, including commercially", "Yes"],
      ["Modify MongoDB for your own use", "Yes"],
      ["Offer MongoDB as a hosted service to third parties", "Only if your whole service stack is released under SSPL"],
      ["Call it open source in a compliance questionnaire", "No — SSPL is not OSI-approved"]])),
   ("Last AGPL version",
    ["The 4.0 series straddles the change: pre-SSPL 4.0 releases and 3.6.x are "
     "AGPL-3.0. Anything current is SSPL. If a scanner or SBOM shows Apache-2.0 for "
     "'MongoDB', it is describing the driver, not the database."],
    None),
  ],
  "verdict": "For most applications SSPL changes nothing day to day. For hosted "
             "offerings and OSI-only policies it changes everything — and it hides "
             "behind an Apache-2.0 driver, which is exactly the blind spot this site "
             "exists to measure.",
  "faqs": [
   ("What license is MongoDB under?",
    "MongoDB Server is SSPL-1.0 (source-available, not OSI open source) since 2018. "
    "Official drivers such as pymongo and the Node.js driver are Apache-2.0."),
   ("Can I use MongoDB commercially for free?",
    "Yes for your own applications. Offering MongoDB itself as a hosted service "
    "triggers the SSPL service clause."),
  ],
  "related": [("SSPL vs AGPL", "/compare/sspl-vs-agpl.html"),
              ("SSPL-1.0 guide", "/licenses/sspl-1-0.html"),
              ("MongoDB Node.js driver page", "/packages/npm-mongodb.html"),
              ("PyMongo page", "/packages/pypi-pymongo.html")],
 },
]

COMPARE_PAGES += [
 {
  "slug": "source-available-vs-open-source",
  "title": "Source-available vs open source: BUSL, SSPL, FSL explained",
  "h1": "Source-available is not open source",
  "desc": "BUSL, SSPL, FSL, Elastic-2.0 and RSALv2 let you read the source but restrict "
          "competing hosted services and are not OSI-approved. How to tell them apart "
          "from AGPL, MPL and Apache.",
  "lede": "'Source-available' is the umbrella term for licenses where you can see the "
          "code but the vendor keeps a restriction open source forbids — almost always "
          "about offering a competing hosted service. It is the category behind every "
          "major relicensing fight since 2018.",
  "sections": [
   ("The source-available family", None,
    (["License", "Restriction in one line", "Converts to open source?", "Seen in"],
     [["BUSL-1.1", "No competing hosted offering (per-vendor grant)", "Yes, on the Change Date", "Terraform, Vault, Akka, lakeFS, ArangoDB"],
      ["Vendor community licenses (DSAL, Redpanda CE, CockroachDB SL)", "Free tier capped by vCPUs/cores/revenue; source may stop being published", "No", "Dragonfly 2.1+, Redpanda 26.3.1+, CockroachDB 24.3+"],
      ["SSPL-1.0", "Hosted service => open-source your whole stack", "No", "MongoDB; Elastic/Redis as an option"],
      ["FSL-1.1", "No competing use for two years per release", "Yes, after two years", "Sentry, Liquibase Community"],
      ["Elastic-2.0", "No hosted-service resale, no key circumvention", "No", "Elasticsearch/Kibana option"],
      ["RSALv2", "No selling it as a database/cache service", "No", "Redis 7.4+ option"]])),
   ("How to tell in 30 seconds",
    ["Ask two questions. Is it OSI-approved? AGPL, MPL, Apache, MIT and BSD are; "
     "BUSL, SSPL, FSL, Elastic-2.0 and RSALv2 are not. And does it ask what business "
     "you are in? Open-source licenses cannot discriminate by field of use; "
     "source-available licenses exist precisely to do that. Note AGPL is the "
     "confusing middle: strong copyleft, but genuinely open source."],
    None),
  ],
  "verdict": "Source-available is not a scam — internal use is usually free and "
             "unrestricted. It becomes a problem when policy says 'open source only' "
             "or when a stale registry label disguises it as MPL/MIT. Both happen "
             "constantly; the second is what we snapshot.",
  "faqs": [
   ("What does source-available mean?",
    "You can read (and usually use and modify) the source code, but the license "
    "restricts some uses — typically competing hosted services — so it is not "
    "OSI-approved open source."),
   ("Is AGPL source-available?",
    "No. AGPLv3 is OSI-approved open source with strong copyleft. BUSL, SSPL, FSL, "
    "Elastic-2.0 and RSALv2 are the source-available ones."),
  ],
  "related": [("BUSL vs MPL-2.0", "/compare/busl-vs-mpl.html"),
              ("SSPL vs AGPL", "/compare/sspl-vs-agpl.html"),
              ("All license guides", "/licenses/"),
              ("Relicensing timeline", "/timeline.html")],
 },
 {
  "slug": "agpl-vs-apache-2-0",
  "title": "AGPL vs Apache-2.0: what changes on relicensing",
  "h1": "AGPL vs Apache-2.0: the Grafana/MinIO move, explained",
  "desc": "Apache-2.0 is permissive; AGPL-3.0 is OSI open source with network "
          "copyleft. Grafana and MinIO made this move — what it obliges you to do.",
  "lede": "Not every relicensing leaves open source. Grafana (2021) and MinIO (2021) "
          "moved from <a href=\"/licenses/apache-2-0.html\">Apache-2.0</a> to "
          "<a href=\"/licenses/agpl-3-0.html\">AGPL-3.0</a> — still OSI-approved, but "
          "a compliance event for every company whose policy bans copyleft.",
  "sections": [
   ("Side by side", None,
    (["", "Apache-2.0", "AGPL-3.0"],
     [["OSI-approved open source", "Yes", "Yes"],
      ["Keep your code proprietary", "Yes", "Not if combined/distributed under AGPL terms"],
      ["Run modified version as a network service", "No source duty", "Must offer source to its users"],
      ["Patent grant", "Explicit", "Via GPLv3 terms"],
      ["Seen in", "Kafka, OpenSearch; formerly Grafana, MinIO, Elasticsearch", "Grafana, MinIO; Redis 8+/Elastic 8.16+ option"]])),
   ("Why vendors choose AGPL",
    ["AGPL deters the exact competitor source-available licenses target — a cloud "
     "provider running a modified version as a service without contributing back — "
     "while keeping OSI status. The cost is corporate policy bans: many legal teams "
     "treat AGPL like SSPL even though one is open source and the other is not."],
    None),
  ],
  "verdict": "Apache to AGPL is a smaller jump than Apache to BUSL/SSPL, but it is "
             "still a jump your dependency tooling should flag — risk class "
             "permissive to strong copyleft is an escalation, and we alert on it.",
  "faqs": [
   ("Is AGPL open source?",
    "Yes, AGPLv3 is OSI-approved. It is strong copyleft: modified versions offered "
    "over a network must provide source to users."),
   ("Can I use AGPL software commercially?",
    "Yes. Commercial use is allowed; the obligations are about offering source for "
    "modified versions you distribute or run as a network service."),
  ],
  "related": [("SSPL vs AGPL", "/compare/sspl-vs-agpl.html"),
              ("AGPL-3.0 guide", "/licenses/agpl-3-0.html"),
              ("Grafana package page", "/packages/go-github-com-grafana-grafana.html"),
              ("MinIO package page", "/packages/go-github-com-minio-minio.html")],
 },
 {
  "slug": "last-open-source-versions",
  "special": "last_open",
  "title": "Last open-source version of Terraform, Redis, Elasticsearch & more",
  "h1": "Last open-source versions, all in one table",
  "desc": "The last open-source (or pre-change) version and first restricted version "
          "for Terraform, Vault, Consul, Redis, Elasticsearch, MongoDB, Grafana, "
          "Akka, CockroachDB, MinIO and Sentry.",
  "lede": "When a project relicenses, the first question is always the same: "
          "<em>which version can I still use under the old terms?</em> This table "
          "answers it for every event in our curated registry, with announcement "
          "dates and vendor sources.",
  "sections": [
   ("How to use this table",
    ["Pinning the last open-source line buys time, not a future: it receives no "
     "fixes. Treat the pin as a migration window — to a fork (OpenTofu, Valkey, "
     "OpenSearch), to commercial terms, or to accepting the new license knowingly. "
     "And verify the license file in the artifact you ship; registry labels for "
     "the HashiCorp line still show the old license."],
    None),
  ],
  "verdict": "Bookmark this page before your next upgrade review. If a product you "
             "depend on is missing, that is what the private watchlist is for.",
  "faqs": [
   ("What is the last open-source version of Terraform?",
    "v1.5.x (MPL-2.0). v1.6.0+ is BUSL-1.1. OpenTofu is the MPL-2.0 fork."),
   ("What is the last BSD version of Redis?",
    "Redis 7.2.x. Redis 7.4-7.8 is RSALv2/SSPL; Redis 8+ adds an AGPLv3 option. "
    "Valkey stayed BSD-3-Clause."),
   ("What is the last Apache-2.0 version of Elasticsearch?",
    "Elasticsearch 7.10.x. 7.11+ is Elastic-2.0/SSPL, with AGPLv3 added as an "
    "option in 8.16. OpenSearch stayed Apache-2.0."),
  ],
  "related": [("Relicensing timeline", "/timeline.html"),
              ("HashiCorp license change", "/compare/hashicorp-license-change.html"),
              ("All watched packages", "/packages/"),
              ("FAQ", "/faq.html")],
 },
]

COMPARE_PAGES += [
 {
  "slug": "is-cockroachdb-open-source",
  "title": "CockroachDB license: is it still open source or source-available?",
  "h1": "Is CockroachDB open source? Not anymore — and new source is unpublished",
  "desc": "CockroachDB went Apache-2.0 to BUSL-1.1 (19.2) to the CockroachDB Software "
          "License (24.3, Nov 2024); in Sep 2026 Cockroach Labs stopped publishing "
          "new-version source. Version-by-version license history.",
  "lede": "CockroachDB is the longest license drift we track: open source, then "
          "source-available, then proprietary-licensed with public source, and since "
          "the September 2026 announcement, new versions whose source is not "
          "published at all. The license terms did not change in 2026 — visibility did.",
  "sections": [
   ("CockroachDB license by version", None,
    (["Version", "License", "Open source?"],
     [["19.1 and earlier", "Apache-2.0", "Yes"],
      ["19.2 – 24.2 Core", "BUSL-1.1 (converted to Apache-2.0 after three years)", "No — source-available"],
      ["24.3+ (from 2024-11-18)", "CockroachDB Software License (free under $10M revenue)", "No"],
      ["New versions after Sep 2026 announcement", "Same license, source no longer published", "No — closed source in practice"]])),
   ("What changed in 2024 and 2026?",
    ["In August 2024 Cockroach Labs retired the free Core edition; from 24.3 there is "
     "one Enterprise offering, free for businesses under $10M annual revenue. In "
     "September 2026 it announced CockroachDB and Pebble development moves to "
     "private repositories: the public repo stays as an unmaintained snapshot and "
     "external core contributions end. If your policy requires auditable source, "
     "that is the change that matters, even though the license name stayed put."],
    None),
  ],
  "verdict": "Pinning an old BUSL release that has converted to Apache-2.0 buys time; "
             "current CockroachDB is a proprietary database with a free tier. Budget "
             "and audit accordingly — do not file it under open source.",
  "faqs": [
   ("What is the last open-source version of CockroachDB?",
    "19.1.x is the last Apache-2.0 line. BUSL-era releases (19.2-24.2) convert to "
    "Apache-2.0 three years after release; 24.3+ is under the CockroachDB Software License."),
   ("Is CockroachDB source-available?",
    "Not for new versions since the Sep 2026 announcement: source is no longer "
    "published. Older public source remains available as a snapshot."),
  ],
  "related": [("BUSL vs MPL-2.0", "/compare/busl-vs-mpl.html"),
              ("Source-available vs open source", "/compare/source-available-vs-open-source.html"),
              ("CockroachDB package page", "/packages/go-github-com-cockroachdb-cockroach.html"),
              ("Last open-source versions table", "/compare/last-open-source-versions.html")],
 },
 {
  "slug": "redis-vs-valkey-vs-dragonfly-license",
  "title": "Redis vs Valkey vs Dragonfly license compared (2026)",
  "h1": "Redis vs Valkey vs Dragonfly: license compared",
  "desc": "Valkey is BSD-3-Clause; Redis 8+ is RSALv2/SSPL/AGPL tri-license; Dragonfly "
          "moved BUSL-1.1 to the DSAL in Nov 2026 with a 100-vCPU free production cap. "
          "Which license applies to the cache you run.",
  "lede": "Three Redis-compatible servers, three license shapes: "
          "<a href=\"/packages/go-github-com-valkey-io-valkey.html\">Valkey</a> never "
          "left BSD, Redis came back to open source via an AGPL option, and "
          "<a href=\"/packages/go-github-com-dragonflydb-dragonfly.html\">Dragonfly</a> "
          "— BUSL from day one — added a production-size cap in November 2026.",
  "sections": [
   ("License comparison", None,
    (["", "Valkey", "Redis 8+", "Dragonfly 2.1+"],
     [["License", "BSD-3-Clause", "RSALv2 / SSPL / AGPL-3.0 (choose one)", "Dragonfly Source-Available License"],
      ["OSI open source", "Yes", "Yes, under AGPL-3.0", "No — source-available"],
      ["Free production use", "Unlimited", "Unlimited within chosen terms", "Up to 100 vCPUs aggregate"],
      ["Offer as a cache service", "Allowed", "Restricted under RSAL/SSPL; AGPL duties apply", "Not allowed"],
      ["Registry label trust", "BSD, correctly labeled", "Client MIT hides server terms", "Still labeled BSD-3-Clause in deps.dev (wrong)"]])),
   ("The cap is the new shape of restriction",
    ["Dragonfly Enterprise (2.1+, announced 2026-11-04) is free in production up to "
     "100 vCPUs across your company and affiliates, replicas included; above that "
     "needs a commercial license, and builds report usage telemetry. Pre-2.1 "
     "releases stay BUSL-1.1. If you are counting vCPUs to stay legal, you are no "
     "longer running open-source software in any practical sense."],
    None),
  ],
  "verdict": "Zero license questions: Valkey. Fine with AGPL: Redis 8+. Dragonfly is "
             "a commercial product with a generous free tier — adopt it as one, and "
             "ignore the BSD registry label.",
  "faqs": [
   ("Is Dragonfly open source?",
    "No. Dragonfly was BUSL-1.1 from day one and from 2.1 (Nov 2026) is under the "
    "Dragonfly Source-Available License: free production use up to 100 vCPUs."),
   ("Which Redis alternative is still BSD?",
    "Valkey, the Linux Foundation fork of Redis 7.2, is BSD-3-Clause on every release."),
  ],
  "related": [("Redis vs Valkey license", "/compare/redis-vs-valkey-license.html"),
              ("SSPL vs AGPL", "/compare/sspl-vs-agpl.html"),
              ("Dragonfly package page", "/packages/go-github-com-dragonflydb-dragonfly.html"),
              ("BUSL-1.1 guide", "/licenses/busl-1-1.html")],
 },
 {
  "slug": "is-liquibase-open-source",
  "title": "Liquibase license: is Liquibase Community still open source?",
  "h1": "Is Liquibase still open source? Community 5.0 moved to FSL",
  "desc": "Liquibase Community moved Apache-2.0 to FSL-1.1-ALv2 in 5.0 (Sep 2025): free "
          "production use, no competing commercialization, converts to Apache-2.0 "
          "after two years. 4.33.0 is the last Apache line.",
  "lede": "Since 5.0.0 (2025-09-30) Liquibase Community ships under the "
          "<a href=\"/licenses/fsl-1-1.html\">Functional Source License "
          "(FSL-1.1-ALv2)</a>, the same fair-source model Sentry uses. Production "
          "use stays free; OSI open source it is not — and registry tooling labels "
          "it 'non-standard', so scanners may show nothing at all.",
  "sections": [
   ("Liquibase license by version", None,
    (["Version", "License", "Open source?"],
     [["4.33.0 and earlier", "Apache-2.0", "Yes"],
      ["5.0.0 and later (Community)", "FSL-1.1-ALv2, converts to Apache-2.0 after two years", "No — source-available"],
      ["Liquibase Secure", "Commercial EULA", "No"]])),
   ("What FSL restricts here",
    ["You can run Liquibase Community in production, modify it and contribute "
     "(with a CLA from 5.0). What you cannot do is commercialize it in a way that "
     "competes with Liquibase, for example offering it as a managed service. Each "
     "release reverts to Apache-2.0 two years after publication, so the version "
     "you pin determines whether the restriction still applies."],
    None),
  ],
  "verdict": "For internal migrations, 5.0 changes little day to day. For OSI-only "
             "policies or anyone embedding Liquibase in a product, pin 4.33.0, wait "
             "for conversion, or get commercial terms — and check your scanner "
             "actually sees FSL.",
  "faqs": [
   ("What is the last Apache-2.0 version of Liquibase?",
    "4.33.0. Liquibase Community 5.0.0+ is FSL-1.1-ALv2, converting to Apache-2.0 "
    "two years after each release."),
   ("Can I use Liquibase 5.0 in production for free?",
    "Yes. FSL allows free production use; the restriction targets competing "
    "commercialization such as a managed Liquibase service."),
  ],
  "related": [("FSL-1.1 guide", "/licenses/fsl-1-1.html"),
              ("Source-available vs open source", "/compare/source-available-vs-open-source.html"),
              ("Liquibase package page", "/packages/maven-org-liquibase-liquibase-core.html"),
              ("Last open-source versions table", "/compare/last-open-source-versions.html")],
 },
 {
  "slug": "is-lakefs-open-source",
  "title": "lakeFS license: Apache-2.0 to BUSL-1.1 in v1.87.0",
  "h1": "Is lakeFS still open source? It moved to BUSL in September 2026",
  "desc": "lakeFS Community moved Apache-2.0 to BUSL-1.1 from v1.87.0 (2026-09-22), "
          "converting to Apache-2.0 after four years. Registry labels still read "
          "BSD/MIT. What the Additional Use Grant allows and forbids.",
  "lede": "lakeFS is a fresh relicensing: v1.87.0 (2026-09-22) moved the Community "
          "edition from Apache-2.0 to <a href=\"/licenses/busl-1-1.html\">BUSL-1.1</a>. "
          "Our snapshot labels v1.89.0 BSD-3-Clause/MIT — the BUSL terms are "
          "invisible to label-based compliance tooling.",
  "sections": [
   ("lakeFS license by version", None,
    (["Version", "License", "Open source?"],
     [["v1.86.x and earlier", "Apache-2.0", "Yes"],
      ["v1.87.0 and later", "BUSL-1.1, converts to Apache-2.0 after four years", "No — source-available"]])),
   ("The grant, in plain terms",
    ["Per the vendor announcement: run unmodified lakeFS internally at any scale; "
     "do not run a modified lakeFS in production, and do not use it in a "
     "production system serving people outside your organization. DVC remains "
     "Apache-2.0. That modified-production clause is stricter than the usual "
     "competing-service BUSL grant — read it before patching your deployment."],
    None),
  ],
  "verdict": "Internal unmodified use: unaffected. Modified production deployments "
             "or customer-facing systems: pin v1.86.x or talk to Treeverse. Either "
             "way, do not trust the BSD/MIT registry label.",
  "faqs": [
   ("What is the last open-source version of lakeFS?",
    "v1.86.x is the last Apache-2.0 line. v1.87.0+ is BUSL-1.1, converting to "
    "Apache-2.0 four years after each release."),
   ("Can I use lakeFS commercially under BUSL?",
    "Internal production use of the unmodified Community edition is allowed. "
    "Modified production use and serving outside your organization are restricted."),
  ],
  "related": [("BUSL vs MPL-2.0", "/compare/busl-vs-mpl.html"),
              ("BUSL-1.1 guide", "/licenses/busl-1-1.html"),
              ("lakeFS package page", "/packages/go-github-com-treeverse-lakefs.html"),
              ("HashiCorp license change", "/compare/hashicorp-license-change.html")],
 },
 {
  "slug": "redpanda-vs-kafka-license",
  "title": "Redpanda vs Kafka license: Community License vs Apache-2.0",
  "h1": "Redpanda vs Kafka: the license difference in 2026",
  "desc": "Apache Kafka is Apache-2.0. Redpanda was BUSL-1.1 from its 2020 launch and "
          "from 26.3.1 (Nov 2026) is no longer source-available: Community Edition "
          "License, free up to 50 cores. Registry labels still say Apache-2.0.",
  "lede": "Redpanda speaks the Kafka protocol, but it has never shared Kafka's "
          "license. It launched under BUSL-1.1 in November 2020, and from 26.3.1 "
          "(November 2026) new versions are not source-available at all — while "
          "deps.dev labels probed dev versions Apache-2.0.",
  "sections": [
   ("License comparison", None,
    (["", "Apache Kafka", "Redpanda 26.3.1+"],
     [["License", "Apache-2.0", "Redpanda Community Edition License"],
      ["OSI open source", "Yes", "No"],
      ["Source published", "Yes", "No — binaries only for new versions"],
      ["Free production use", "Unlimited", "Up to 50 cores aggregate per organization"],
      ["Offer as a streaming service", "Allowed", "Not allowed"],
      ["Registry label trust", "Apache-2.0, correct", "Apache-2.0 in deps.dev (wrong)"]])),
   ("How it got here",
    ["BUSL-1.1 (2020-2026) let anyone run Redpanda except as a streaming/queuing "
     "service, with each release converting to Apache-2.0 after four years. The "
     "26.3.1 Community Edition License replaces that with a core cap: above 50 "
     "cores in aggregate you need an Enterprise license, and clusters over the "
     "limit refuse feature upgrades. Pre-26.3 releases keep their BUSL terms."],
    None),
  ],
  "verdict": "Kafka is the zero-questions Apache-2.0 option. Redpanda is a "
             "commercial product with a free tier — fine to adopt, as long as your "
             "compliance record does not copy the Apache-2.0 registry label.",
  "faqs": [
   ("Is Redpanda open source?",
    "No. Redpanda was BUSL-1.1 source-available from 2020, and from 26.3.1 "
    "(Nov 2026) new versions are under the Redpanda Community Edition License "
    "with source no longer published."),
   ("What license is Apache Kafka?",
    "Apache-2.0, OSI-approved open source, throughout its history."),
  ],
  "related": [("Kafka clients package page", "/packages/maven-org-apache-kafka-kafka-clients.html"),
              ("Redpanda package page", "/packages/go-github-com-redpanda-data-redpanda.html"),
              ("Source-available vs open source", "/compare/source-available-vs-open-source.html"),
              ("BUSL-1.1 guide", "/licenses/busl-1-1.html")],
 },
]
