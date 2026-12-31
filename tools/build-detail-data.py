#!/usr/bin/env python3
"""Generate ret (Ref/GetAtt dari skema resmi cfn-lint) + rel (See also skor audit)
ke assets/svc/*.json. Jalankan sekali saat data diperbarui:
  python3 tools/build-detail-data.py /path/ke/cfnlint/data/schemas/resources
Sumber skema: paket cfn-lint (data/schemas/resources/*.json), satu file per resource.
"""
import json, glob, os, re, sys, collections

SCHEMA_DIR = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVC_DIR = os.path.join(ROOT, "assets", "svc")

schemas = {}
for f in glob.glob(os.path.join(SCHEMA_DIR, "*.json")):
    d = json.load(open(f))
    schemas[d["typeName"]] = d

files = {}
types = {}
for f in sorted(glob.glob(os.path.join(SVC_DIR, "*.json"))):
    data = json.load(open(f))
    files[f] = data
    types.update(data)

assert set(types) == set(schemas), (len(types), len(schemas))
print(f"resource: {len(types)} | skema: {len(schemas)} | cocok persis")

def path_to_attr(p):
    # /properties/VpcEncryptionControl/State -> VpcEncryptionControl.State
    parts = [x for x in p.split("/") if x and x != "properties" and x != "*"]
    return ".".join(parts)

# --- ret: primaryIdentifier + readOnlyProperties persis dari skema ---
n_ref = n_getatt = 0
for t, entry in types.items():
    d = schemas[t]
    ref = [path_to_attr(p) for p in d.get("primaryIdentifier") or []]
    getatt = [path_to_attr(p) for p in d.get("readOnlyProperties") or []]
    entry["ret"] = {"ref": ref, "getatt": getatt}
    n_ref += bool(ref)
    n_getatt += bool(getatt)
print(f"ret.ref terisi: {n_ref} | ret.getatt terisi: {n_getatt}")

# --- rel: See also dengan skor audit ---
by_service = collections.defaultdict(list)
name_to_types = collections.defaultdict(list)
for t in types:
    seg = t.split("::")
    by_service[seg[1]].append(t)
    name_to_types[seg[2].lower()].append(t)

ANN = re.compile(r"AWS::([A-Za-z0-9]+)::([A-Za-z0-9]+)")
SUFFIX = re.compile(r"(Ids|Id|Arn|Name|Identifier|IDs)$")

def prop_name_targets(owner_type, prop_name):
    """VpcId -> AWS::EC2::VPC (utamakan service sama)."""
    base = SUFFIX.sub("", prop_name)
    if not base or base == prop_name and len(base) < 3:
        return []
    cands = name_to_types.get(base.lower(), [])
    svc = owner_type.split("::")[1]
    same = [c for c in cands if c.split("::")[1] == svc]
    return same or cands

scores = {t: collections.defaultdict(int) for t in types}
direct = {t: set() for t in types}   # ada arah keluar / deskripsi / nama berkerabat
reverse = {t: set() for t in types}  # hanya arah masuk

for t, entry in types.items():
    svc = t.split("::")[1]
    props = entry.get("props") or {}
    # anotasi tipe + nama properti (arah keluar), dicatat juga arah masuknya
    for pname, p in props.items():
        if p.get("ro"):
            continue  # read-only bukan ketergantungan template
        for m in ANN.finditer(p.get("t") or ""):
            target = f"AWS::{m.group(1)}::{m.group(2)}"
            if target in types and target != t:
                scores[t][target] += 5
                direct[t].add(target)
                scores[target][t] += 4
                reverse[target].add(t)
        for target in prop_name_targets(t, pname):
            if target != t:
                scores[t][target] += 3
                direct[t].add(target)
                scores[target][t] += 2
                reverse[target].add(t)
    # penyebutan di deskripsi
    for m in ANN.finditer(entry.get("desc") or ""):
        target = f"AWS::{m.group(1)}::{m.group(2)}"
        if target in types and target != t:
            scores[t][target] += 3
            direct[t].add(target)
    # nama berkerabat di service sama
    name = t.split("::")[2]
    for other in by_service[svc]:
        if other == t:
            continue
        oname = other.split("::")[2]
        if oname in name or name in oname:
            scores[t][other] += 1
            direct[t].add(other)
    # bonus service sama
    for other in list(scores[t]):
        if other.split("::")[1] == svc:
            scores[t][other] += 2

# in-degree: seberapa sering kandidat dirujuk resource lain (pemecah seri,
# supaya Subnet/RouteTable tidak kalah alfabetis dari resource pinggiran)
indegree = {t: sum(1 for o in types if t in scores[o]) for t in types}
n_rel = n_fallback = 0
for t, entry in types.items():
    ranked = sorted(scores[t].items(),
                    key=lambda kv: (-kv[1], -indegree[kv[0]], kv[0]))
    picked = [[x, 0] for x, _ in ranked if x in direct[t]][:8]
    picked += [[x, 1] for x, _ in ranked if x not in direct[t]][:4]
    if len(picked) < 12:  # slot kosong diisi sisa peringkat berikutnya
        chosen = {x for x, _ in picked}
        for x, _ in ranked:
            if x not in chosen:
                picked.append([x, 0 if x in direct[t] else 1])
            if len(picked) >= 12:
                break
    entry["rel"] = picked
    n_rel += bool(picked)
    n_fallback += not picked
print(f"rel terisi: {n_rel} | fallback (nol kandidat): {n_fallback}")
print("VPC rel:", types["AWS::EC2::VPC"]["rel"])

for f, data in files.items():
    with open(f, "w") as fh:
        json.dump(data, fh, separators=(",", ":"), ensure_ascii=False)
print("ditulis:", len(files), "file svc")
