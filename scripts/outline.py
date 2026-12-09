# -*- coding: utf-8 -*-
"""《润泽说 道可道之增广贤文》课次骨架。

底本：scripts/zg_source.py 的 SRC（中国孔子网《古训增广贤文》全文，按「。」切则，348 则）。
排课：六则一课，全卷 58 课；卷上 001–029（则 1–174），卷下 030–058（则 175–348）。
课名取该课首则前四至六字，便于检索。
"""
from zg_source import SRC

PER = 6
TOTAL = len(SRC)
COURSES = (TOTAL + PER - 1) // PER
HALF = COURSES // 2


def _tag(s):
    """取首则前段作课名，超过六字截断。"""
    head = s.split("，")[0]
    return head[:6]


OUTLINE = []
for i in range(COURSES):
    a = i * PER
    b = min(a + PER, TOTAL)
    no = i + 1
    OUTLINE.append(dict(
        no=no,
        vol="卷上" if no <= HALF else "卷下",
        tag=_tag(SRC[a]),
        rng=(a + 1, b),
        src=SRC[a:b],
    ))

if __name__ == "__main__":
    for o in OUTLINE[:3] + OUTLINE[-2:]:
        print(o["no"], o["vol"], o["tag"], o["rng"], len(o["src"]))
    print("全卷", len(OUTLINE), "课 /", TOTAL, "则")
