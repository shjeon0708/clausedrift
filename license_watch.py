#!/usr/bin/env python3
"""License Drift Watch — detect open-source license changes across versions.

Why this exists: registries (and even deps.dev) lag or mislabel
source-available relicensing (BUSL/SSPL/FSL/Elastic License are not SPDX
open-source licenses, so automated detectors keep reporting the old
permissive license). Verified 2026-12-23: deps.dev reports Terraform
v1.6.0 as MPL-2.0 although HashiCorp moved it to BUSL-1.1 in Aug 2023.

Moat = accumulated snapshots + a curated transition registry. A one-off
AI answer cannot tell you *when* a license changed, which version was
last under the old terms, or whether the registry label disagrees with
the curated record today. Daily snapshots make that a queryable asset.

Stdlib only. Data: deps.dev v3 (no key). No external posting/deployment.
"""
import argparse, json, re, sqlite3, sys, time
import urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timezone

def parse_day(s): return date.fromisoformat(s[:10])
from pathlib import Path

HERE = Path(__file__).parent
UA = {"User-Agent": "license-drift-watch/0.1 (prototype)"}

# --- license risk classification (SPDX id -> class) -----------------------
PERMISSIVE = {"MIT","MIT-0","Apache-2.0","BSD-2-Clause","BSD-3-Clause","ISC",
              "Unlicense","CC0-1.0","0BSD","Zlib","BSL-1.0","PostgreSQL","Python-2.0"}
WEAK = {"MPL-2.0","EPL-1.0","EPL-2.0","LGPL-2.1","LGPL-3.0","LGPL-2.1-only",
        "LGPL-3.0-only","LGPL-2.1-or-later","LGPL-3.0-or-later","CDDL-1.0","EUPL-1.2"}
STRONG = {"GPL-2.0","GPL-3.0","GPL-2.0-only","GPL-3.0-only","GPL-2.0-or-later",
          "GPL-3.0-or-later","AGPL-3.0","AGPL-3.0-only","AGPL-3.0-or-later"}
SOURCE_AVAILABLE = {"BUSL-1.1","BSL-1.1","SSPL-1.0","Elastic-2.0","FSL-1.1-MIT",
                    "FSL-1.1-ALv2","PolyForm-Noncommercial-1.0.0","RSALv2",
                    "LicenseRef-Elastic","LicenseRef-BUSL","LicenseRef-SSPL"}
RANK = {"permissive":0,"weak-copyleft":1,"strong-copyleft":2,
        "source-available":3,"unknown":0}

def classify(licenses):
    if not licenses: return "unknown"
    classes = []
    licenses = [part.strip() for lic in licenses
                for part in re.split(r"\s+(?:AND|OR)\s+", lic.strip("()"))]
    for lic in licenses:
        if lic in SOURCE_AVAILABLE or any(k in lic for k in ("BUSL","SSPL","Elastic","PolyForm","FSL-")):
            classes.append("source-available")
        elif lic in STRONG: classes.append("strong-copyleft")
        elif lic in WEAK: classes.append("weak-copyleft")
        elif lic in PERMISSIVE: classes.append("permissive")
        else: classes.append("unknown")
    return max(classes, key=lambda c: RANK[c])

# --- HTTP -----------------------------------------------------------------
def get_json(url, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.load(r)
        except Exception as e:            # noqa: BLE001 - report, retry
            last = e; time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"GET failed {url}: {last}")

def q(s): return urllib.parse.quote(s, safe="")

def fetch_versions(system, name):
    d = get_json(f"https://api.deps.dev/v3/systems/{system}/packages/{q(name)}")
    vs = [v for v in d.get("versions", []) if v.get("publishedAt")]
    vs.sort(key=lambda v: v["publishedAt"])
    return vs

STABLE = re.compile(r"^v?\d+\.\d+(\.\d+)?$")

def probe_set(versions, cap=16):
    """Earliest + default + first release of each major.minor, evenly capped.
    Probing every version is infeasible (Terraform alone: ~8k versions);
    transitions are reported as 'between probe A and B' honestly."""
    stable = [v for v in versions if STABLE.match(v["versionKey"]["version"])] or versions
    picked, seen_mm = {}, set()
    for v in stable:
        ver = v["versionKey"]["version"].lstrip("v")
        mm = ".".join(ver.split(".")[:2])
        if mm not in seen_mm:
            seen_mm.add(mm); picked[v["versionKey"]["version"]] = v
    picked[stable[0]["versionKey"]["version"]] = stable[0]
    picked[stable[-1]["versionKey"]["version"]] = stable[-1]
    for v in stable:
        if v.get("isDefault"): picked[v["versionKey"]["version"]] = v
    ordered = sorted(picked.values(), key=lambda v: v["publishedAt"])
    if len(ordered) > cap:  # keep first/last, stride the middle
        stride = (len(ordered) - 2) / (cap - 2)
        keep = [ordered[0]] + [ordered[1 + int(i * stride)] for i in range(cap - 2)] + [ordered[-1]]
        ordered = list({v["versionKey"]["version"]: v for v in keep}.values())
        ordered.sort(key=lambda v: v["publishedAt"])
    return ordered

def fetch_license(system, name, version):
    d = get_json(f"https://api.deps.dev/v3/systems/{system}/packages/{q(name)}/versions/{q(version)}")
    return d.get("licenses") or []

def scan_package(system, name, cap=16):
    versions = fetch_versions(system, name)
    probes = probe_set(versions, cap)
    with ThreadPoolExecutor(max_workers=8) as ex:
        lic_lists = list(ex.map(
            lambda v: fetch_license(system, name, v["versionKey"]["version"]), probes))
    timeline = []
    for v, lics in zip(probes, lic_lists):
        timeline.append({"version": v["versionKey"]["version"],
                         "published": v["publishedAt"][:10],
                         "licenses": lics, "risk": classify(lics),
                         "is_default": bool(v.get("isDefault"))})
    transitions = []
    for a, b in zip(timeline, timeline[1:]):
        if a["licenses"] != b["licenses"]:
            transitions.append({"from_version": a["version"], "to_version": b["version"],
                                "from": a["licenses"], "to": b["licenses"],
                                "risk_from": a["risk"], "risk_to": b["risk"],
                                "detected_between": [a["published"], b["published"]]})
    default = next((v for v in versions if v.get("isDefault")), versions[-1])
    stale_default_days = (parse_day(versions[-1]["publishedAt"]) -
                          parse_day(default["publishedAt"])).days
    return {"system": system, "name": name, "total_versions": len(versions),
            "default_version": default["versionKey"]["version"],
            "stale_default_days": stale_default_days,
            "probes": len(timeline), "timeline": timeline, "transitions": transitions}

# --- curated registry cross-check -----------------------------------------
def load_curated():
    p = HERE / "curated_transitions.json"
    return json.loads(p.read_text()) if p.exists() else []

def cross_check(result, curated):
    """Flag where registry labels disagree with the curated record.
    This discrepancy feed is the sellable asset: SBOM tools inherit the
    registry label, so a wrong label = silent compliance exposure."""
    flags = []
    for c in curated:
        if c["system"] != result["system"] or c["name"] != result["name"]:
            continue
        if "added" in c["new_license"]:
            continue  # an added option does not invalidate the old labels
        options = {o.strip().removesuffix("-only").removesuffix("-or-later")
                   for o in c["new_license"].split("/")}
        for t in result["timeline"]:
            have = {x.removesuffix("-only").removesuffix("-or-later")
                    for x in t["licenses"]}
            if t["licenses"] and t["published"] >= c["effective_date"] and not (options & have):
                flags.append({"version": t["version"], "published": t["published"],
                              "registry_says": t["licenses"],
                              "curated_says": c["new_license"],
                              "note": c["note"]})
    return flags

# --- snapshot store (the accumulation layer) --------------------------------
def snapshot(db_path, results, ts):
    con = sqlite3.connect(db_path)
    con.execute("""CREATE TABLE IF NOT EXISTS snapshots(
        ts TEXT, system TEXT, name TEXT, version TEXT, published TEXT,
        licenses TEXT, risk TEXT, is_default INT,
        PRIMARY KEY(ts, system, name, version))""")
    con.execute("""CREATE TABLE IF NOT EXISTS transitions(
        first_seen TEXT, system TEXT, name TEXT, from_version TEXT,
        to_version TEXT, from_licenses TEXT, to_licenses TEXT,
        PRIMARY KEY(system, name, from_version, to_version))""")
    new_transitions = 0
    for r in results:
        for t in r["timeline"]:
            con.execute("INSERT OR IGNORE INTO snapshots VALUES (?,?,?,?,?,?,?,?)",
                        (ts, r["system"], r["name"], t["version"], t["published"],
                         json.dumps(t["licenses"]), t["risk"], int(t["is_default"])))
        for tr in r["transitions"]:
            cur = con.execute("INSERT OR IGNORE INTO transitions VALUES (?,?,?,?,?,?,?)",
                              (ts, r["system"], r["name"], tr["from_version"], tr["to_version"],
                               json.dumps(tr["from"]), json.dumps(tr["to"])))
            new_transitions += cur.rowcount
    con.commit(); con.close()
    return new_transitions

def report(results, curated, ts):
    lines = [f"# License drift report — {ts}", ""]
    for r in results:
        flags = cross_check(r, curated)
        cur = next((t for t in r["timeline"] if t["is_default"]),
                   r["timeline"][-1] if r["timeline"] else {})
        lines += [f"## {r['system']}:{r['name']}",
                  f"- versions in registry: {r['total_versions']} (probed {r['probes']})",
                  f"- latest probed: {cur.get('version')} ({cur.get('published')}) "
                  f"{cur.get('licenses')} → **{cur.get('risk')}**"]
        if r.get("stale_default_days", 0) > 730:
            lines.append(f"- ⚠️ STALE DEFAULT: registry default {r['default_version']} is "
                         f"{r['stale_default_days']}d older than newest version — "
                         f"registry metadata unreliable for this package")
        if r["transitions"]:
            for tr in r["transitions"]:
                esc = RANK[tr["risk_to"]] > RANK[tr["risk_from"]]
                lines.append(f"- {'⚠️ TRANSITION (risk ↑)' if esc else '· label change'} {tr['from_version']} {tr['from']} "
                             f"({tr['risk_from']}) → {tr['to_version']} {tr['to']} "
                             f"({tr['risk_to']}), between {tr['detected_between'][0]}"
                             f" and {tr['detected_between'][1]}")
        else:
            lines.append("- no license transition across probed versions")
        for f in flags[:3]:
            lines.append(f"- 🚨 REGISTRY/CURATED MISMATCH at {f['version']} "
                         f"({f['published']}): registry says {f['registry_says']}, "
                         f"curated record says {f['curated_says']} — {f['note']}")
        if len(flags) > 3:
            lines.append(f"- …and {len(flags)-3} more mismatched versions")
        lines.append("")
    return "\n".join(lines)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--watchlist", default=str(HERE / "watchlist.json"))
    ap.add_argument("--db", default=str(HERE / "snapshots.db"))
    ap.add_argument("--out", default=None, help="write markdown report here")
    ap.add_argument("--cap", type=int, default=16)
    args = ap.parse_args()
    watch = json.loads(Path(args.watchlist).read_text())
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    results, errors = [], []
    for item in watch:
        try:
            r = scan_package(item["system"], item["name"], args.cap)
            results.append(r)
            print(f"ok  {item['system']}:{item['name']} "
                  f"versions={r['total_versions']} probes={r['probes']} "
                  f"transitions={len(r['transitions'])}", file=sys.stderr)
        except Exception as e:            # noqa: BLE001
            errors.append(f"{item}: {e}"); print(f"ERR {item}: {e}", file=sys.stderr)
    new_tr = snapshot(args.db, results, ts)
    md = report(results, load_curated(), ts)
    md += f"\n_Snapshots stored in `{Path(args.db).name}`; new transitions this run: {new_tr}. Errors: {errors or 'none'}_\n"
    if args.out: Path(args.out).write_text(md)
    print(md)
    return 1 if errors and not results else 0

if __name__ == "__main__":
    raise SystemExit(main())
