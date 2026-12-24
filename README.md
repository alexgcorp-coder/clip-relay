![Clip Relay by StarVisible. Three short clips, where the last picture of each clip is the first picture of the next.](docs/banner.png)

# Clip Relay

AI video tools make short clips. Clip Relay turns your story into one longer video that keeps moving: the last picture of one clip becomes the first picture of the next.

It is a skill for AI agents. It works best in Google Antigravity, where the agent can run Gemini for you in the built-in browser. You can also use it with Claude Code, Codex or by hand.

![A small boat follows a golden star from night to day and back to night](docs/demo.gif)

*Three clips joined with `clip_relay.py join`. The scene is drawn in code for this demo.*

## How it works

```text
Your story
   |
Batch 1:  clip 1 > clip 2 > clip 3 > clip 4   (about 41 seconds)
   |      last frame
Batch 2:  clip 5 > clip 6 > clip 7 > clip 8
   |
Joined into one film
```

| Step | Who | What happens |
|---|---|---|
| 1. Story | You | Tell the agent your story |
| 2. Prompts | Agent | Writes one prompt per scene |
| 3. Sign in | You | Sign in to Gemini in Antigravity's built-in browser |
| 4. Notebook | Agent | Makes a notebook with a general description of the film |
| 5. Pictures | **You, by hand** | Upload your pictures in the Gemini chat box |
| 6. Clips | Agent | Makes 4 clips, one after another. Each continues from the one before |
| 7. Download | **You, by hand** | Download the last video. It holds all 4 clips |
| 8. Last frame | Agent, then **you** | The agent saves the last frame. You upload it to start the next batch |
| 9. Join | Agent | Joins the batches into one MP4 and checks the order |

Repeat steps 6 to 8 until your story is finished.

**Why by hand?** In our tests, Antigravity could not upload pictures to Gemini or save downloads from it. If the download does not work in the built-in browser, open the same chat in your normal browser and download it there.

## What you need

- [Google Antigravity](https://antigravity.google), or another agent that reads `SKILL.md`
- A Gemini plan that can make videos, such as Google AI Pro or higher
- Python 3.9 or newer
- [FFmpeg](https://ffmpeg.org/download.html)

The script itself has no accounts and sends nothing over the internet.

## Install

Clone the repo into the skills folder of your agent:

| Agent | Command |
|---|---|
| Google Antigravity | `git clone https://github.com/alexgcorp-coder/clip-relay.git ~/.agents/skills/clip-relay` |
| Claude Code | `git clone https://github.com/alexgcorp-coder/clip-relay.git ~/.claude/skills/clip-relay` |

Then ask in plain words, for example: *"Use clip-relay to make a film from this story"* or *"Here is batch1.mp4, get the last frame for the next batch."*

You can write the story and prompts in Claude Code or Codex, and let Antigravity make the clips.

## Use it by hand

No agent needed. Copy [`examples/bakery.json`](examples/bakery.json), change the story, then:

```bash
python3 clip_relay.py prompts my-story.json -o prompts.md
python3 clip_relay.py last-frame batch1.mp4
python3 clip_relay.py join batch1.mp4 batch2.mp4 -o film.mp4
python3 clip_relay.py sheet film.mp4
```

Paste the prompts into your video tool one at a time. `sheet` makes one picture with a frame for every second, so you can spot a scene in the wrong order. On Windows, type `python` instead of `python3`.

![Nine frames of the demo, one for each second](docs/sheet.png)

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
| `carry` | What stays and what changes from scene to scene | "Keep the same people, place, light, colours and voice." |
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
- `join` skips the first frame of every clip after the first, because it repeats the last frame before it. With `--fade` nothing is skipped.
- `join` never replaces a film that already exists.
- Video tools can limit automated use. Check the rules of your tool before you let an agent run it, or paste the prompts by hand. Follow the rules of the platform where you post, too.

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
