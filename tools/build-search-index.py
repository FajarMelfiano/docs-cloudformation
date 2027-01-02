#!/usr/bin/env python3
"""Bangun indeks pencarian properti lintas semua resource resmi dari assets/svc/*.json.
Output: assets/search-props.json (dimuat malas di browser saat pengguna mencari properti).
Tidak mengarang data: 100% dari skema resmi AWS yang sudah ada di assets/svc/*.json.
"""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVC_DIR = os.path.join(ROOT, "assets", "svc")
OUT_PATH = os.path.join(ROOT, "assets", "search-props.json")

types = []
prop_map = {}

for path in sorted(glob.glob(os.path.join(SVC_DIR, "*.json"))):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    for res_type in sorted(data.keys()):
        info = data[res_type]
        idx = len(types)
        types.append(res_type)
        props = info.get("props") or {}
        for pname, p in props.items():
            # Bitmask: 1=required, 2=read-only, 4=create-only, 8=write-only
            flags = (
                (1 if p.get("r") else 0)
                | (2 if p.get("ro") else 0)
                | (4 if p.get("co") else 0)
                | (8 if p.get("wo") else 0)
            )
            prop_map.setdefault(pname, []).append([idx, flags])

# Urutkan entri tiap properti: wajib dulu, lalu alfabetis indeks resource
for pname, items in prop_map.items():
    items.sort(key=lambda item: (0 if (item[1] & 1) else 1, item[0]))

payload = {"t": types, "p": prop_map}
with open(OUT_PATH, "w", encoding="utf-8") as fh:
    json.dump(payload, fh, separators=(",", ":"), ensure_ascii=False)

size_kb = os.path.getsize(OUT_PATH) / 1024
print(f"Tersimpan {OUT_PATH}: {len(types)} resource, {len(prop_map)} properti unik ({size_kb:.1f} KB)")
