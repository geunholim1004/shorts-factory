"""크롬으로 한 장씩 그려 ffmpeg로 바로 보낸다. 중간 그림 파일을 만들지 않는다."""
import base64, subprocess
from contextlib import contextmanager
from .schema import HERE, FORMATS
FPS = 30
LOOKS = {"city": "web/index.html", "nano3d": "web3d/index.html"}   # 스토리보드의 "look" 값


@contextmanager
def studio(look="city"):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        last = None
        gl = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] if look == "nano3d" else []
        for kw in ({"channel": "chrome", "args": gl}, {"args": gl}):
            try:
                br = p.chromium.launch(**kw); break
            except Exception as e:  # noqa
                last = e
        else:
            raise last
        page = br.new_page(viewport={"width": 1080, "height": 1920})
        page.goto((HERE / LOOKS[look]).as_uri())
        try:
            yield page
        finally:
            br.close()


def show_of(s, L, durs, ep, secret, series):
    t, beats = 0.0, []
    x = s["langs"][L]
    for i, (b, d) in enumerate(zip(s["beats"], durs)):
        beats.append({**b, "start": round(t, 4), "dur": round(d, 4), "caption": x["captions"][i], "labels": x["labels"][i]})
        t += d
    f = FORMATS[s["format"]]
    return {"lang": L, "episode": ep, "tag": f"{series} · {ep}", "pal": f["pal"], "hat": f["hat"], "badge": s.get("badge", "nano"), "beats": beats, "total": round(t, 4), "secret": secret}


def still(page, show, t, path):
    page.evaluate("s=>load(s)", show)
    path.write_bytes(base64.b64decode(page.evaluate("t=>frame(t)", t)))


def film(page, show, voice, music, out):
    if not page.evaluate("s=>load(s)", show):
        raise RuntimeError("글꼴을 불러오지 못함")
    ins = ["-i", str(music)] + (["-i", str(voice)] if voice else [])
    mix = ("[2:a]asplit[v][k];[1:a]volume=0.55[m];[m][k]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=260[d];"
           "[v][d]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-15:TP=-1.5[a]") if voice else "[1:a]loudnorm=I=-17:TP=-1.5[a]"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", *ins,
                           "-filter_complex", mix, "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-t", f"{show['total']:.3f}", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    try:
        for n in range(int(show["total"] * FPS)):
            ff.stdin.write(base64.b64decode(page.evaluate("t=>frame(t)", n / FPS)))
    finally:
        ff.stdin.close()
        code = ff.wait()
    if code:
        raise RuntimeError("ffmpeg 합성 실패")
