# License drift report — 2026-12-28T22:05:02Z

## go:github.com/hashicorp/terraform
- versions in registry: 8003 (probed 16)
- latest probed: v1.17.3 (2026-12-02) ['MPL-2.0', 'BSD-3-Clause'] → **weak-copyleft**
- ⚠️ TRANSITION (risk ↑) v0.1.0 [] (unknown) → v0.2.0 ['MPL-2.0'] (weak-copyleft), between 2014-07-28 and 2014-08-28
- · label change v0.15.0 ['MPL-2.0'] (weak-copyleft) → v1.2.0 ['MPL-2.0', 'BSD-3-Clause'] (weak-copyleft), between 2021-04-14 and 2022-05-18
- 🚨 REGISTRY/CURATED MISMATCH at v1.6.0 (2023-10-04): registry says ['MPL-2.0', 'BSD-3-Clause'], curated record says BUSL-1.1 — HashiCorp moved Terraform from MPL-2.0 to the Business Source License. deps.dev still labels probed v1.6.0+ releases MPL-2.0 — verified live in our snapshots.
- 🚨 REGISTRY/CURATED MISMATCH at v1.8.0 (2024-04-10): registry says ['MPL-2.0', 'BSD-3-Clause'], curated record says BUSL-1.1 — HashiCorp moved Terraform from MPL-2.0 to the Business Source License. deps.dev still labels probed v1.6.0+ releases MPL-2.0 — verified live in our snapshots.
- 🚨 REGISTRY/CURATED MISMATCH at v1.11.0 (2025-02-27): registry says ['MPL-2.0', 'BSD-3-Clause'], curated record says BUSL-1.1 — HashiCorp moved Terraform from MPL-2.0 to the Business Source License. deps.dev still labels probed v1.6.0+ releases MPL-2.0 — verified live in our snapshots.
- …and 3 more mismatched versions

## go:github.com/hashicorp/vault
- versions in registry: 12216 (probed 16)
- latest probed: v1.21.4 (2026-03-05) ['MIT', 'MPL-2.0'] → **weak-copyleft**
- · label change v1.12.0 ['MPL-2.0'] (weak-copyleft) → v1.15.0 ['MIT', 'MPL-2.0'] (weak-copyleft), between 2022-10-10 and 2023-09-22
- 🚨 REGISTRY/CURATED MISMATCH at v1.15.0 (2023-09-22): registry says ['MIT', 'MPL-2.0'], curated record says BUSL-1.1 — Vault was part of the same HashiCorp BUSL move. OpenBao is the MPL-2.0 community fork.
- 🚨 REGISTRY/CURATED MISMATCH at v1.17.0 (2024-06-10): registry says ['MIT', 'MPL-2.0'], curated record says BUSL-1.1 — Vault was part of the same HashiCorp BUSL move. OpenBao is the MPL-2.0 community fork.
- 🚨 REGISTRY/CURATED MISMATCH at v1.19.0 (2025-03-04): registry says ['MIT', 'MPL-2.0'], curated record says BUSL-1.1 — Vault was part of the same HashiCorp BUSL move. OpenBao is the MPL-2.0 community fork.
- …and 1 more mismatched versions

## go:github.com/hashicorp/consul
- versions in registry: 12743 (probed 16)
- latest probed: v1.22.7 (2026-04-22) ['MIT'] → **permissive**
- · label change v1.3.0 ['MPL-2.0'] (weak-copyleft) → v1.5.0 ['MPL-2.0', 'MIT'] (weak-copyleft), between 2018-10-11 and 2019-05-08
- · label change v1.16.0 ['MPL-2.0', 'MIT'] (weak-copyleft) → v1.18.0 ['MIT'] (permissive), between 2023-06-26 and 2024-02-26
- 🚨 REGISTRY/CURATED MISMATCH at v1.18.0 (2024-02-26): registry says ['MIT'], curated record says BUSL-1.1 — Consul moved MPL-2.0 → BUSL-1.1 with the rest of the HashiCorp product line.
- 🚨 REGISTRY/CURATED MISMATCH at v1.20.0 (2024-10-14): registry says ['MIT'], curated record says BUSL-1.1 — Consul moved MPL-2.0 → BUSL-1.1 with the rest of the HashiCorp product line.
- 🚨 REGISTRY/CURATED MISMATCH at v1.22.7 (2026-04-22): registry says ['MIT'], curated record says BUSL-1.1 — Consul moved MPL-2.0 → BUSL-1.1 with the rest of the HashiCorp product line.

## go:github.com/hashicorp/nomad
- versions in registry: 13275 (probed 16)
- latest probed: v1.11.3 (2026-03-11) ['MPL-2.0'] → **weak-copyleft**
- · label change v1.0.0 ['MPL-2.0'] (weak-copyleft) → v1.1.0 ['MPL-2.0', 'BSD-3-Clause'] (weak-copyleft), between 2020-12-08 and 2021-05-17
- · label change v1.1.0 ['MPL-2.0', 'BSD-3-Clause'] (weak-copyleft) → v1.3.0 ['MPL-2.0'] (weak-copyleft), between 2021-05-17 and 2022-05-11
- 🚨 REGISTRY/CURATED MISMATCH at v1.8.0 (2024-05-28): registry says ['MPL-2.0'], curated record says BUSL-1.1 — Nomad moved MPL-2.0 → BUSL-1.1 in the August 2023 HashiCorp relicensing.
- 🚨 REGISTRY/CURATED MISMATCH at v1.10.0 (2025-04-09): registry says ['MPL-2.0'], curated record says BUSL-1.1 — Nomad moved MPL-2.0 → BUSL-1.1 in the August 2023 HashiCorp relicensing.
- 🚨 REGISTRY/CURATED MISMATCH at v1.11.3 (2026-03-11): registry says ['MPL-2.0'], curated record says BUSL-1.1 — Nomad moved MPL-2.0 → BUSL-1.1 in the August 2023 HashiCorp relicensing.

## go:github.com/hashicorp/packer
- versions in registry: 8691 (probed 16)
- latest probed: v1.16.3 (2026-11-25) ['MIT'] → **permissive**
- · label change v0.6.0 ['MPL-2.0'] (weak-copyleft) → v0.8.0 ['MPL-2.0', 'MIT'] (weak-copyleft), between 2014-05-02 and 2015-06-23
- · label change v0.12.0 ['MPL-2.0', 'MIT'] (weak-copyleft) → v1.1.0 ['MPL-2.0', 'MIT', 'BSD-3-Clause'] (weak-copyleft), between 2016-11-15 and 2017-09-12
- · label change v1.7.0 ['MPL-2.0', 'MIT', 'BSD-3-Clause'] (weak-copyleft) → v1.9.0 ['MPL-2.0', 'MIT'] (weak-copyleft), between 2021-02-17 and 2023-05-31
- · label change v1.9.0 ['MPL-2.0', 'MIT'] (weak-copyleft) → v1.11.0 ['MIT'] (permissive), between 2023-05-31 and 2024-05-31
- 🚨 REGISTRY/CURATED MISMATCH at v1.11.0 (2024-05-31): registry says ['MIT'], curated record says BUSL-1.1 — Packer moved MPL-2.0 → BUSL-1.1 in the August 2023 HashiCorp relicensing.
- 🚨 REGISTRY/CURATED MISMATCH at v1.13.0 (2025-05-30): registry says ['MIT'], curated record says BUSL-1.1 — Packer moved MPL-2.0 → BUSL-1.1 in the August 2023 HashiCorp relicensing.
- 🚨 REGISTRY/CURATED MISMATCH at v1.15.0 (2026-02-04): registry says ['MIT'], curated record says BUSL-1.1 — Packer moved MPL-2.0 → BUSL-1.1 in the August 2023 HashiCorp relicensing.
- …and 1 more mismatched versions

## go:github.com/grafana/grafana
- versions in registry: 22830 (probed 11)
- latest probed: v1.9.1 (2014-12-29) ['Apache-2.0'] → **permissive**
- ⚠️ STALE DEFAULT: registry default v6.1.6+incompatible is 2800d older than newest version — registry metadata unreliable for this package
- no license transition across probed versions

## go:github.com/cockroachdb/cockroach
- versions in registry: 1406 (probed 3)
- latest probed: v1.1.9 (2018-10-01) [] → **unknown**
- ⚠️ STALE DEFAULT: registry default v20.1.17+incompatible is 1848d older than newest version — registry metadata unreliable for this package
- no license transition across probed versions

## go:github.com/minio/minio
- versions in registry: 12414 (probed 2)
- latest probed: v0.0.0-20260212201848-7aac2a2c5b7c (2026-02-12) ['AGPL-3.0', 'CC-BY-4.0', 'MIT'] → **strong-copyleft**
- ⚠️ TRANSITION (risk ↑) v0.0.0-20141031045152-397b887a87a0 ['Apache-2.0'] (permissive) → v0.0.0-20260212201848-7aac2a2c5b7c ['AGPL-3.0', 'CC-BY-4.0', 'MIT'] (strong-copyleft), between 2014-10-31 and 2026-02-12

## go:github.com/opentofu/opentofu
- versions in registry: 598 (probed 10)
- latest probed: v1.13.14 (2026-12-28) ['MPL-2.0', 'BSD-3-Clause'] → **weak-copyleft**
- no license transition across probed versions

## go:github.com/valkey-io/valkey
- versions in registry: 534 (probed 2)
- latest probed: v1.3.12 (2010-05-16) ['BSD-3-Clause'] → **permissive**
- ⚠️ STALE DEFAULT: registry default v1.3.12 is 5995d older than newest version — registry metadata unreliable for this package
- no license transition across probed versions

## npm:react
- versions in registry: 3053 (probed 16)
- latest probed: 19.1.10 (2026-10-14) ['MIT'] → **permissive**
- · label change 0.11.0 ['MIT'] (permissive) → 15.0.0 ['BSD-3-Clause'] (permissive), between 2014-07-17 and 2016-04-07
- · label change 15.6.0 ['BSD-3-Clause'] (permissive) → 16.3.0 ['MIT'] (permissive), between 2017-06-13 and 2018-03-29

## npm:vue
- versions in registry: 611 (probed 16)
- latest probed: 3.5.48 (2026-12-18) ['MIT'] → **permissive**
- no license transition across probed versions

## npm:@angular/core
- versions in registry: 1143 (probed 16)
- latest probed: 21.2.28 (2026-12-17) ['MIT'] → **permissive**
- no license transition across probed versions

## npm:express
- versions in registry: 290 (probed 16)
- latest probed: 5.3.0 (2026-10-09) ['MIT'] → **permissive**
- no license transition across probed versions

## npm:lodash
- versions in registry: 117 (probed 16)
- latest probed: 4.18.1 (2026-04-01) ['MIT'] → **permissive**
- no license transition across probed versions

## npm:@elastic/elasticsearch
- versions in registry: 232 (probed 16)
- latest probed: 9.6.1 (2026-12-10) ['Apache-2.0'] → **permissive**
- no license transition across probed versions

## npm:@opensearch-project/opensearch
- versions in registry: 40 (probed 16)
- latest probed: 2.14.0 (2026-11-11) ['Apache-2.0'] → **permissive**
- no license transition across probed versions

## npm:mongodb
- versions in registry: 1015 (probed 16)
- latest probed: 8.0.0 (2026-12-21) ['Apache-2.0'] → **permissive**
- no license transition across probed versions

## npm:redis
- versions in registry: 195 (probed 16)
- latest probed: 5.12.5 (2026-12-03) ['MIT'] → **permissive**
- no license transition across probed versions

## npm:@sentry/node
- versions in registry: 775 (probed 16)
- latest probed: 10.78.3 (2026-12-28) ['MIT'] → **permissive**
- · label change 0.4.0 ['MIT'] (permissive) → 0.5.0 ['BSD-3-Clause'] (permissive), between 2018-03-13 and 2018-04-09
- · label change 6.17.0 ['BSD-3-Clause'] (permissive) → 7.25.0 ['MIT'] (permissive), between 2022-01-24 and 2022-12-12

## pypi:requests
- versions in registry: 160 (probed 16)
- latest probed: 2.34.2 (2026-05-14) ['Apache-2.0'] → **permissive**
- · label change 0.10.0 ['ISC'] (permissive) → 0.13.0 ['non-standard'] (unknown), between 2012-01-22 and 2012-05-30
- · label change 2.2.0 ['non-standard'] (unknown) → 2.6.0 ['Apache-2.0'] (permissive), between 2014-01-09 and 2015-03-14

## pypi:sentry-sdk
- versions in registry: 373 (probed 16)
- latest probed: 3.1.0 (2026-12-10) ['MIT'] → **permissive**
- · label change 1.1.0 ['non-standard'] (unknown) → 1.12.0 ['BSD-2-Clause'] (permissive), between 2021-05-06 and 2022-12-15
- · label change 1.12.0 ['BSD-2-Clause'] (permissive) → 1.22.0 ['MIT'] (permissive), between 2022-12-15 and 2023-05-05

## pypi:pymongo
- versions in registry: 179 (probed 16)
- latest probed: 4.20.3 (2026-12-10) ['Apache-2.0'] → **permissive**
- no license transition across probed versions

## pypi:redis
- versions in registry: 175 (probed 16)
- latest probed: 8.2.1 (2026-12-14) ['MIT'] → **permissive**
- no license transition across probed versions

## pypi:elasticsearch
- versions in registry: 177 (probed 16)
- latest probed: 9.6.2 (2026-12-16) ['Apache-2.0'] → **permissive**
- no license transition across probed versions

## pypi:django
- versions in registry: 444 (probed 16)
- latest probed: 5.2.20 (2026-12-02) ['BSD-3-Clause'] → **permissive**
- · label change 2.2.0 ['non-standard'] (unknown) → 3.1.0 ['BSD-3-Clause'] (permissive), between 2019-04-01 and 2020-08-04

## pypi:flask
- versions in registry: 64 (probed 16)
- latest probed: 3.1.3 (2026-02-19) ['BSD-3-Clause'] → **permissive**
- · label change 0.12.0 ['non-standard'] (unknown) → 1.1.0 ['BSD-3-Clause'] (permissive), between 2016-12-21 and 2019-07-04
- · label change 2.3.0 ['BSD-3-Clause'] (permissive) → 3.0.0 ['non-standard'] (unknown), between 2023-04-25 and 2023-09-30
- · label change 3.0.0 ['non-standard'] (unknown) → 3.1.3 ['BSD-3-Clause'] (permissive), between 2023-09-30 and 2026-02-19

## pypi:numpy
- versions in registry: 138 (probed 16)
- latest probed: 2.6.0 (2026-12-28) ['0BSD AND BSD-3-Clause AND CC0-1.0 AND MIT'] → **permissive**
- · label change 1.22.0 ['non-standard'] (unknown) → 1.24.0 ['BSD-3-Clause'] (permissive), between 2021-12-31 and 2022-12-18
- · label change 1.24.0 ['BSD-3-Clause'] (permissive) → 1.26.0 ['non-standard'] (unknown), between 2022-12-18 and 2023-09-16
- · label change 2.3.0 ['non-standard'] (unknown) → 2.6.0 ['0BSD AND BSD-3-Clause AND CC0-1.0 AND MIT'] (permissive), between 2025-06-07 and 2026-12-28

## maven:org.elasticsearch:elasticsearch
- versions in registry: 527 (probed 16)
- latest probed: 8.19.27 (2026-12-22) ['Elastic-2.0', 'AGPL-3.0', 'SSPL-1.0'] → **source-available**
- ⚠️ TRANSITION (risk ↑) 7.6.0 ['Apache-2.0'] (permissive) → 7.13.0 ['SSPL-1.0', 'Elastic-2.0'] (source-available), between 2020-02-06 and 2021-05-25
- · label change 7.13.0 ['SSPL-1.0', 'Elastic-2.0'] (source-available) → 8.1.0 ['Elastic-2.0', 'SSPL-1.0'] (source-available), between 2021-05-25 and 2022-03-08
- · label change 8.14.0 ['Elastic-2.0', 'SSPL-1.0'] (source-available) → 9.1.0 ['Elastic-2.0', 'AGPL-3.0', 'SSPL-1.0'] (source-available), between 2024-06-03 and 2025-07-29

## maven:com.typesafe.akka:akka-actor_2.13
- versions in registry: 66 (probed 5)
- latest probed: 2.8.8 (2024-10-28) ['BUSL-1.1'] → **source-available**
- ⚠️ TRANSITION (risk ↑) 2.6.0 ['Apache-2.0'] (permissive) → 2.7.0 ['BUSL-1.1'] (source-available), between 2019-11-06 and 2022-10-19

## maven:org.apache.kafka:kafka-clients
- versions in registry: 87 (probed 16)
- latest probed: 4.3.2 (2026-10-11) ['Apache-2.0'] → **permissive**
- no license transition across probed versions

## cargo:tokio
- versions in registry: 208 (probed 16)
- latest probed: 1.55.1 (2026-12-27) ['MIT'] → **permissive**
- · label change 0.0.0 [] (unknown) → 0.1.0 ['Apache-2.0 OR MIT'] (permissive), between 2016-07-01 and 2018-02-07
- · label change 0.1.0 ['Apache-2.0 OR MIT'] (permissive) → 1.1.0 ['MIT'] (permissive), between 2018-02-07 and 2021-01-22

## go:github.com/treeverse/lakefs
- versions in registry: 4590 (probed 16)
- latest probed: v1.89.1 (2026-12-23) ['BSD-3-Clause', 'MIT'] → **permissive**
- · label change v0.45.0 ['Apache-2.0'] (permissive) → v0.58.0 ['Apache-2.0', 'BSD-3-Clause'] (permissive), between 2021-07-07 and 2022-01-26
- · label change v0.70.0 ['Apache-2.0', 'BSD-3-Clause'] (permissive) → v0.92.0 ['Apache-2.0', 'BSD-3-Clause', 'MIT'] (permissive), between 2022-08-03 and 2023-02-02
- · label change v1.77.0 ['Apache-2.0', 'BSD-3-Clause', 'MIT'] (permissive) → v1.89.1 ['BSD-3-Clause', 'MIT'] (permissive), between 2026-02-12 and 2026-12-23
- 🚨 REGISTRY/CURATED MISMATCH at v1.89.1 (2026-12-23): registry says ['BSD-3-Clause', 'MIT'], curated record says BUSL-1.1 — lakeFS Community moved Apache-2.0 to BUSL-1.1 from v1.87.0 (each release converts to Apache-2.0 after four years; unmodified internal production use allowed, modified production use and serving outside the organization restricted). deps.dev labels v1.89.0 BSD-3-Clause/MIT — no BUSL.

## go:github.com/dragonflydb/dragonfly
- versions in registry: 291 (probed 16)
- latest probed: v1.40.2 (2026-09-02) ['BSD-3-Clause'] → **permissive**
- · label change v1.25.0 [] (unknown) → v1.29.0 ['BSD-3-Clause'] (permissive), between 2024-11-10 and 2025-04-20
- 🚨 REGISTRY/CURATED MISMATCH at v1.29.0 (2025-04-20): registry says ['BSD-3-Clause'], curated record says BUSL-1.1 — Dragonfly launched under BUSL-1.1 and was never OSI open source (vendor: 'source available from day one'). deps.dev labels probed 2025-2026 releases BSD-3-Clause, which is not the server license.
- 🚨 REGISTRY/CURATED MISMATCH at v1.33.0 (2025-08-18): registry says ['BSD-3-Clause'], curated record says BUSL-1.1 — Dragonfly launched under BUSL-1.1 and was never OSI open source (vendor: 'source available from day one'). deps.dev labels probed 2025-2026 releases BSD-3-Clause, which is not the server license.
- 🚨 REGISTRY/CURATED MISMATCH at v1.37.0 (2026-02-18): registry says ['BSD-3-Clause'], curated record says BUSL-1.1 — Dragonfly launched under BUSL-1.1 and was never OSI open source (vendor: 'source available from day one'). deps.dev labels probed 2025-2026 releases BSD-3-Clause, which is not the server license.
- …and 1 more mismatched versions

## go:github.com/redpanda-data/redpanda
- versions in registry: 3737 (probed 16)
- latest probed: v26.3.0-dev.0.20261112155204-d99448713fc7+incompatible (2026-11-12) ['Apache-2.0'] → **permissive**
- · label change v24.2.0-dev+incompatible [] (unknown) → v25.1.0-dev+incompatible ['Apache-2.0'] (permissive), between 2024-04-23 and 2024-11-15
- 🚨 REGISTRY/CURATED MISMATCH at v25.1.0-dev+incompatible (2024-11-15): registry says ['Apache-2.0'], curated record says BUSL-1.1 — Redpanda source was published in November 2020 under BUSL-1.1 (no streaming/queuing service use; each release converting to Apache-2.0 after four years) — it was never Apache-2.0, although deps.dev labels probed dev versions Apache-2.0.
- 🚨 REGISTRY/CURATED MISMATCH at v25.3.0-dev+incompatible (2025-07-15): registry says ['Apache-2.0'], curated record says BUSL-1.1 — Redpanda source was published in November 2020 under BUSL-1.1 (no streaming/queuing service use; each release converting to Apache-2.0 after four years) — it was never Apache-2.0, although deps.dev labels probed dev versions Apache-2.0.
- 🚨 REGISTRY/CURATED MISMATCH at v26.2.0-dev+incompatible (2026-03-24): registry says ['Apache-2.0'], curated record says BUSL-1.1 — Redpanda source was published in November 2020 under BUSL-1.1 (no streaming/queuing service use; each release converting to Apache-2.0 after four years) — it was never Apache-2.0, although deps.dev labels probed dev versions Apache-2.0.
- …and 1 more mismatched versions

## npm:typescript
- versions in registry: 3918 (probed 16)
- latest probed: 7.1.2 (2026-12-17) ['Apache-2.0'] → **permissive**
- no license transition across probed versions

## pypi:sqlalchemy
- versions in registry: 346 (probed 16)
- latest probed: 2.1.10 (2026-12-04) ['MIT'] → **permissive**
- no license transition across probed versions

## pypi:fastapi
- versions in registry: 385 (probed 16)
- latest probed: 0.170.1 (2026-12-28) ['MIT'] → **permissive**
- no license transition across probed versions

## maven:org.liquibase:liquibase-core
- versions in registry: 145 (probed 16)
- latest probed: 5.0.5 (2026-12-09) ['non-standard'] → **unknown**
- · label change 1.4.1 [] (unknown) → 1.7.0 ['non-standard'] (unknown), between 2007-11-29 and 2008-06-25
- · label change 1.7.0 ['non-standard'] (unknown) → 3.0.0 ['Apache-2.0'] (permissive), between 2008-06-25 and 2013-06-17
- · label change 4.31.0 ['Apache-2.0'] (permissive) → 5.0.5 ['non-standard'] (unknown), between 2025-01-16 and 2026-12-09
- 🚨 REGISTRY/CURATED MISMATCH at 5.0.5 (2026-12-09): registry says ['non-standard'], curated record says FSL-1.1-ALv2 — Liquibase Community moved Apache-2.0 to the Functional Source License from 5.0 (each release converts back to Apache-2.0 after two years; competing commercialization restricted). Maven metadata initially lagged — 5.0.1 corrected the license block, and deps.dev still labels 5.0.5 'non-standard'.

## maven:org.springframework.boot:spring-boot
- versions in registry: 304 (probed 14)
- latest probed: 4.2.1 (2026-12-17) ['Apache-2.0'] → **permissive**
- no license transition across probed versions

## cargo:serde
- versions in registry: 317 (probed 11)
- latest probed: 1.0.230 (2026-12-08) ['Apache-2.0 OR MIT'] → **permissive**
- · label change 0.2.0 [] (unknown) → 0.3.0 ['Apache-2.0 OR MIT'] (permissive), between 2015-03-09 and 2015-03-31

_Snapshots stored in `snapshots.db`; new transitions this run: 1. Errors: none_
