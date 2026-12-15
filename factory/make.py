#!/usr/bin/env python3
"""
Silicon in Seconds · 자동 Shorts 공장
매일 한 회차: 주제 선택 → Gemini로 KO/EN/HI 대본 → 장면 그림 3장 → 음성 → 20초 세로 MP4 3편
→ Edward의 Apps Script(승인 웹앱)로 보내면, Edward에게 승인 메일이 간다.
Claude가 없어도 돈다. 필요한 비밀값: GEMINI_API_KEY, HUB_WEBAPP_URL, HUB_SECRET.
공개 자료만 쓴다. 회사 내부 자료·고객명·미공개 사양은 금지.
"""
import asyncio, base64, datetime as dt, json, os, re, subprocess, sys, tempfile, time, wave
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SERIES = json.loads((ROOT / "factory/series.json").read_text(encoding="utf-8"))
HIST_PATH = ROOT / "state/history.json"
OUT = ROOT / "out"
KST = dt.timezone(dt.timedelta(hours=9))
LANGS = ["KO", "EN", "HI"]
W, H = 1080, 1920
TARGET = 20.0          # 목표 길이(초)
MAX_LEN = 24.0         # 이보다 길면 말 속도를 올린다

KEY = os.environ.get("GEMINI_API_KEY", "")
WEBAPP = os.environ.get("HUB_WEBAPP_URL", "")
SECRET = os.environ.get("HUB_SECRET", "")
DRY = os.environ.get("DRY_RUN") == "1"            # 1이면 Apps Script로 보내지 않음
# 모델 이름은 Google이 자주 바꾼다. 고정하지 않고 실행 때마다 API 목록에서 최신 것을 고른다.
# (필요하면 TEXT_MODELS / IMAGE_MODELS / TTS_MODELS 환경변수로 맨 앞에 지정 가능)
TEXT_MODELS, IMAGE_MODELS, TTS_MODELS = [], [], []
VOICES = {"KO": "ko-KR-SunHiNeural", "EN": "en-US-JennyNeural", "HI": "hi-IN-SwaraNeural"}
FONTS = {"KO": "Noto Sans CJK KR", "EN": "Noto Sans", "HI": "Noto Sans Devanagari"}
API = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"

notes = []   # 실행 메모 (승인 메일에 같이 간다)


def log(msg):
    print(msg, flush=True)
    notes.append(msg)


# ---------------- Gemini ----------------
def _ver(name):
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
    return float(m.group(1)) if m else 0.0


def discover_models():
    """API에 있는 모델 목록에서 대본·그림·음성용 최신 모델을 고른다."""
    names = []
    try:
        url = "https://generativelanguage.googleapis.com/v1beta/models"
        tok = None
        for _ in range(10):
            r = requests.get(url, params={"key": KEY, "pageSize": 1000, **({"pageToken": tok} if tok else {})}, timeout=60)
            r.raise_for_status()
            j = r.json()
            for m in j.get("models", []):
                if "generateContent" in m.get("supportedGenerationMethods", []):
                    names.append(m["name"].split("/", 1)[-1])
            tok = j.get("nextPageToken")
            if not tok:
                break
    except Exception as e:  # noqa
        log(f"모델 목록 조회 실패: {str(e)[:150]}")
    bad = ("tts", "image", "audio", "live", "embedding", "thinking", "lite", "exp", "8b", "computer", "robotics", "nano")
    text = sorted([n for n in names if n.startswith("gemini-") and "flash" in n and not any(b in n for b in bad)],
                  key=lambda n: (_ver(n), "preview" not in n), reverse=True)
    lite = sorted([n for n in names if n.startswith("gemini-") and "flash-lite" in n and not any(b in n for b in bad if b != "lite")],
                  key=_ver, reverse=True)
    text = text[:2] + lite[:1] + text[2:3]     # 혼잡할 때를 대비해 가벼운 lite 모델도 섞는다
    image = sorted([n for n in names if n.startswith("gemini-") and "image" in n], key=_ver, reverse=True)
    tts = sorted([n for n in names if n.startswith("gemini-") and "tts" in n], key=lambda n: (_ver(n), "flash" in n), reverse=True)

    def pick(env, found, fallback):
        out = [x.strip() for x in os.environ.get(env, "").split(",") if x.strip()] + found + fallback
        return list(dict.fromkeys(out))[:4]
    TEXT_MODELS[:] = pick("TEXT_MODELS", text, ["gemini-flash-latest"])
    IMAGE_MODELS[:] = pick("IMAGE_MODELS", image, [])[:2]
    TTS_MODELS[:] = pick("TTS_MODELS", tts, [])[:2]
    log(f"모델: 대본 {TEXT_MODELS[:2]} · 그림 {IMAGE_MODELS[:1]} · 음성 {TTS_MODELS[:1]}")

def gemini(model, body, timeout=120):
    r = requests.post(API.format(m=model), params={"key": KEY}, json=body, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"{model} HTTP {r.status_code}: {r.text[:300]}")
    return r.json()


def gemini_json(prompt):
    errs, start = [], time.time()
    # 503(서버 혼잡)·429(한도)·시간 초과는 잠깐 쉬었다가 모델을 돌아가며 다시 시도한다 (최대 약 6분)
    for rnd, wait in enumerate([0, 30, 60, 120]):
        if wait:
            log(f"Gemini 혼잡 → {wait}초 쉬고 다시 시도 ({rnd + 1}/4)")
            time.sleep(wait)
        for m in TEXT_MODELS:
            if time.time() - start > 540:          # 대본에는 최대 9분만 쓴다 (전체 제한 18분 보호)
                raise RuntimeError("대본 생성 실패(9분 초과):\n" + "\n".join(errs[-8:]))
            try:
                res = gemini(m.strip(), {
                    "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json", "temperature": 0.7},
                }, timeout=150)
                txt = res["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(txt), m
            except Exception as e:  # noqa
                s = str(e)
                kind = "한도 초과(429)" if ("429" in s or "RESOURCE_EXHAUSTED" in s) else \
                       "서버 혼잡(503)" if ("503" in s or "UNAVAILABLE" in s) else \
                       "없는 모델(404)" if "404" in s else "기타"
                errs.append(f"{m}: {kind} {s[:120]}")
    raise RuntimeError("대본 생성 실패:\n" + "\n".join(errs[-8:]))


IMAGE_OFF = []   # 한 번 혼잡·시간초과가 나면 그 회차에서는 그림 생성을 더 시도하지 않는다 (시간 보호)


def gemini_image(prompt):
    if IMAGE_OFF:
        return None
    for m in IMAGE_MODELS:
        try:
            res = gemini(m.strip(), {
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
            }, timeout=100)
            for p in res["candidates"][0]["content"]["parts"]:
                d = p.get("inlineData") or p.get("inline_data")
                if d and d.get("data"):
                    return base64.b64decode(d["data"])
        except Exception as e:  # noqa
            log(f"그림 모델 {m} 실패: {str(e)[:120]}")
            if any(k in str(e) for k in ("503", "UNAVAILABLE", "timed out", "429")):
                IMAGE_OFF.append(1)
                log("그림 서버 혼잡 → 이번 회차는 기본 배경으로 만듦")
                return None
    return None


# ---------------- 주제·대본 ----------------
def pick_topic(hist):
    used = {h["topic"] for h in hist["done"]}
    for t in SERIES["backlog"]:
        if t not in used:
            return t
    data, _ = gemini_json(
        "너는 반도체 교육 Shorts 기획자다. 아래는 이미 만든 주제들이다. 겹치지 않는, 일반인이 궁금해할 반도체 기초 주제 1개를 "
        "한국어 한 줄로 제안해. 공개 교과서·공개 표준으로 설명 가능한 것만. JSON {\"topic\": \"...\"}\n이미 만든 주제:\n- "
        + "\n- ".join(sorted(used)))
    return data["topic"].strip()


SCRIPT_PROMPT = """너는 'Silicon in Seconds / 20초 반도체 강의' Shorts의 작가다. 주제: "{topic}" ({ep}편)
시청자: {aud}. 같은 내용을 한국어(KO)·영어(EN)·힌디어(HI)로 만든다. 각 언어는 그 언어 원어민이 자연스럽게 말하는 문장으로 쓴다(직역 금지).

규칙
- 말 길이: 소리 내어 읽었을 때 18~20초. KO 85~100자, EN 45~52단어, HI 40~48단어.
- 구조: 0~6초 질문/비유로 시작 → 6~14초 핵심 원리 1개 → 14~20초 한 줄 정리 또는 놀라운 사실 1개.
- 비유 1개를 끝까지 일관되게 쓴다. 숫자는 공개 표준·교과서로 확인되는 것만, 불확실하면 쓰지 않는다.
- 회사 내부 자료·특정 고객명·미공개 사양·특정 기업 비방 금지. 투자 권유 금지.
- captions: 화면 자막 3줄(장면 1·2·3), 각 18자(EN 32자) 이내, 말과 같은 내용.
- title: 그 언어로, 60자 이내, 끝에 " #Shorts". KO 예: "SRAM과 DRAM, 뭐가 다를까? 20초 반도체 {ep}편 #Shorts"
- description: 그 언어로 2~3줄(줄바꿈 \\n). 출처·시리즈 안내는 넣지 마(따로 붙인다).
- tags: # 없이 4~7개, 그 언어 또는 영어.
- scenes: 장면 3개 그림 설명(영어). 세로 9:16, 밝고 선명한 교육용 3D 일러스트, 글자·숫자·로고·실존 회사 제품 금지, 장면마다 비유가 보이게.
- sources: 실제로 존재하는 공개 출처 1~3개(위키백과 문서, JEDEC, 대학 강의 자료 등) 제목과 실제 URL. 리다이렉트 링크 금지.
- facts: 대본에 쓴 사실 주장 2~4개를 한국어로 짧게(검토용).

JSON만 출력:
{{"topic": "...", "analogy": "...", "facts": ["..."], "sources": [{{"title": "...", "url": "https://..."}}],
 "scenes": [{{"prompt": "..."}}, {{"prompt": "..."}}, {{"prompt": "..."}}],
 "langs": {{"KO": {{"title": "...", "narration": "...", "captions": ["...","...","..."], "description": "...", "tags": ["..."]}},
           "EN": {{...}}, "HI": {{...}}}}}}"""


def validate(s):
    errs = []
    for L in LANGS:
        x = s.get("langs", {}).get(L)
        if not x:
            errs.append(f"{L} 없음"); continue
        for k in ("title", "narration", "captions", "description", "tags"):
            if not x.get(k):
                errs.append(f"{L}.{k} 없음")
        if len(x.get("captions", [])) != 3:
            errs.append(f"{L} 자막 3줄 아님")
        if "#Shorts" not in x.get("title", ""):
            x["title"] = x.get("title", "").strip() + " #Shorts"
        x["title"] = x["title"][:100]
    if len(s.get("scenes", [])) != 3:
        errs.append("장면 3개 아님")
    s["sources"] = [src for src in s.get("sources", []) if str(src.get("url", "")).startswith("https://")
                    and "google.com/url" not in src["url"]][:3]
    return errs


def prewritten(topic, ep):
    """series.json 의 scripts 에 미리 써 둔 대본이 있으면 그것을 쓴다 (Gemini가 붐벼도 제작 가능)."""
    s = (SERIES.get("scripts") or {}).get(topic)
    if not s:
        return None
    s = json.loads(json.dumps(s, ensure_ascii=False).replace("{ep}", str(ep)))
    s.setdefault("topic", topic)
    errs = validate(s)
    if errs:
        log(f"미리 쓴 대본 형식 오류 {errs} → Gemini로 새로 씀")
        return None
    s["model"] = "prewritten (Claude)"
    log("미리 써 둔 대본 사용")
    return s


def make_script(topic, ep):
    s = prewritten(topic, ep)
    if s:
        return s
    for attempt in range(3):
        s, model = gemini_json(SCRIPT_PROMPT.format(topic=topic, ep=ep, aud=SERIES["audience"]))
        errs = validate(s)
        if not errs:
            s["model"] = model
            return s
        log(f"대본 형식 오류 → 다시 생성: {errs}")
    raise RuntimeError(f"대본 형식 오류: {errs}")


# ---------------- 그림 ----------------
def _font(size):
    from PIL import ImageFont
    try:
        path = subprocess.run(["fc-match", "-f", "%{file}", "Noto Sans CJK KR:style=Bold"], capture_output=True, text=True).stdout
        return ImageFont.truetype(path, size)
    except Exception:  # noqa
        return ImageFont.load_default()


def fallback_card(path, idx, label=""):
    """그림 생성이 안 될 때 쓰는 기본 배경: 그라데이션 + 칩 회로 무늬 + 큰 핵심어."""
    pal = [((10, 22, 60), (0, 150, 210)), ((36, 10, 66), (190, 60, 210)), ((4, 44, 40), (30, 190, 140))][idx % 3]
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(pal[0][i] * (1 - t) + pal[1][i] * t) for i in range(3)))
    line = (255, 255, 255)
    for i in range(9):   # 칩 회로 무늬
        y = 260 + i * 150
        d.line([(0, y), (220, y), (260, y + 40), (W - 260, y + 40), (W - 220, y), (W, y)], fill=line, width=2)
        d.ellipse([255, y + 33, 269, y + 47], outline=line, width=2)
        d.ellipse([W - 269, y + 33, W - 255, y + 47], outline=line, width=2)
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    if label:
        d = ImageDraw.Draw(img)
        f = _font(170 if len(label) <= 6 else 120)
        bb = d.textbbox((0, 0), label, font=f)
        x, y = (W - (bb[2] - bb[0])) // 2, 640
        pad = 60
        d.rounded_rectangle([x - pad, y - pad + bb[1], x + bb[2] - bb[0] + pad, y + bb[3] + pad], radius=48, fill=(0, 0, 0))
        d.text((x, y), label, font=f, fill=(255, 255, 255))
    img.save(path)


def make_images(scenes, work):
    paths = []
    for i, sc in enumerate(scenes):
        p = work / f"scene{i+1}.png"
        data = None if not KEY else gemini_image(
            "Vertical 9:16 educational 3D illustration, bright and clean, no text, no letters, no numbers, no logos. " + sc["prompt"])
        if data:
            src = work / f"raw{i+1}.bin"
            src.write_bytes(data)
            im = Image.open(src).convert("RGB")
            # 9:16 으로 잘라 맞춤
            r = max(W / im.width, H / im.height)
            im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
            l, t = (im.width - W) // 2, (im.height - H) // 2
            im.crop((l, t, l + W, t + H)).save(p)
        else:
            log(f"장면 {i+1}: 그림 없음 → 기본 배경 사용")
            fallback_card(p, i, sc.get("label", ""))
        paths.append(p)
    return paths


# ---------------- 음성 ----------------
def tts_edge(text, voice, out):
    import edge_tts
    async def run():
        await edge_tts.Communicate(text, voice, rate="+5%").save(str(out))
    asyncio.run(run())


def tts_gemini(text, lang, out_wav):
    for m in TTS_MODELS:
        try:
            res = gemini(m.strip(), {
                "contents": [{"role": "user", "parts": [{"text": f"Say clearly and warmly, like a friendly teacher: {text}"}]}],
                "generationConfig": {"responseModalities": ["AUDIO"],
                                     "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Kore"}}}},
            }, timeout=180)
            pcm = base64.b64decode(res["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            with wave.open(str(out_wav), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
            return True
        except Exception as e:  # noqa
            log(f"Gemini 음성 {m} 실패({lang}): {str(e)[:120]}")
    return False


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def make_voice(text, lang, work):
    raw = work / f"voice_{lang}.mp3"
    try:
        tts_edge(text, VOICES[lang], raw)
        if duration(raw) < 3:
            raise RuntimeError("음성이 너무 짧음")
    except Exception as e:  # noqa
        log(f"{lang} 기본 음성 실패({str(e)[:80]}) → Gemini 음성")
        raw = work / f"voice_{lang}.wav"
        if not tts_gemini(text, lang, raw):
            raise RuntimeError(f"{lang} 음성 생성 실패")
    d = duration(raw)
    tempo = 1.0
    if d > MAX_LEN:
        tempo = min(d / (TARGET - 0.5), 1.35)
        log(f"{lang} 음성 {d:.1f}초 → 속도 x{tempo:.2f}")
    out = work / f"voice_{lang}.m4a"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                    f"atempo={tempo:.3f},apad=pad_dur=0.6,loudnorm=I=-16:TP=-1.5", "-ac", "2", "-ar", "44100",
                    "-c:a", "aac", "-b:a", "160k", str(out)], check=True)
    return out, duration(out)


# ---------------- 합성 ----------------
def ass_time(t):
    h, rem = divmod(t, 3600); m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def make_ass(captions, lang, total, path, series_label):
    seg = total / 3
    font = FONTS[lang]
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             f"Style: Cap,{font},74,&H00FFFFFF,&H00FFFFFF,&H00101010,&HA0000000,1,0,0,0,100,100,0,0,1,6,2,2,70,70,330,1",
             f"Style: Tag,{font},44,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,0,0,3,3,0,8,60,60,120,1",
             "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    lines.append(f"Dialogue: 0,{ass_time(0)},{ass_time(total)},Tag,,0,0,0,,{series_label}")
    for i, c in enumerate(captions):
        a, b = i * seg, (i + 1) * seg
        lines.append(f"Dialogue: 1,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{{\\fad(150,150)}}{c.strip()}")
    path.write_text("\n".join(lines), encoding="utf-8")


def compose(images, voice, total, captions, lang, out, work, series_label):
    seg = total / 3
    frames = int(seg * 30) + 2
    parts = []
    for i, img in enumerate(images):
        clip = work / f"clip_{lang}_{i}.mp4"
        z = "min(zoom+0.0009,1.12)" if i % 2 == 0 else "if(eq(on,0),1.12,max(zoom-0.0009,1.0))"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(img), "-vf",
                        f"scale={W*2}:{H*2},zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps=30,"
                        "format=yuv420p", "-t", f"{seg:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(clip)],
                       check=True)
        parts.append(clip)
    lst = work / f"list_{lang}.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    ass = work / f"cap_{lang}.ass"
    make_ass(captions, lang, total, ass, series_label)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(voice),
                    "-vf", f"ass={ass}", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(out)], check=True)


def check_video(path):
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                                     capture_output=True, text=True).stdout)
    v = [s for s in info["streams"] if s["codec_type"] == "video"]
    a = [s for s in info["streams"] if s["codec_type"] == "audio"]
    d = float(info["format"]["duration"])
    ok = bool(v) and bool(a) and v[0]["width"] == W and v[0]["height"] == H and 8 <= d <= 59
    return ok, {"duration": round(d, 2), "w": v[0]["width"] if v else 0, "h": v[0]["height"] if v else 0, "audio": bool(a),
                "bytes": path.stat().st_size}


# ---------------- 전송 ----------------
def post(payload):
    for attempt in range(3):
        try:
            r = requests.post(WEBAPP, data=json.dumps({**payload, "secret": SECRET}),
                              headers={"Content-Type": "text/plain;charset=utf-8"}, timeout=300, allow_redirects=True)
            j = r.json()
            if j.get("ok"):
                return j
            raise RuntimeError(j.get("error", r.text[:200]))
        except Exception as e:  # noqa
            last = e
            time.sleep(10)
    raise RuntimeError(f"Apps Script 전송 실패: {last}")


def description(s, L):
    x = s["langs"][L]
    src = "\n".join(f"{'출처' if L == 'KO' else 'Source' if L == 'EN' else 'स्रोत'}: {o['title']} {o['url']}" for o in s["sources"])
    return "\n".join(p for p in [x["description"].strip(), src, SERIES['seriesLine']] if p)[:4900]


def main():
    if not KEY:
        sys.exit("GEMINI_API_KEY 가 없습니다 (GitHub → Settings → Secrets → Actions).")
    if not DRY and not (WEBAPP and SECRET):
        sys.exit("HUB_WEBAPP_URL / HUB_SECRET 이 없습니다.")
    hist = json.loads(HIST_PATH.read_text(encoding="utf-8")) if HIST_PATH.exists() else {"done": []}
    today = dt.datetime.now(KST).strftime("%Y-%m-%d")
    if any(h["date"] == today for h in hist["done"]) and os.environ.get("FORCE") != "1":
        print("오늘 회차는 이미 만들었습니다."); return
    discover_models()
    ep = SERIES.get("firstEpisode", 1) + len(hist["done"])
    pipeline = f"auto-{today.replace('-', '')}"
    topic = pick_topic(hist)
    log(f"주제: {topic} ({ep}편, {pipeline})")
    s = make_script(topic, ep)
    OUT.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp())
    images = make_images(s["scenes"], work)
    results = []
    for L in LANGS:
        x = s["langs"][L]
        voice, total = make_voice(x["narration"], L, work)
        out = OUT / f"{today}_{pipeline}_{L}.mp4"
        label = f"{SERIES['series'][L]} · {ep}"
        compose(images, voice, total, x["captions"], L, out, work, label)
        ok, info = check_video(out)
        log(f"{L}: {info} {'OK' if ok else '점검 실패'}")
        meta = {"title": x["title"], "description": description(s, L), "tags": [t.lstrip('#') for t in x["tags"]][:8],
                "lang": L, "itemId": "", "pipeline": pipeline, "source": "auto", "topic": topic, "episode": ep,
                "narration": x["narration"], "captions": x["captions"], "check": info}
        (OUT / f"{today}_{pipeline}_{L}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        results.append((L, out, meta, ok))
    if not all(r[3] for r in results):
        raise RuntimeError("영상 점검 실패: " + ", ".join(r[0] for r in results if not r[3]))
    review = {"pipeline": pipeline, "topic": topic, "episode": ep, "date": today, "model": s.get("model"),
              "analogy": s.get("analogy"), "facts": s.get("facts", []), "sources": s["sources"], "notes": notes,
              "langs": {L: {"title": m["title"], "narration": m["narration"], "check": m["check"]} for L, _, m, _ in results}}
    (OUT / f"{today}_{pipeline}_review.json").write_text(json.dumps(review, ensure_ascii=False, indent=2), encoding="utf-8")
    if DRY:
        print("DRY_RUN: 전송 생략"); return
    for L, out, meta, _ in results:
        base = out.stem
        post({"kind": "file", "pipeline": pipeline, "name": base + ".mp4", "mimeType": "video/mp4",
              "b64": base64.b64encode(out.read_bytes()).decode()})
        post({"kind": "file", "pipeline": pipeline, "name": base + ".json", "mimeType": "application/json",
              "b64": base64.b64encode(json.dumps(meta, ensure_ascii=False).encode()).decode()})
    post({"kind": "file", "pipeline": pipeline, "name": f"{today}_{pipeline}_review.json", "mimeType": "application/json",
          "b64": base64.b64encode(json.dumps(review, ensure_ascii=False).encode()).decode()})
    post({"kind": "ready", "pipeline": pipeline, "review": review})
    hist["done"].append({"date": today, "topic": topic, "pipeline": pipeline, "episode": ep})
    HIST_PATH.parent.mkdir(exist_ok=True)
    HIST_PATH.write_text(json.dumps(hist, ensure_ascii=False, indent=2), encoding="utf-8")
    print("완료:", pipeline)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # 실패도 Edward에게 메일로 알린다 (Apps Script가 있을 때)
        # 정기 실행은 하루 3번(06·09·12시) 시도한다. 앞의 두 번은 조용히 넘어가고, 마지막(12시)이나 수동 실행 실패만 메일로 알린다.
        last_try = os.environ.get("GITHUB_EVENT_NAME") != "schedule" or dt.datetime.now(KST).hour >= 12
        if WEBAPP and SECRET and not DRY and last_try:
            try:
                post({"kind": "error", "error": str(e)[:1500], "notes": notes[-10:]})
            except Exception:
                pass
        raise
