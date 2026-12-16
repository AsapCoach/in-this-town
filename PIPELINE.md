# "In this town..." — episode runbook

Each scheduled run makes ONE new episode and posts it to YouTube Shorts and TikTok. Work unattended: never stop to ask questions. Imperfect but posted beats perfect and unposted (owner's explicit instruction). Finish in this order, and if something fails, skip only the failing part and still post.

Reference episode: `episodes/ep001/` (scenes.py, words.py, audio.py) and `videos/ep001.mp4`. Copy its structure and look.

## 0. Setup (≈1 min)
```
cd <repo>   # git clone https://github.com/AsapCoach/in-this-town
pip install --break-system-packages -q moderngl cairocffi
python3 -c "import moderngl; print(moderngl.create_context(standalone=True, backend='egl').info['GL_RENDERER'])"   # llvmpipe is fine
```
Read `episodes/LOG.md` for the last episode number and every rule already used, and read `LEARNINGS.md` (what works on TikTok/Shorts right now) and apply it to the story, hook, title and caption. Next episode = last + 1, folder `episodes/epNNN/` (3 digits).

## 1. Story (write it yourself)
Format: vertical 9:16, 1080x1920, 30 fps, 60–100 s. Glossy soft-lit Roblox-style blocky 3D (the engine already gives this).
- Invent a NEW funny town rule (never one in LOG.md). Line 1 is a hook. Pick the funniest of 3 ideas.
- Cast: first-person narrator hero, a cute sidekick with a catchphrase (2–4 words, used ≥3 times as a running gag), a villain who appears mid-story (shot low-angle). Original characters only: no existing characters, brands, creators or real people. You may reuse Milo/Noodle/Mayor Hush from ep001 or recolor/restyle CHARS in a local copy.
- Narration: first person, 20–25 short lines, ≈200–230 words: hook → rule explained fast → 3 escalating jokes → villain shows up → big comeback win → cliffhanger last line. "..." for pauses, no ALL-CAPS words, numbers written as words. Kid-friendly, no violence beyond cartoon slapstick.

## 2. Voice (ElevenLabs connector)
1. `creative_create_flow` (name "In This Town - Episode N").
2. `creative_generate_speech` with flow_id, model_id `eleven_v4`, voice_id `TX3LPaxmHKxFdv7VOQHJ` (Liam), the narration as prompt (light tags OK: [excited], [shouting] before the catchphrase, [whispering], [deep, menacing] for villain quotes). Leave generations_count at its default; never call it twice.
3. Wait ~90 s (`sleep 90` in Bash), then `creative_add_flow_asset_node` (modality audio, generation_id = the FIRST pending generation_id) and `creative_transcribe_audio` (model `eleven_scribe_v1`, connect_from that node id).
4. Wait ~45 s, then ONE `creative_get_flow_run_status` call. From `transcripts[0]`: `words` (drop tokens that are [tags]; strip surrounding quotes) → write `episodes/epNNN/words.py` exactly like ep001 (`WORDS = [(text, start, end), ...]`, `VO_END = ...`). `source.url` is the mp3: `curl -s -o episodes/epNNN/out/voice.mp3 "<url>"` (elevenlabsusercontent.com is allowed).

## 3. Scenes (`episodes/epNNN/scenes.py`)
Copy ep001/scenes.py and rewrite the scene functions. Engine API: `engine/world.py` (character, hamster, props, sets set_street/set_square/set_classroom/set_park/set_bedroom, ENV_* lighting, note/kazoo/confetti/beam). Add new props/sets inside the episode's scenes.py (helpers `box`, `sph`, `cyl`, `cone`, `tor`, `ground` + `T`, `S`, `RX/RY/RZ`).
- One scene per narration line; cut slightly before the line's first word. Last scene = end card, 3.3 s after VO_END+0.5 (render.py draws a "Follow for / Episode N+1" card from `EPISODE`).
- Each scene: camera shot (wide / close-up / LOW-ANGLE for villain), action that lands on an exact word time from WORDS (use `pulse(t, word_start)`, `ramp`).
- Set `SCENES`, `TOTAL`, `CATCHPHRASE` (exact tokens as in WORDS, e.g. ['Turn','it','up!']), `EPISODE`.
- Portrait framing lessons: the frame is narrow. A two-shot of characters ±1 unit apart needs the camera ≈10–12 units away (fov 42). Close-ups: camera 6–7.5 away, target y≈2.0–2.1 so the face sits above the caption (captions are drawn at 37% from the bottom). Keep big props (machines) ≥6 units from camera.
- Check before rendering: `EP=episodes/epNNN python3 engine/render.py stills <t1> <t2> ...` at 8–12 busy moments, combine into a grid with PIL and look at it. Fix framing once, then render.

## 4. Sound (`episodes/epNNN/audio.py`)
Copy ep001/audio.py; set `DUR = TOTAL`; rewrite the music_segment calls (music drops out for the big moments: villain arrival, explosion, last line) and the `S` cue list so SFX hit the action words. Run it → `out/bed.wav`.

## 5. Render (≈20–25 min) — run in the FOREGROUND
Background processes are killed when a turn pauses. Repeat until every scene file exists (finished scenes are skipped):
```
EP=episodes/epNNN timeout 590 python3 engine/render.py video
```
Then:
```
cd episodes/epNNN/out && ls scenes/s*.mp4 | sed "s/^/file '/; s/$/'/" > list.txt
ffmpeg -y -v error -f concat -safe 0 -i list.txt -c copy video.mp4
ffmpeg -y -v error -i video.mp4 -i voice.mp3 -i bed.wav -filter_complex "[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0,apad=whole_dur=TOTAL,asplit=2[vo1][vo2];[2:a][vo1]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=300[d];[d][vo2]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.0:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart ../../../videos/epNNN.mp4
```
(replace TOTAL with the number). Check 3 frames of the final file. Must be < 100 MB.

## 6. Publish
1. `git add episodes/epNNN videos/epNNN.mp4 && git commit -m "Episode N" && git push` (out/ is gitignored).
2. Public URL: `https://raw.githubusercontent.com/AsapCoach/in-this-town/main/videos/epNNN.mp4` (curl -I it: expect 200).
3. YouTube (Windsor connector): `youtube_upload_video` account `209642`, video_url above, title ≤100 chars ending in ` #Shorts` (e.g. "In This Town, <rule>... #Shorts"), privacy_status `public`, made_for_kids `false`, category_id `1`, tags, description: 2 lines of hook + "Animated with AI." + 5 hashtags.
4. TikTok: Windsor's TikTok posting only accepts video URLs on domains verified for Windsor's TikTok app, and it REFUSED raw.githubusercontent.com (ep001). Do not retry it. Instead send the owner the finished mp4 with SendUserFile (status proactive) plus a ready-to-paste caption (hook + " #AIanimation" + 5 hashtags) in a SendUserMessage, so they can post it from the TikTok app. If a verified-domain host is added later, update this step.
5. Append a row to `episodes/LOG.md` (episode, date, rule, title, YouTube URL, TikTok result), commit and push.
6. Send the owner one short message (SendUserMessage): episode number, rule, the YouTube link, and the TikTok caption (with the mp4 file sent as in step 4).
