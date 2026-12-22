# Builds video/final.mp4 from your recorded voice and the scene pictures.
# Run from the project folder: python3 video/make_video.py video/voice.m4a
# A scene changes where your voice pauses, so leave about 1 s between scenes (see video/script.md).
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIG, CARDS = ROOT / "rain" / "figures", ROOT / "video" / "scenes"
SCENES = [CARDS / "01_title.png", FIG / "1_guess_vs_data.png", CARDS / "03_models.png",
          FIG / "4_learning_curves.png", CARDS / "05_test_run.mp4",  # screen recording, sped up to fit its scene
          FIG / "6_scores_test.png", FIG / "7_calibration_test.png"]
SOURCES_CARD = CARDS / "06b_sources.png"  # covers the last ~2 s of the last scene
FIT = ("scale=1920:1080:force_original_aspect_ratio=decrease,"
       "pad=1920:1080:(ow-iw)/2:(oh-ih)/2:white,setsar=1,fps=30,format=yuv420p")


def ffmpeg(*args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True)


def seconds_of(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                         capture_output=True, text=True).stdout
    return float(out)


def find_pauses(wav, total, noise, min_pause):
    """(start, end) in seconds of every pause in the voice."""
    log = ffmpeg("-i", wav, "-af", f"silencedetect=noise={noise}dB:d={min_pause}", "-f", "null", "-").stderr
    starts = [float(x) for x in re.findall(r"silence_start: (\S+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: (\S+)", log)]
    ends += [total] * (len(starts) - len(ends))  # a pause that lasts to the end of the file has no end
    return list(zip(starts, ends))


def word_counts():
    """Words per scene, from the table in video/script.md."""
    text = (ROOT / "video" / "script.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\|\s*\d+\s*\|[^|\n]*\|([^|\n]*)\|", text, re.M)
    return [len(row.split()) for row in rows] if len(rows) == len(SCENES) else [1] * len(SCENES)


def seconds_list(text):
    return [float(x) for x in text.split(",")]


def main():
    parser = argparse.ArgumentParser(description="Build the video from your voice and the scene pictures.")
    parser.add_argument("voice", type=Path, help="your recording: .m4a, .mp3, .wav, .ogg, .opus, .webm, .aac...")
    parser.add_argument("--out", type=Path, default=ROOT / "video" / "final.mp4")
    parser.add_argument("--starts", type=seconds_list,
                        help="skip the pause search: 6 times (seconds of the video) where scenes 2-7 start, "
                             "e.g. 5,11,19,26,30,39")
    parser.add_argument("--noise", type=float, default=-35,
                        help="quieter than this many dB counts as a pause (try -30 in a noisy room)")
    parser.add_argument("--min-pause", type=float, default=0.6, help="shortest pause, in seconds")
    args = parser.parse_args()

    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        sys.exit("ffmpeg is not installed.")
    missing = [p.name for p in SCENES + [SOURCES_CARD] if not p.is_file()]
    if missing:
        sys.exit("Missing: " + ", ".join(missing) + ". The cards come from python3 video/make_cards.py "
                 "and the figures from python3 rain/analysis.py.")
    n = len(SCENES)

    with tempfile.TemporaryDirectory() as tmp:
        wav = str(Path(tmp) / "voice.wav")
        result = ffmpeg("-i", str(args.voice), "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", wav)
        if result.returncode:
            sys.exit(f"ffmpeg could not read {args.voice}:\n{result.stderr[-1000:]}")
        with wave.open(wav) as w:
            total = w.getnframes() / w.getframerate()

        # Cut the silence before the first word and after the last one, keeping a little of each.
        pauses = find_pauses(wav, total, args.noise, args.min_pause)
        speech_start = next((end for start, end in pauses if start < 1), 0.0)
        speech_end = next((start for start, end in reversed(pauses) if end > total - 1), total)
        t0, t1 = max(0.0, speech_start - 0.4), min(total, speech_end + 1.0)
        if t1 - t0 < 5:
            sys.exit(f"The recording seems silent or too short ({total:.1f} s). Check the file and the microphone.")
        inner = [(start, end) for start, end in pauses if start >= 1 and end <= total - 1]

        if args.starts:
            cuts, how = [t0 + s for s in args.starts], "your --starts"
        elif len(inner) >= n - 1:
            longest = sorted(sorted(inner, key=lambda p: p[1] - p[0])[-(n - 1):])
            cuts, how = [(start + end) / 2 for start, end in longest], f"the {n - 1} longest pauses in your voice"
        else:
            words = word_counts()
            cuts = [speech_start + (speech_end - speech_start) * sum(words[:i]) / sum(words) for i in range(1, n)]
            how = f"the word counts in video/script.md, because I found {len(inner)} pauses, not {n - 1}"
        starts = [t0] + cuts
        lengths = [b - a for a, b in zip(starts, starts[1:] + [t1])]
        if len(lengths) != n or min(lengths) < 0.5:
            sys.exit(f"The scene times don't fit. Give --starts {n - 1} increasing times inside the video, "
                     "e.g. --starts 5,11,19,26,30,39")
        length = t1 - t0
        end_card = min(2.0, lengths[-1] / 2)

        print(f"Scene start times (seconds of the video), from {how}:")
        for i, (picture, start) in enumerate(zip(SCENES, starts), 1):
            print(f"  {i}. {start - t0:5.1f} s  {picture.name}")
        print(f"     {length - end_card:5.1f} s  {SOURCES_CARD.name}")
        if inner and not args.starts:
            print("Pauses found (s):", ", ".join(f"{s - t0:.1f}-{e - t0:.1f}" for s, e in inner))

        shown = list(zip(SCENES, lengths))
        shown[-1] = (SCENES[-1], lengths[-1] - end_card)
        shown.append((SOURCES_CARD, end_card))
        inputs, chains = [], []
        for i, (picture, seconds) in enumerate(shown):
            if picture.suffix == ".mp4":  # a recording: speed it up so all of it fits in its scene
                inputs += ["-i", str(picture)]
                speed = seconds / seconds_of(picture)
                chains.append(f"[{i}:v]setpts=(PTS-STARTPTS)*{speed:.6f},{FIT},trim=duration={seconds:.3f}[v{i}]")
            else:
                inputs += ["-loop", "1", "-framerate", "30", "-t", f"{seconds:.3f}", "-i", str(picture)]
                chains.append(f"[{i}:v]{FIT}[v{i}]")
        graph = (";".join(chains) + ";" + "".join(f"[v{i}]" for i in range(len(shown)))
                 + f"concat=n={len(shown)}:v=1:a=0[v]")

        args.out.parent.mkdir(parents=True, exist_ok=True)
        result = ffmpeg("-y", *inputs, "-ss", f"{t0:.3f}", "-i", wav, "-filter_complex", graph,
                        "-map", "[v]", "-map", f"{len(shown)}:a",
                        "-c:v", "libx264", "-tune", "stillimage", "-crf", "20", "-c:a", "aac", "-b:a", "160k",
                        "-t", f"{length:.3f}", "-movflags", "+faststart", str(args.out))
        if result.returncode:
            sys.exit("ffmpeg could not make the video:\n" + result.stderr[-1500:])

    print(f"Made {args.out}: {length:.1f} s, 1920x1080, 30 fps.")
    if length > 60:
        print(f"WARNING: the video is {length:.1f} s, over the 60 s limit. "
              "Read a bit faster or make the pauses shorter, then record again.")


if __name__ == "__main__":
    main()
