"""Join the recorder's video segments into one file without re-encoding, and write an index of them.

  python tools/full_recording.py

Output: video/full_recording.mp4 (not in git) and evidence/video_segments.json (wall-clock start, position in the
full recording and SHA-256 of every original segment).
"""
import datetime, hashlib, json, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEGMENTS = sorted((ROOT / "evidence" / "video").glob("*.mkv"))
OUT = ROOT / "video"


def main():
    OUT.mkdir(exist_ok=True)
    index, position = [], 0.0
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        parts = []
        for src in SEGMENTS:
            # remuxing gives the segment that was cut off by the crash a duration again
            part = Path(tmp) / f"{src.stem}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-c", "copy", part], check=True)
            seconds = float(subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", part]))
            start = datetime.datetime.strptime(src.stem, "%Y-%m-%d_%H-%M-%S").astimezone()
            index.append({"file": src.name, "start": start.isoformat(), "seconds": round(seconds, 3),
                          "position": round(position, 3), "sha256": hashlib.sha256(src.read_bytes()).hexdigest()})
            position += seconds
            parts.append(part)
        playlist = Path(tmp) / "list.txt"
        playlist.write_text("".join(f"file '{p.name}'\n" for p in parts), "utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", playlist, "-c", "copy",
                        "-movflags", "+faststart", OUT / "full_recording.mp4"], check=True)
    (ROOT / "evidence" / "video_segments.json").write_text(json.dumps(index, indent=1) + "\n", "utf-8")
    print(f"{len(index)} segments, {position / 3600:.2f} h")


if __name__ == "__main__":
    main()
