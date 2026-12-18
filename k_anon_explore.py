#!/usr/bin/env python3
"""Ажил 5в: ерөнхийлөлтийн хувилбар бүрд k=1 мөрийн тоо ба хамгийн бага k.
Ажиллуулах: python3 k_anon_explore.py staff.csv units.csv"""
import sys
from collections import Counter

from check_staff import load

rows = load(sys.argv[1])
unit_type = {r["unit_id"]: r["type"] for _, r in load(sys.argv[2])}
TEACHING = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш"}


def job_group(r):
    return "Багшлах бүрэлдэхүүн" if r["job_title"] in TEACHING else "Бусад ажилтан"


VARIANTS = [
    ("(unit_id, job_title, education) — анхны", lambda r: (r["unit_id"], r["job_title"], r["education"])),
    ("(unit_id, job_title) — education хассан", lambda r: (r["unit_id"], r["job_title"])),
    ("(unit type, job_title, education)", lambda r: (unit_type.get(r["unit_id"]), r["job_title"], r["education"])),
    ("(unit_id, job group) — education хассан", lambda r: (r["unit_id"], job_group(r))),
]
for name, key in VARIANTS:
    c = Counter(key(r) for _, r in rows)
    k1 = sum(1 for _, r in rows if c[key(r)] == 1)
    print(f"{name:<45} k=1 мөр: {k1:>3}   хамгийн бага k: {min(c.values())}")
