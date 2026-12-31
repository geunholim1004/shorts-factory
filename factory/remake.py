#!/usr/bin/env python3
"""
미결재 영상 다시 만들기 (상신취소 → 재상신)
  python factory/remake.py build [remake/파일.json ...]   영상만 만든다. 어디에도 보내지 않는다. 결과는 out/
  python factory/remake.py request auto-날짜 "메모"       수정요청 메모만으로 AI가 대본을 다시 쓰고 영상까지 만든다 (전송 없음)
  python factory/remake.py send 폴더 [pipeline ...]       점검이 끝난 결과물을 그대로 승인함에 올린다 (지정하면 그 회차만)
회차·날짜·pipeline 은 처음 상신한 값을 그대로 쓴다. 승인함(Apps Script)은 같은 이름의 옛 파일을
새 파일로 바꾸므로, 다시 올리면 옛 상신이 취소되고 새 상신만 남는다. 승인과 업로드는 하지 않는다.
"""
import base64, json, re, subprocess, sys, tempfile
from pathlib import Path

import make
from studio import director, film_all, schema

ROOT = make.ROOT


def compose(req):
    """수정요청 {"pipeline", "note"} → 새 스토리보드. 회차·날짜·주제는 제작 기록에서 찾는다."""
    note = str(req.get("note") or "").strip()[:1000]
    hist = json.loads(make.HIST_PATH.read_text(encoding="utf-8"))["done"]
    old = next((h for h in hist if h["pipeline"] == req.get("pipeline")), None)
    if not old or not note:
        raise SystemExit(f"수정요청 오류: 제작 기록에 없는 회차이거나 메모가 비어 있음 ({req.get('pipeline')})")
    others = [h.get("format", "") for h in hist if h is not old] + [old.get("format", "")]
    s = director.write(old["topic"], director.pick_format(others, old["episode"]), make.SERIES["audience"], make.gemini_json, make.log, note)
    # 바뀌면 안 되는 값은 AI가 쓴 것 대신 기록의 값을 쓴다
    return {**s, "by": f"자동 수정 · {s.get('model')}", "topic": old["topic"], "date": old["date"], "pipeline": old["pipeline"], "episode": old["episode"]}


def load(path):
    s = json.loads(Path(path).read_text(encoding="utf-8"))
    if "note" in s and "beats" not in s:
        s = compose(s)
    errs = schema.clean(s)
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(s.get("date"))):
        errs.append("date 는 YYYY-MM-DD")
    elif s.get("pipeline") != "auto-" + s["date"].replace("-", ""):
        errs.append("pipeline 이 date 와 다름")
    if not isinstance(s.get("episode"), int):
        errs.append("episode 는 숫자")
    if errs:
        raise SystemExit(f"{path}: " + " / ".join(errs))
    return s


def build(paths):
    if make.KEY:
        make.discover_models()       # 기본 음성이 막혔을 때만 쓰는 예비 음성
    make.OUT.mkdir(exist_ok=True)
    for path in paths:
        make.notes.clear()
        s = load(path)
        make.log(f"수정본: {s['topic']} ({s['episode']}편, {s['pipeline']})")
        base = f"{s['date']}_{s['pipeline']}"
        target = lambda L: make.OUT / f"{base}_{L}.mp4"  # noqa: E731,B023
        work = Path(tempfile.mkdtemp())
        film_all(s, s["episode"], make.SERIES["series"], work, target, make.studio_tts(work), make.duration, make.log)
        langs = {}
        for L in make.LANGS:
            keep_voice(work, L, make.OUT / f"{base}_{L}_voice")
            x = s["langs"][L]
            ok, info = make.check_video(target(L))
            make.log(f"{L}: {info} {'OK' if ok else '점검 실패'}")
            if not ok:
                raise RuntimeError(f"영상 점검 실패: {base} {L}")
            meta = {"title": x["title"], "description": make.description(s, L), "tags": x["tags"], "lang": L, "itemId": "",
                    "pipeline": s["pipeline"], "source": "auto", "topic": s["topic"], "episode": s["episode"],
                    "narration": " ".join(x["lines"]), "captions": x["captions"], "check": info}
            write(make.OUT / f"{base}_{L}.json", meta)
            langs[L] = {"title": x["title"], "narration": meta["narration"], "check": info}
        write(make.OUT / f"{base}_review.json", {
            "pipeline": s["pipeline"], "topic": s["topic"] + " (수정본)", "episode": s["episode"], "date": s["date"], "model": s.get("by"),
            "analogy": s.get("analogy"), "format": s["format"], "score": s.get("score"), "facts": s["facts"], "sources": s["sources"],
            "notes": list(make.notes), "langs": langs})


def keep_voice(work, L, dst):
    """점검용 음성과 장면 길이. 영상 파일을 못 받는 곳에서도 소리까지 똑같이 다시 만들어 볼 수 있다."""
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(work / f"voice_{L}.wav"), "-b:a", "128k", f"{dst}.mp3"], check=True)
    n = len(list(work.glob(f"f_{L}_*.wav")))
    write(Path(f"{dst}.json"), [make.duration(work / f"f_{L}_{i}.wav") for i in range(n)])


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def send(folder, only=()):
    if not (make.WEBAPP and make.SECRET):
        raise SystemExit("HUB_WEBAPP_URL / HUB_SECRET 이 없습니다.")
    reviews = sorted(Path(folder).glob("*_review.json"))
    reviews = [r for r in reviews if not only or any(f"_{p}_" in r.name for p in only)]
    if not reviews or len(reviews) < len(only):
        raise SystemExit(f"{folder}: 보낼 결과물이 없거나 모자랍니다.")
    # 하나라도 빠졌으면 아무것도 보내지 않는다
    packs = []
    for rv in reviews:
        base = rv.name[: -len("_review.json")]
        files = [rv.with_name(f"{base}_{L}.{x}") for L in make.LANGS for x in ("mp4", "json")] + [rv]
        gone = [f.name for f in files if not f.is_file()]
        if gone:
            raise SystemExit("빠진 파일: " + ", ".join(gone))
        packs.append((json.loads(rv.read_text(encoding="utf-8")), files))
    for review, files in packs:
        for f in files:
            make.post({"kind": "file", "pipeline": review["pipeline"], "name": f.name,
                       "mimeType": "video/mp4" if f.suffix == ".mp4" else "application/json",
                       "b64": base64.b64encode(f.read_bytes()).decode()})
        make.post({"kind": "ready", "pipeline": review["pipeline"], "review": review})
        print("재상신:", review["pipeline"], flush=True)


if __name__ == "__main__":
    cmd, args = (sys.argv[1:2] or [""])[0], sys.argv[2:]
    if cmd == "build":
        build(args or sorted((ROOT / "remake").glob("0*.json")))
    elif cmd == "request" and len(args) == 2:
        if not re.fullmatch(r"auto-\d{8}", args[0]):
            raise SystemExit("회차 이름은 auto-20261225 형식")
        p = Path(tempfile.mkdtemp()) / "request.json"
        write(p, {"pipeline": args[0], "note": args[1]})
        build([p])
    elif cmd == "send" and args:
        send(args[0], args[1:])
    else:
        raise SystemExit(__doc__)
