![Clip Relay by StarVisible. Three short clips, where the last picture of each clip is the first picture of the next.](docs/banner.png)

# Clip Relay

Video generators make short clips. Clip Relay helps you turn those clips into one longer video that keeps moving: the last picture of one clip becomes the first picture of the next.

You write the story and press Generate in the video tool you already use. Clip Relay writes the prompts, saves the last frame and joins the clips on your own computer. It works from the terminal, or as a skill for Google Antigravity, Claude Code and other agents that read `SKILL.md`.

![A small boat follows a golden star from night to day and back to night](docs/demo.gif)

*Three clips joined with `clip_relay.py join`. The scene is drawn in code for this demo.*

## What you need

- Python 3.9 or newer
- [FFmpeg](https://ffmpeg.org/download.html)
- Any video generator that can start from a picture or continue a video

There is nothing else to install. The script has no accounts and sends nothing over the internet.

## Try it

```bash
git clone https://github.com/alexgcorp-coder/clip-relay.git
cd clip-relay
python3 clip_relay.py prompts examples/bakery.json
```

On Windows, type `python` instead of `python3`.

You get one prompt per scene, grouped by chat, ready to copy. The full steps:

**1. Write your story.** Copy [`examples/bakery.json`](examples/bakery.json) and change it. Every scene needs an `action`. Add `ends_on` too, because the next clip starts from that picture.

**2. Make the prompts.**

```bash
python3 clip_relay.py prompts my-story.json -o prompts.md
```

**3. Generate the first chat.** Paste the prompts one at a time and wait for each video to finish.

**4. Download.** Some tools give you the whole video so far each time. Then you only need the last video of each chat. If your tool gives separate clips, download all of them.

**5. Save the last frame.** Attach this picture at the start of the next chat, then carry on.

```bash
python3 clip_relay.py last-frame chat1.mp4
```

**6. Join and check.**

```bash
python3 clip_relay.py join chat1.mp4 chat2.mp4 -o film.mp4
python3 clip_relay.py sheet film.mp4
```

`sheet` makes one picture with a frame for every second, so you can spot a scene in the wrong order quickly. Watch the film with sound as well.

![Nine frames of the demo, one for each second](docs/sheet.png)

## Use it with an agent

Clone the repo into the skills folder of your agent:

| Agent | Command |
|---|---|
| Google Antigravity | `git clone https://github.com/alexgcorp-coder/clip-relay.git ~/.agents/skills/clip-relay` |
| Claude Code | `git clone https://github.com/alexgcorp-coder/clip-relay.git ~/.claude/skills/clip-relay` |

Then ask in plain words, for example: *"Use clip-relay to turn this story into prompts"* or *"Here is chat1.mp4, get the last frame for the next chat."*

The agent prepares prompts and works with your files. You stay in charge of the video website: you press Generate, spend the credits and download the clips. This is on purpose, since many video tools limit automated use.

## Story file

| Field | What it does | If you leave it out |
|---|---|---|
| `scenes` | List of scenes. Each has `action`, and can have `voice` and `ends_on` | Required |
| `title` | Heading of the prompt page | `Prompts` |
| `aspect` | `16:9` for wide, `9:16` for phones | `16:9` |
| `seconds` | Length of each clip | `10` |
| `clips_per_chat` | How many clips to make before starting a new chat | `4` |
| `style` | Look, camera and light, repeated in every prompt | Left out |
| `keep` | People and places that must not change | Left out |
| `avoid` | Things that should not appear | Left out |

Why 4 clips per chat? In our own tests with the Gemini app in December 2026, a video could be continued up to about 41 seconds in one chat, and later clips lost scenes from the middle. Your tool may be different, so change the number.

## What helps clips match

- **End each scene on a calm picture.** A blurry last frame gives the next clip a bad start.
- **Describe people the same way every time.** Put it in `keep` and the tool repeats it for you.
- **Do not end in the middle of a sentence.** Voices often change a little between clips.
- **Try a short fade if a join is visible:** `join ... --fade 0.25`. It shortens the film by 0.25 seconds per join.

## Good to know

- Colours, faces and voices can still drift between clips. This method makes it less obvious, but cannot remove it.
- `join` uses the size and frame rate of the first clip. Other shapes get black bars.
- Clips without sound are joined with silence.
- Follow the rules of your video tool, and of the platform where you post.

## Tests

```bash
python3 -m unittest discover tests
```

The tests make their own small clips and check the last frame, joining, mixed sizes, missing sound and error messages.

## Who made this

I'm Alex Gincu. I run [StarVisible](https://starvisible.com), where I help small businesses get found on Google and named correctly by AI assistants. Clip Relay comes from my own tests with making longer videos out of short clips.

Found a problem or have an idea? [Open an issue](https://github.com/alexgcorp-coder/clip-relay/issues). You can also find me on [LinkedIn](https://www.linkedin.com/in/alexander-gincu).

## Licence

[MIT](LICENSE). You can use it, change it and share it, also for paid work. The StarVisible name and logo are not part of the licence.
