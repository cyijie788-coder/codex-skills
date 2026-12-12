"""Create an offline side-by-side review of matching instants in two video cuts."""
import argparse
import base64
import html
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys


def media_tool(name):
    installed = shutil.which(name)
    if installed:
        return installed
    local = Path.home() / ".local/share/kaikou/bin" / name
    if local.is_file():
        return str(local)
    raise ValueError(f"找不到 {name}，请把它加入 PATH。")


def command(args):
    result = subprocess.run(args, capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip() or "媒体读取失败。")
    return result.stdout


def inspect_video(path, probe):
    data = json.loads(command([probe, "-v", "error", "-select_streams", "V:0",
                               "-show_entries", "stream=index,duration:format=duration",
                               "-of", "json", str(path)]))
    if not data.get("streams"):
        raise ValueError(f"{path.name} 没有视频轨。")
    stream = data["streams"][0]
    duration = stream.get("duration", "N/A")
    if duration == "N/A":
        duration = data.get("format", {}).get("duration", "N/A")
    try:
        duration = float(duration)
    except (TypeError, ValueError):
        raise ValueError(f"{path.name} 的时长无法确定。") from None
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError(f"{path.name} 的时长无效。")
    return duration, stream["index"]


def frame_cell(path, media, when, ffmpeg):
    duration, stream = media
    if when >= duration:
        raise ValueError(f"{path.name} 的 {when:.3f} 秒超出视频范围（时长 {duration:.3f} 秒）。")
    frame = command([ffmpeg, "-v", "error", "-ss", str(when), "-i", str(path),
                     "-map", f"0:{stream}", "-frames:v", "1", "-vf",
                     "scale=500:500:force_original_aspect_ratio=decrease,setsar=1",
                     "-f", "image2pipe", "-c:v", "mjpeg", "pipe:1"])
    if not frame:
        raise ValueError(f"{path.name} 在 {when:.3f} 秒读不到画面，可选稍早的帧。")
    encoded = base64.b64encode(frame).decode("ascii")
    return (f'<td><figure><img alt="{when:.3f} 秒" src="data:image/jpeg;base64,{encoded}">'
            f'<figcaption>{when:.3f} 秒</figcaption></figure></td>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("preview", type=Path)
    parser.add_argument("--at", nargs="+", type=float, required=True, help="相对起点秒数")
    parser.add_argument("--reference-start", type=float, default=0)
    parser.add_argument("--preview-start", type=float, default=0)
    parser.add_argument("--out", type=Path, required=True, help="输出 HTML 文件")
    args = parser.parse_args()
    sources = [args.reference.resolve(), args.preview.resolve()]
    out = args.out.resolve()
    if out in sources or out.suffix.lower() != ".html":
        parser.error("--out 应是独立的 .html 文件。")
    offsets = [args.reference_start, args.preview_start]
    if any(not math.isfinite(t) or t < 0 for t in [*args.at, *offsets]):
        parser.error("时间必须是有限的非负数。")
    ffmpeg = media_tool("ffmpeg")
    probe = media_tool("ffprobe")
    media = [inspect_video(path, probe) for path in sources]
    headings = "".join(f"<th>{label} · {html.escape(path.name)}<br>{info[0]:.3f} 秒</th>"
                       for path, info, label in zip(sources, media, ("原片", "样剪")))
    rows = []
    for t in args.at:
        cells = "".join(frame_cell(path, info, start + t, ffmpeg)
                        for path, info, start in zip(sources, media, offsets))
        rows.append(f"<tr><th>+{t:.3f} 秒</th>{cells}</tr>")
    style = ("body{font:16px system-ui;margin:2em;color:#222}table{border-collapse:collapse}"
             "th,td{padding:.6em;border:1px solid #ccc}figure{margin:0;text-align:center}"
             "img{display:block;max-width:100%;max-height:480px;margin:auto}figcaption{margin-top:.3em}")
    report = (f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>原片与样剪</title>'
              f'<style>{style}</style><h1>原片与样剪</h1><table><thead><tr><th>相对起点</th>'
              f'{headings}</tr></thead><tbody>{"".join(rows)}</tbody></table></html>')
    out.write_text(report, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
