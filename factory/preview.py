#!/usr/bin/env python3
"""음성 없이 미리보기: python factory/preview.py inbox/파일.json [언어] · --stills 는 장면별 정지 화면, --gallery 는 모든 장면 모듈"""
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio
from studio import render, schema, voice
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"; OUT.mkdir(exist_ok=True)
SERIES = json.loads((ROOT / "factory/series.json").read_text(encoding="utf-8"))["series"]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if "--gallery" in sys.argv:
    with render.studio() as pg:
        fm = list(schema.FORMATS)
        for i, (k, c) in enumerate(schema.CATALOG.items()):
            f = schema.FORMATS[fm[i % 6]]
            b = {"stage": k, "params": {p: r[2] for p, r in c["params"].items()}, "mood": schema.MOODS[i % 8], "labels": ["RAM", "SSD"][: c["labels"]], "caption": k, "start": 0, "dur": 4}
            render.still(pg, {"lang": "EN", "episode": 1, "tag": fm[i % 6], "pal": f["pal"], "hat": f["hat"], "beats": [b], "total": 4, "secret": "H"}, 2.6, OUT / f"gallery_{i:02d}.jpg")
else:
    s = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    errs = schema.clean(s)
    if errs:
        sys.exit("\n".join(errs))
    L = args[1] if len(args) > 1 else "EN"
    if "--stills" in sys.argv:
        show = render.show_of(s, L, voice.guess(s["langs"][L]["lines"], L), 11, "H", SERIES[L])
        with render.studio(s.get("look", "city")) as pg:
            for i, b in enumerate(show["beats"]):
                render.still(pg, show, b["start"] + b["dur"] * .7, OUT / f"still_{L}_{i}.jpg")
    else:
        studio.film_all(s, 11, SERIES, Path(tempfile.mkdtemp()), lambda q: OUT / f"preview_{q}.mp4", None, None, print, (L,))
