---
name: clip-relay
description: Turn a story into one longer video made of short AI clips that continue from each other. Plans the scenes, runs them in a Gemini notebook through Antigravity's built-in browser (or gives prompts to paste by hand), saves last frames and joins the clips into one MP4. Use when someone wants a longer video from a generator that only makes short clips, or asks for scene prompts, the last frame of a clip, or joining clips.
---

# Clip Relay

Run the script from this skill's folder: `python3 <this folder>/clip_relay.py`. It needs FFmpeg.

## Who does what

| The person | The agent |
|---|---|
| Tells the story | Writes the story file and the prompts |
| Signs in to Gemini | Opens Gemini, makes the notebook, sends the prompts |
| Uploads every picture in the chat box | Says which picture, and waits |
| Downloads the last video of each batch | Saves the last frame, joins and checks |

No built-in browser? The person pastes the prompts by hand. All other steps stay the same.

## Rules

- Never type a password or payment. The person signs in.
- Before the first prompt, say how many clips the film needs and wait for a yes. Every clip uses the person's Gemini allowance.
- If Gemini says the limit is reached, stop and tell the person when it resets.
- Do not try to upload or download in Gemini. Ask the person, then wait for "done".
- The story belongs to the person. If a scene, person or line is missing, ask. Do not invent plot.
- Keep the original clips. Write results to new files.
- Say only what you checked. Pictures do not prove that sound or movement is right.

## Steps

1. **Story file.** Put the story in JSON, in the format of `examples/bakery.json`. One `action` per scene, with only as much as fits in one clip. Write an `ends_on` for every scene: a sharp, calm picture that the next scene can start from. Put fixed details of people and places in `keep`. If the place, season or light changes between scenes, write in `carry` what stays and what changes: it replaces the standard "keep the same place and light" line.
2. **Prompts.** Run `prompts story.json -o prompts.md`. Show the person the scenes and the number of clips.
3. **Notebook.** Open Gemini in the built-in browser and let the person sign in. Make a new notebook named after the film. Add a short general description: the story, the style, and what must stay the same.
4. **Pictures.** If the film uses pictures of people, places or products, the person uploads them in the chat box.
5. **First batch.** Start a chat in the notebook. Before every prompt, check that video is selected and the shape (16:9 or 9:16) is right. Send one prompt and wait until its video is ready before the next. Stop after 4 clips, about 41 seconds.
6. **Download.** Ask the person to download only the last video of the batch. It holds the whole batch. If the tool gives separate clips, all are needed.
7. **Last frame.** Run `last-frame batch1.mp4`, then look at the picture. If it is blurred or mid-action, say so and suggest making the last scene again.
8. **Next batch.** Start a new chat, or a new notebook with the same description. The person uploads the last frame in the chat box. Then send the next 4 prompts. Repeat steps 5 to 8 until the story is finished.
9. **Join.** Run `join batch1.mp4 batch2.mp4 -o film.mp4`. Use `--fade 0.25` only if a cut is visible.
10. **Check.** Run `sheet film.mp4`, look at the picture for order and sudden changes, and compare the length with the plan. Ask the person to watch it once with sound.

## Problems

- **Later clips lose scenes:** too many clips in one chat. Lower `clips_per_chat`.
- **A face or colour changes:** add more detail to `keep`, and make that clip again from the same last frame.
- **A word is said twice at a join:** cut the repeated part from the start of the second clip, then join again.
