"""Run: python3 -m unittest discover tests   (needs FFmpeg)"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import clip_relay as cr  # noqa: E402


def cli(*args):
    return subprocess.run([sys.executable, ROOT / "clip_relay.py", *map(str, args)], capture_output=True, text=True)


def make(path, color, seconds=2, size="320x180", rate=24, sound=True):
    """A clip in one colour whose final frame is white."""
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color={color}:s={size}:r={rate}:d={seconds}"]
    if sound:
        cmd += ["-f", "lavfi", "-i", f"sine=440:d={seconds}"]
    last = seconds * rate - 1
    cmd += ["-vf", f"drawbox=c=white:t=fill:enable='eq(n,{last})'", "-pix_fmt", "yuv420p", str(path)]
    subprocess.run(cmd, check=True)
    return path


def average_colour(picture):
    return tuple(subprocess.run(["ffmpeg", "-v", "error", "-i", picture, "-vf", "scale=1:1", "-f", "rawvideo",
                                 "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout[:3])


class Relay(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def test_last_frame_is_really_the_last(self):
        for seconds in (2, 1):
            clip = make(self.dir / f"a b {seconds}.mp4", "blue", seconds)
            self.assertEqual(cli("last-frame", clip).returncode, 0)
            self.assertGreater(min(average_colour(self.dir / f"a b {seconds}-last.png")), 240)

    def test_join_mixed_clips(self):
        a = make(self.dir / "a.mp4", "red")
        b = make(self.dir / "b.mp4", "blue", size="180x320", rate=30, sound=False)
        c = make(self.dir / "c.mp4", "green")
        for fade, expected in ((0, 6), (0.25, 5.5)):
            out = self.dir / f"out{fade}.mp4"
            done = cli("join", a, b, c, "-o", out, "--fade", fade)
            self.assertEqual(done.returncode, 0, done.stderr)
            info = cr.probe(out)
            self.assertAlmostEqual(info["length"], expected, delta=0.1)
            self.assertEqual((info["width"], info["height"], info["audio"]), (320, 180, True))

    def test_join_never_overwrites_an_input(self):
        a = make(self.dir / "a.mp4", "red")
        before = a.read_bytes()
        self.assertNotEqual(cli("join", a, a, "-o", a).returncode, 0)
        self.assertEqual(a.read_bytes(), before)

    def test_join_never_overwrites_an_older_film(self):
        a = make(self.dir / "a.mp4", "red")
        film = make(self.dir / "film.mp4", "blue")
        before = film.read_bytes()
        self.assertNotEqual(cli("join", a, a, "-o", film).returncode, 0)
        self.assertEqual(film.read_bytes(), before)

    def test_join_drops_the_repeated_frame(self):
        a = make(self.dir / "a.mp4", "red")
        out = self.dir / "out.mp4"
        self.assertEqual(cli("join", a, a, a, "-o", out).returncode, 0)
        frames = cr.run("ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                        "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", out)
        self.assertEqual(int(frames.strip().strip(",")), 3 * 48 - 2)

    def test_sheet(self):
        a = make(self.dir / "a.mp4", "red", 3)
        self.assertEqual(cli("sheet", a).returncode, 0)
        self.assertTrue((self.dir / "a.sheet.png").is_file())

    def test_prompts_switch_chat_and_ask_for_the_picture(self):
        prompts = cr.build_prompts({"scenes": [{"action": "x"}] * 5})
        self.assertEqual([p["chat"] for p in prompts], [1, 1, 1, 1, 2])
        self.assertIn("previous video in this chat", prompts[1]["text"])
        self.assertIn("attached picture", prompts[4]["text"])
        self.assertNotIn("previous", prompts[0]["text"])

    def test_example_story_works(self):
        for story in (ROOT / "examples").glob("*.json"):
            self.assertTrue(cr.build_prompts(json.loads(story.read_text(encoding="utf-8"))))

    def test_clear_errors(self):
        bad = self.dir / "bad.json"
        bad.write_text("{")
        shape = self.dir / "shape.json"
        shape.write_text('{"scenes": ["a boat"]}')
        listed = self.dir / "list.json"
        listed.write_text('["a boat"]')
        for args in (("prompts", bad), ("prompts", shape), ("prompts", listed), ("prompts", self.dir / "none.json"), ("last-frame", self.dir / "none.mp4")):
            done = cli(*args)
            self.assertNotEqual(done.returncode, 0)
            self.assertNotIn("Traceback", done.stderr)


if __name__ == "__main__":
    unittest.main()
