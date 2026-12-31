#!/usr/bin/env python3
"""점검용 장면 모음: python factory/contact.py 영상폴더 저장폴더 → 회차마다 그림 1장(언어 3줄 × 시점 6칸)과 summary.txt"""
import json, re, shutil, subprocess, sys
from pathlib import Path

POINTS = (.04, .25, .45, .65, .85, .97)


def run(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True)


def main(src, dst):
    dst.mkdir(parents=True, exist_ok=True)
    lines = []
    for v in src.glob("*_voice.*"):
        shutil.copy(v, dst / v.name)
    for rv in sorted(src.glob("*_review.json")):
        base, tiles = rv.name[: -len("_review.json")], []
        for L in ("KO", "EN", "HI"):
            mp4 = src / f"{base}_{L}.mp4"
            d = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)).stdout)
            vol = re.search(r"mean_volume: (\S+)", run("ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "volumedetect", "-vn", "-f", "null", "-").stderr)
            lines.append(f"{base} {L} {d:.1f}s 평균음량 {vol.group(1) if vol else '없음'}dB {mp4.stat().st_size // 1024}KB")
            for p in POINTS:
                t = src / f"tile_{base}_{len(tiles):02d}.png"
                run("ffmpeg", "-y", "-loglevel", "error", "-ss", f"{d * p:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=240:-1", str(t))
                tiles.append(t)
        run("ffmpeg", "-y", "-loglevel", "error", "-i", str(src / f"tile_{base}_%02d.png"), "-vf", f"tile={len(POINTS)}x3", "-frames:v", "1", "-q:v", "5", str(dst / f"{base}.jpg"))
        lines += ["  " + n for n in json.loads(rv.read_text(encoding="utf-8"))["notes"]]
    (dst / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
