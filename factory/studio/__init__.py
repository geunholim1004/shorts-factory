"""칩 시티 스튜디오: 기획 → 심사 → 음성 → 음악 → 촬영. 각 단계는 파일 하나이며 따로 바꿀 수 있다."""
from . import director, inbox, render, sound, voice
from .schema import FORMATS


def story(topic, ep, recent, aud, ask_gemini, log, root=None, used=()):
    """(스토리보드, 투입함 파일 또는 None)"""
    if root:
        s, p = inbox.take(root, used, log)
        if s:
            return s, p
    fmt = director.pick_format(recent, ep)
    log(f"형식: {FORMATS[fmt]['ko']}")
    return director.write(topic, fmt, aud, ask_gemini, log), None


def film_all(s, ep, series, work, target, tts, duration, log, langs=("KO", "EN", "HI")):
    """target(언어) → 저장 경로. tts=None 이면 음성 없는 미리보기."""
    msg = director.taste()["secret_message"] or "HELLO"
    secret = msg[(ep - 11) % len(msg)]
    # 음성을 먼저 만든다: 브라우저가 열린 동안에는 edge-tts(asyncio)를 쓸 수 없다
    says = {L: voice.make(s["langs"][L]["lines"], L, work, tts, duration, log) if tts else (None, voice.guess(s["langs"][L]["lines"], L)) for L in langs}
    with render.studio(s.get("look", "city")) as page:
        for L in langs:
            v, durs = says[L]
            show = render.show_of(s, L, durs, ep, secret, series[L])
            music = work / f"music_{L}.wav"
            sound.make(show, FORMATS[s["format"]], music)
            render.film(page, show, v, music, target(L))
    log(f"오늘의 비밀 글자: {secret} (마지막 장면 불빛 8개 = {ord(secret):08b})")
