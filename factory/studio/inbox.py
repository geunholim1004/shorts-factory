"""투입함. ChatGPT·Gemini·Claude·Edward 누구든 inbox/ 에 스토리보드 JSON을 넣으면 AI 호출 없이 먼저 제작한다."""
import json
from .schema import clean


def take(root, used, log):
    for p in sorted((root / "inbox").glob("*.json")):
        try:
            s = json.loads(p.read_text(encoding="utf-8"))
            errs = clean(s)
        except Exception as e:  # noqa
            errs, s = [f"읽기 실패: {str(e)[:80]}"], {}
        if not errs and s.get("topic") and s["topic"] not in used:
            s.setdefault("model", f"투입함 · {s.get('by', p.stem)}")
            log(f"투입함 사용: {p.name}")
            return s, p
        log(f"투입함 {p.name} 건너뜀: {errs[:3] or '이미 만든 주제'}")
    return None, None


def done(p):
    d = p.parent / "done"
    d.mkdir(exist_ok=True)
    p.rename(d / p.name)
