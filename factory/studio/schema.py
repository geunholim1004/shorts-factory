"""스토리보드 검사·정리. AI가 쓴 것은 데이터일 뿐이며, 여기서 통과한 값만 화면에 쓴다."""
import json, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))
CATALOG3D = json.loads((HERE / "catalog3d.json").read_text(encoding="utf-8"))   # "look": "nano3d" 전용 장면
FORMATS = json.loads((HERE / "formats.json").read_text(encoding="utf-8"))
MOODS = ["happy", "scared", "hot", "cold", "wow", "smug", "sleep", "angry"]
LANGS = ["KO", "EN", "HI"]
CAP_MAX = {"KO": 22, "EN": 34, "HI": 34}
TOTAL = {"KO": (70, 175), "EN": (190, 360), "HI": (150, 340)}   # 전체 말 글자 수


def clean(s):
    """고칠 수 있는 것은 고치고, 못 고치는 문제는 목록으로 돌려준다."""
    if not isinstance(s, dict):
        return ["JSON 객체가 아님"]
    if s.setdefault("look", "city") not in ("city", "nano3d"):
        return [f"look '{s['look']}' 없음"]
    s["badge"] = str(s.get("badge") or "nano")[:5]
    stages, most = (CATALOG3D, 5) if s["look"] == "nano3d" else (CATALOG, 2)
    errs, beats = [], s.get("beats")
    if s.get("format") not in FORMATS:
        errs.append("format 이 목록에 없음")
    if not isinstance(beats, list) or not 4 <= len(beats) <= 6:
        return errs + ["beats 는 4~6개"]
    if not all(isinstance(b, dict) for b in beats):
        return errs + ["beats 형식 오류"]
    given0 = None
    for i, b in enumerate(beats):
        cat = stages.get(b.get("stage"))
        if not cat:
            errs.append(f"{i+1}번 장면 stage '{b.get('stage')}' 없음"); continue
        if i and b["stage"] == beats[i - 1].get("stage") and (most == 2 or b.get("params") == given0):
            errs.append(f"{i+1}번 장면이 앞 장면과 같은 stage")
        given0 = b.get("params")
        given, out = b.get("params") if isinstance(b.get("params"), dict) else {}, {}
        for k, (lo, hi, dv) in cat["params"].items():
            try:
                out[k] = min(hi, max(lo, float(given.get(k, dv))))
            except (TypeError, ValueError):
                out[k] = dv
        b["params"] = out
        if b.get("bg") not in (None, "cream", "sand", "sky", "mint", "blush", "dark"):
            errs.append(f"{i+1}번 장면 bg '{b['bg']}' 없음")
        if b.get("mood") not in MOODS:
            b["mood"] = "happy"
    langs = s.get("langs") if isinstance(s.get("langs"), dict) else {}
    for L in LANGS:
        x = langs.get(L)
        if not isinstance(x, dict):
            errs.append(f"{L} 없음"); continue
        for k in ("lines", "captions"):
            v = x.get(k)
            if not isinstance(v, list) or len(v) != len(beats) or not all(isinstance(q, str) and q.strip() for q in v):
                errs.append(f"{L}.{k} 는 장면 수({len(beats)})와 같은 개수의 문장이어야 함"); break
        else:
            for c in x["captions"]:
                if len(c.replace("*", "")) > CAP_MAX[L]:
                    errs.append(f"{L} 자막이 김: {c}")
            if not re.search(r"[.!?।][\"'”’)]*$", x["lines"][-1].strip()):
                errs.append(f"{L} 마지막 말이 문장으로 끝나지 않음(끊겨 들림): {x['lines'][-1][-20:]}")
            n = len(" ".join(x["lines"]))
            if not TOTAL[L][0] <= n <= TOTAL[L][1]:
                errs.append(f"{L} 말 길이 {n}자 (허용 {TOTAL[L]})")
        lab = x.get("labels") if isinstance(x.get("labels"), list) else []
        x["labels"] = [[str(q)[:18 if most == 2 else 26] for q in (lab[i] if i < len(lab) and isinstance(lab[i], list) else [])][:most] for i in range(len(beats))]
        for i, b in enumerate(beats):
            need = stages.get(b.get("stage"), {}).get("labels", 0)
            if most > 2 and len(x["labels"][i]) != need:
                errs.append(f"{L} {i+1}번 장면({b['stage']})은 이름표 {need}개 필요")
            if most == 2 and need == 2 and b["stage"] != "bits" and len(x["labels"][i]) < 2:
                errs.append(f"{L} {i+1}번 장면({b['stage']})은 이름표 2개 필요")
        for k in ("title", "description"):
            if not isinstance(x.get(k), str) or not x[k].strip():
                errs.append(f"{L}.{k} 없음"); x[k] = ""
        x["title"] = re.sub(r"\s*#shorts\s*$", "", x["title"], flags=re.I)[:85].strip() + " #Shorts"
        x["tags"] = [str(t).lstrip("#") for t in (x.get("tags") or ["semiconductor"])][:8]
    s["sources"] = [o for o in (s.get("sources") or []) if isinstance(o, dict) and o.get("title")
                    and str(o.get("url", "")).startswith("https://") and "google.com/url" not in o["url"]][:3]
    if not s["sources"]:
        errs.append("공개 출처가 없음")
    s["facts"] = [str(f) for f in (s.get("facts") or [])][:5]
    return errs
