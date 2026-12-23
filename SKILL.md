---
name: clip-relay
description: Turn a story into prompts for short video clips that continue from each other, save the last frame of a clip to start the next one, and join clips into one MP4. Use when someone wants a longer video from a generator that only makes short clips, or asks for the last frame, scene prompts, or joining clips.
---

# Clip Relay

You prepare prompts and work with local files. The person runs the video website.

Run the script from this skill's folder: `python3 <this folder>/clip_relay.py`. It needs FFmpeg.

## Rules

- Do not open, click or type in the video website. The person pastes prompts, presses Generate, spends credits and downloads.
- The story belongs to the person. If a scene, person or line is missing, ask. Do not invent plot.
- Keep the original clips. Write results to new files.
- Say only what you checked. Pictures do not prove that sound or movement is right.

## Steps

1. **Story file.** Put the person's story in JSON, in the format of `examples/bakery.json`. One `action` per scene, with only as much as fits in one clip. Write an `ends_on` for every scene: a sharp, calm picture that the next scene can start from. Put fixed details of people and places in `keep`.
2. **Prompts.** Run `prompts story.json -o prompts.md`. Give the prompts for the first chat in copy boxes.
3. **Download.** Ask for the finished file. If the tool returns the whole video so far, only the last video of each chat is needed. If it returns separate clips, all are needed.
4. **Last frame.** Run `last-frame chat1.mp4`, then look at the picture. If it is blurred or mid-action, say so and suggest making the last scene again. If it is good, the person attaches it at the start of the next chat.
5. **Repeat** for each chat.
6. **Join.** Run `join chat1.mp4 chat2.mp4 -o film.mp4`. Use `--fade 0.25` only if a cut is visible.
7. **Check.** Run `sheet film.mp4`, look at the picture for order and sudden changes, and compare the length with the plan. Ask the person to watch it once with sound.

## Problems

- **Later clips lose scenes:** too many clips in one chat. Lower `clips_per_chat`.
- **A face or colour changes:** add more detail to `keep`, and make that clip again from the same last frame.
- **A word is said twice at a join:** cut the repeated part from the start of the second clip, then join again.
