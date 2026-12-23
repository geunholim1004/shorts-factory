"""장면별로 음성을 따로 만들어 그림과 말을 정확히 맞춘다."""
import subprocess
GAP, MIN_BEAT, TAIL = .16, 1.9, .55


def _run(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)


def make(lines, L, work, tts, duration, log, max_total=23.5):
    """tts(글, 언어, 이름) → 음성 파일. 돌려주는 값: (합친 음성, 장면 길이 목록)"""
    clips = []
    for i, text in enumerate(lines):
        raw, wav = tts(text, L, f"{L}_{i}"), work / f"v_{L}_{i}.wav"
        trim = "silenceremove=start_periods=1:start_threshold=-45dB"
        _run("-i", raw, "-af", f"{trim},areverse,{trim},areverse", "-ac", "1", "-ar", "44100", wav)
        if duration(wav) < .3:
            raise RuntimeError(f"{L} {i+1}번 음성이 비어 있음")
        clips.append(wav)
    ds = [duration(c) for c in clips]
    room = max_total - GAP * len(ds) - TAIL
    tempo = min(1.3, max(1.0, sum(ds) / room))
    if tempo > 1.01:
        log(f"{L} 말 속도 x{tempo:.2f}")
    durs, fixed = [], []
    for i, c in enumerate(clips):
        beat = max(MIN_BEAT, ds[i] / tempo + GAP) + (TAIL if i == len(clips) - 1 else 0)
        o = work / f"f_{L}_{i}.wav"
        _run("-i", c, "-af", f"atempo={tempo:.3f},apad", "-t", f"{beat:.4f}", o)
        durs.append(duration(o)); fixed.append(o)
    if sum(durs) > 30:
        log(f"주의: {L} 영상이 {sum(durs):.0f}초로 깁니다")
    lst = work / f"v_{L}.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in fixed))
    out = work / f"voice_{L}.wav"
    _run("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out)
    return out, durs


def guess(lines, L):
    """음성 없이 미리 볼 때 쓰는 어림 길이"""
    rate = {"KO": 7.2, "EN": 15.5, "HI": 13.5}[L]
    d = [max(MIN_BEAT, len(x) / rate + GAP) for x in lines]
    d[-1] += TAIL
    return d
