#!/usr/bin/env python3
"""Clip Relay: build one long video from short generated clips.

  prompts     story file -> one ready-to-paste prompt per scene
  last-frame  save the final picture of a clip, to start the next one
  join        join clips into one MP4
  sheet       one picture with a frame per second, to check the result

Needs Python 3.9+ and FFmpeg. No other packages, no accounts, no network.
"""
import argparse
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def die(message):
    sys.exit(f"clip-relay: {message}")


def run(*cmd):
    try:
        done = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    except FileNotFoundError:
        die(f"{cmd[0]} not found. Install FFmpeg first: https://ffmpeg.org/download.html")
    if done.returncode:
        die(f"{cmd[0]} failed:\n{done.stderr.strip()[-1500:]}")
    return done.stdout


def ffmpeg(*args):
    run("ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args)


def probe(path):
    """Width, height, fps, length in seconds and whether the clip has sound."""
    if not Path(path).is_file():
        die(f"file not found: {path}")
    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path))
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if not video:
        die(f"no video in {path}")
    width, height = video["width"], video["height"]
    turn = next((d["rotation"] for d in video.get("side_data_list", []) if "rotation" in d), 0)
    if abs(int(turn)) % 180 == 90:  # phone clips are often stored sideways
        width, height = height, width
    return {
        "width": width,
        "height": height,
        "fps": video["r_frame_rate"],
        "length": float(video.get("duration") or info["format"]["duration"]),
        "audio": any(s["codec_type"] == "audio" for s in info["streams"]),
    }


def guard(output, inputs):
    output = Path(output)
    if output.resolve() in [Path(i).resolve() for i in inputs]:
        die("the output file is also an input file. Pick another name.")
    output.parent.mkdir(parents=True, exist_ok=True)
    return output


# --- prompts ---------------------------------------------------------------

def build_prompts(story):
    scenes = story.get("scenes") if isinstance(story, dict) else None
    if not scenes:
        die("the story file has no scenes")
    if not isinstance(scenes, list) or not all(isinstance(s, dict) for s in scenes):
        die('scenes must be a list like [{"action": "..."}]. See examples/bakery.json')
    seconds = story.get("seconds", 10)
    per_chat = story.get("clips_per_chat", 4)
    if not isinstance(per_chat, int) or per_chat < 1:
        die("clips_per_chat must be a whole number, 1 or more")
    out = []
    for i, scene in enumerate(scenes):
        if not scene.get("action"):
            die(f"scene {i + 1} has no action")
        first_in_chat = i % per_chat == 0
        lines = [f"Scene {i + 1} of {len(scenes)}. {story.get('aspect', '16:9')}, exactly {seconds} seconds."]
        if i and first_in_chat:
            lines.append("Start from the attached picture. It is the last frame of the previous clip.")
        elif i:
            lines.append("Continue from the exact last frame of the previous video in this chat.")
        if i:
            lines.append(story.get("carry") or "Keep the same people, place, light, colours and voice.")
        if story.get("style"):
            lines.append(f"Style: {story['style']}")
        if story.get("keep"):
            lines.append(f"Always the same: {story['keep']}")
        lines.append(f"What happens: {scene['action']}")
        if scene.get("voice"):
            lines.append(f"Voice says, word for word: \"{scene['voice']}\"")
        lines.append(f"Last second: {scene.get('ends_on') or 'hold a calm, sharp picture with little movement.'}")
        if story.get("avoid"):
            lines.append(f"Do not show: {story['avoid']}")
        out.append({"scene": i + 1, "chat": i // per_chat + 1, "new_chat": first_in_chat, "text": " ".join(" ".join(s if s.rstrip().endswith((".", "!", "?", '"')) else s.rstrip() + "." for s in lines).split())})
    return out


def cmd_prompts(args):
    try:
        story = json.loads(Path(args.story).read_text(encoding="utf-8"))
    except FileNotFoundError:
        die(f"file not found: {args.story}")
    except json.JSONDecodeError as error:
        die(f"{args.story} is not valid JSON (line {error.lineno}): {error.msg}")
    prompts = build_prompts(story)
    page = [f"# {story.get('title', 'Prompts')}", ""]
    for p in prompts:
        if p["new_chat"]:
            page += [f"## Chat {p['chat']}", ""]
            if p["chat"] > 1:
                page += [f"Open a new chat. Attach the last frame of clip {p['scene'] - 1} first.", ""]
        page += [f"### Scene {p['scene']}", "", "```text", p["text"], "```", ""]
    text = "\n".join(page)
    if args.output:
        guard(args.output, [args.story]).write_text(text, encoding="utf-8")
        print(args.output)
    else:
        print(text)


# --- last-frame ------------------------------------------------------------

def cmd_last_frame(args):
    clip = Path(args.clip)
    probe(clip)
    output = guard(args.output or clip.with_name(f"{clip.stem}-last.png"), [clip])
    output.unlink(missing_ok=True)
    # Read the final second and keep overwriting: the file left is the last frame.
    ffmpeg("-sseof", "-1", "-i", clip, "-map", "0:v:0", "-update", "1", output)
    if not output.is_file():  # very short clips: read the whole file
        ffmpeg("-i", clip, "-map", "0:v:0", "-update", "1", output)
    print(output)


# --- join ------------------------------------------------------------------

def join_filter(clips, fade):
    """FFmpeg filter that makes all clips the same size, then joins them."""
    width, height = (n - n % 2 for n in (clips[0]["width"], clips[0]["height"]))
    parts = []
    for i, c in enumerate(clips):
        # A clip starts on the last frame of the one before: skip it, or it shows twice.
        skip = 1 if i and not fade else 0
        parts.append(
            f"[{i}:v:0]scale={width}:{height}:force_original_aspect_ratio=decrease,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={clips[0]['fps']},"
            f"trim=start_frame={skip},format=yuv420p,settb=AVTB,setpts=PTS-STARTPTS[v{i}]"
        )
        sound = f"[{i}:a:0]" if c["audio"] else "anullsrc=r=48000:cl=stereo,"
        parts.append(
            f"{sound}aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"apad,atrim={float(skip / Fraction(clips[0]['fps'])):.4f}:{c['length']:.4f},asetpts=PTS-STARTPTS[a{i}]"
        )
    if not fade or len(clips) == 1:
        parts.append("".join(f"[v{i}][a{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=1[v][a]")
        return ";".join(parts)
    video, audio, length = "v0", "a0", clips[0]["length"]
    for i in range(1, len(clips)):
        last = i == len(clips) - 1
        v, a = ("v", "a") if last else (f"vx{i}", f"ax{i}")
        parts.append(f"[{video}][v{i}]xfade=transition=fade:duration={fade}:offset={length - fade:.4f}[{v}]")
        parts.append(f"[{audio}][a{i}]acrossfade=d={fade}[{a}]")
        video, audio, length = v, a, length + clips[i]["length"] - fade
    return ";".join(parts)


def cmd_join(args):
    clips = [probe(c) for c in args.clips]
    if args.fade < 0:
        die("--fade cannot be negative")
    if args.fade and min(c["length"] for c in clips) <= args.fade * 2:
        die("the fade is too long for the shortest clip")
    output = guard(args.output, args.clips)
    if output.exists():
        die(f"{output} already exists. Pick another name.")
    inputs = [part for c in args.clips for part in ("-i", c)]
    ffmpeg(*inputs, "-filter_complex", join_filter(clips, args.fade), "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", output)
    print(f"{output} ({probe(output)['length']:.1f} s)")


# --- sheet -----------------------------------------------------------------

def cmd_sheet(args):
    length = probe(args.video)["length"]
    output = guard(args.output or Path(args.video).with_suffix(".sheet.png"), [args.video])
    rows = math.ceil(max(1, math.ceil(length)) / args.columns)
    ffmpeg("-i", args.video, "-vf", f"fps=1,scale=240:-2,tile={args.columns}x{rows}:padding=6:margin=6",
           "-frames:v", "1", "-update", "1", output)
    print(output)


def main():
    parser = argparse.ArgumentParser(prog="clip_relay.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("prompts", help="story file to prompts")
    p.add_argument("story")
    p.add_argument("-o", "--output", help="save to a file instead of the screen")
    p.set_defaults(func=cmd_prompts)

    p = sub.add_parser("last-frame", help="save the final picture of a clip")
    p.add_argument("clip")
    p.add_argument("-o", "--output")
    p.set_defaults(func=cmd_last_frame)

    p = sub.add_parser("join", help="join clips into one MP4")
    p.add_argument("clips", nargs="+")
    p.add_argument("-o", "--output", required=True)
    p.add_argument("--fade", type=float, default=0, metavar="SECONDS", help="soft fade between clips, for example 0.25")
    p.set_defaults(func=cmd_join)

    p = sub.add_parser("sheet", help="one picture with a frame per second")
    p.add_argument("video")
    p.add_argument("-o", "--output")
    p.add_argument("--columns", type=int, default=5, choices=range(1, 21), metavar="1-20")
    p.set_defaults(func=cmd_sheet)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
