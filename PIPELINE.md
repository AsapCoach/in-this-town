# "In this town..." — episode runbook

Each scheduled run makes ONE new episode and posts it to YouTube Shorts and TikTok. Work unattended: never stop to ask questions. Imperfect but posted beats perfect and unposted (owner's explicit instruction). Finish in this order, and if something fails, skip only the failing part and still post.

Reference episode: `episodes/ep001/` (scenes.py, words.py, audio.py) and `videos/ep001.mp4`. Copy its structure and look.

## START HERE (2026-12-22)
- **Unfinished episode first:** if `episodes/epNNN/` exists but has no row in `episodes/LOG.md`, do NOT write a new story. Finish that one: voice.py, audio.py, check.py, stills, render, publish, log.
- Model for every new episode is **ep022** with `engine/kit.py` (`bright_town`, `crowd`, `close`, `finder`, `milo()`...). ep021 and older open too slowly: do not copy their openings.
- New required step before rendering: `EP=episodes/epNNN python3 engine/check.py` until it prints `RESULT: PASS`. It measures faces, empty area and text in the first 3 seconds, shot lengths, silence, length and the owner's rules.
- Where this file disagrees with the first section of LEARNINGS.md, LEARNINGS.md wins (length 62-66 s, no end card, {huss} not before 0:10).

## 0. Setup (≈1 min)
```
cd <repo>   # git clone https://github.com/AsapCoach/in-this-town
pip install --break-system-packages -q moderngl cairocffi kokoro-onnx soundfile
python3 -c "import moderngl; print(moderngl.create_context(standalone=True, backend='egl').info['GL_RENDERER'])"   # llvmpipe is fine
```
Read `episodes/LOG.md` for the last episode number and every rule already used, `episodes/NOTES.md` (engine helpers), and `LEARNINGS.md` (what works on TikTok/Shorts right now) and apply it to the story, hook, title and caption. Next episode = last + 1, folder `episodes/epNNN/` (3 digits).

## 1. Story (write it yourself)
Format: vertical 9:16, 1080x1920, 30 fps, **62–66 s** (TikTok Creator Rewards only pays for videos over 1 minute). Glossy soft-lit Roblox-style blocky 3D (the engine already gives this).
- Invent a NEW funny town rule (never one in LOG.md). Line 1 is a hook. Pick the funniest of 3 ideas.
- Cast: first-person narrator hero, a cute sidekick with a catchphrase (2–4 words, used ≥3 times as a running gag), a villain who appears mid-story (shot low-angle). Original characters only: no existing characters, brands, creators or real people. You may reuse Milo/Noodle/Mayor Hush from ep001 or recolor/restyle CHARS in a local copy.
- Narration: first person, 24–30 short lines, ≈225–235 words: hook → rule explained fast → escalating jokes → twist → ending → cliffhanger last line.
- **Stay monetizable: no template stories.** YouTube's "inauthentic content" policy refuses channels whose "characters are put in the same situation over and over again with the same outcome" or use "templated storylines". So each episode must differ in substance from the last 5 in LOG.md: a different setting (school, beach, space, supermarket, snow day, the hero's house...), a different kind of problem, and a different ending. Rotate the shape: sometimes no villain at all, sometimes the hero loses and it backfires, sometimes Noodle saves the day, sometimes a new one-off character (invented by us) causes the trouble, sometimes the mayor wins. Mayor Hush appears in at most every other episode. The intro/outro style can stay the same; the story cannot.
- Music stays our own (audio.py), except the three original meme clips the owner requires (`{huss}`, `{patryk}`, `{papa_fritas}` lines in narration.txt, see LEARNINGS): never add any other trending or claimed song, since YouTube blocks monetization of Shorts over one minute with claimed content. "..." for pauses, no ALL-CAPS words, numbers written as words. Kid-friendly, no violence beyond cartoon slapstick.

## 2. Voice (free, local — no ElevenLabs, no vidIQ credits)
The channel voice is **am_puck** (Kokoro TTS, open-source, runs on the CPU here). The owner chose it on 2026-12-16 so every episode sounds the same at no cost. Never switch to ElevenLabs, vidIQ voiceover or any other voice or paid service.
1. Write the narration to `episodes/epNNN/narration.txt`, one line per row exactly as in step 1 ("..." makes a pause).
   - **Helium voice (owner 2026-12-20):** voice.py makes am_puck high and fast like helium automatically. Never turn it off.
   - **Emotions (owner 2026-12-20, required):** start lines with an emotion tag so the voice gets louder, quieter, angry, sad etc. instead of just reading: `[excited]`, `[angry]`, `[loud]`, `[sad]`, `[whisper]`, `[suspense]`, `[confused]`, `[neutral]`. Tag at least 8 lines per episode and match the story (anger at the conflict, sad at the low point, whisper/suspense before the twist, excited at the payoff).
   - **Noodle the hamster (owner 2026-12-21, REQUIRED in every episode):** Noodle appears in every episode and has his own deep, slowed voice. Every line Noodle says is its own row starting with `[noodle]`, e.g. `[noodle] Just one clap.` (the narrator never speaks Noodle's words; no quote marks needed). Show Noodle on screen while he talks.
   - **What the helly gag (owner 2026-12-20, REQUIRED in every episode):** Noodle drops it out of nowhere. one line that is exactly `{helly}`, placed right after the most absurd moment of the story. voice.py plays an extremely deep, slowed "What the helly, bruv?" with a hard cut before it. In scenes.py, give that moment its own shot: hard cut to an extreme close-up of Noodle saying it, deadpan (or slow zoom in), desaturated/dark, held for the whole line. Add the three meme lines `{huss}`, `{patryk}`, `{papa_fritas}` (each alone on its own row) where the original sounds play; voice.py inserts them from sounds/.
2. `python3 engine/voice.py episodes/epNNN` (≈1 min; downloads the model from GitHub on first use) → `out/voice.mp3` and `episodes/epNNN/words.py` (`WORDS`, `VO_END`).
3. Check the voice is audible: `ffmpeg -i episodes/epNNN/out/voice.wav -af volumedetect -f null - 2>&1 | grep mean_volume` must be around -20 dB (ep18 went out SILENT at -61 dB; voice.py now refuses that). Also check the final mp4 the same way before uploading.
4. If the narration comes out under 60 s, add a line or two to the story and run it again.

## 3. Scenes (`episodes/epNNN/scenes.py`)
Copy the LATEST episode's scenes.py (ep018 or newer) and rewrite the scene functions. Engine API: `engine/world.py` (character, hamster, props, sets set_street/set_square/set_classroom/set_park/set_bedroom, ENV_* lighting, note/kazoo/confetti/beam). Add new props/sets inside the episode's scenes.py (helpers `box`, `sph`, `cyl`, `cone`, `tor`, `ground` + `T`, `S`, `RX/RY/RZ`).
- **Look upgrade (owner 2026-12-21, permanent):** the clean, bright toy-plastic look (soft shadows, sharp ink faces, cuffs/hems/elbows/knees, badges) lives in engine/engine.py, engine/faces.py and **engine/cast.py**. Model the next scenes.py on **ep018** (or a later episode), NOT on ep001-ep017: those contain old local copies of person()/human_head()/noodle() that bring the old graphics back. Import `from cast import *` after faces and never define person, human_head, hair, noodle, headband in scenes.py; change them in cast.py. New people: CHARS entry with options sleeve/hoodie/stripe/badge/pack (see the cast.py docstring). Faces: SMUG is now a cool half-closed look without mustache (good for Milo); new STAR (win), CRY (low point), YELL, WINCE, SIDEEYE, HAMFLAT (deadpan Noodle, use it for {helly}). Use `ring()` for glasses.
- Lighting rules: ceilings and other big overhead boxes need `shadow=False` or the whole room goes dark; keep walls light/mid-bright; night scenes need sunc >= 2.2 and a visible blue sky (see ENV_EXT in ep018).
- **Milo's player skin (owner 2026-12-21, permanent):** black leather jacket, white tee with gold "ASAP COACH" print (big print on the jacket back too), gold chain, watch, braids with shades pushed up, baggy denim, white high-tops with red soles. It comes from `CHARS['milo']` (player=True, hairstyle 'braids') plus the helpers in engine/world.py. engine/cast.py calls the player_* helpers for you. Check one still: Milo must show the ASAP COACH print and braids. Milo acts like a smooth, confident player (SMUG/GRIN faces, cool poses, leaning back, finger guns) while still being the funny main kid.
- Two shots per narration line (~1.8 s each, see LEARNINGS); cut slightly before the line's first word. No end card: `TOTAL = VO_END + 0.22`, last shot = first shot (loop).
- Each scene: camera shot (wide / close-up / LOW-ANGLE for villain), action that lands on an exact word time from WORDS (use `pulse(t, word_start)`, `ramp`).
- Set `SCENES`, `TOTAL`, `CATCHPHRASE` (exact tokens as in WORDS, e.g. ['Turn','it','up!']), `EPISODE`.
- Portrait framing lessons: the frame is narrow. A two-shot of characters ±1 unit apart needs the camera ≈10–12 units away (fov 42). Close-ups: camera 6–7.5 away, target y≈2.0–2.1 so the face sits above the caption (captions are drawn at 37% from the bottom). Keep big props (machines) ≥6 units from camera.
- Check before rendering: `EP=episodes/epNNN python3 engine/render.py stills <t1> <t2> ...` at 8–12 busy moments, combine into a grid with PIL and look at it. Fix framing once, then render.

## 4. Sound (`episodes/epNNN/audio.py`)
Copy ep022/audio.py (it imports the word times from scenes.py, so sounds and cuts cannot drift); rewrite the music_segment calls (music drops out for the big moments: villain arrival, explosion, last line) and the `S` cue list so SFX hit the action words. Run it → `out/bed.wav`.

## 5. Render (≈25–35 min; engine is ~2.8× faster per frame since 2026-12-22) — run in the FOREGROUND
Background processes are killed when a turn pauses. Repeat until every scene file exists (finished scenes are skipped):
```
EP=episodes/epNNN timeout 590 python3 engine/render.py video
```
Then:
```
cd episodes/epNNN/out && ls scenes/s*.mp4 | sed "s/^/file '/; s/$/'/" > list.txt
ffmpeg -y -v error -f concat -safe 0 -i list.txt -c copy video.mp4
ffmpeg -y -v error -i video.mp4 -i voice.mp3 -i bed.wav -filter_complex "[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0,apad=whole_dur=TOTAL,asplit=2[vo1][vo2];[2:a][vo1]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=300[d];[d][vo2]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.0:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart ../../../videos/epNNN.mp4
```
(replace TOTAL with the number). Check 3 frames of the final file. Must be < 100 MB and **at least 62 s** (`ffprobe` the duration). If shorter, add story lines and redo the voice and timings, don't just pad the end card.

## 6. Publish
1. `git add episodes/epNNN && git commit -m "Episode N" && git push` — code and narration only. **Never commit the mp4** (videos/ is gitignored since ep004): at 3 videos a day GitHub would pass its ~5 GB repository limit within two months.
2. Upload the mp4 straight to vidIQ (free): `vidiq_video_upload` with `localFile` = {path: absolute path of videos/epNNN.mp4, sizeBytes: `wc -c` of it, contentType: "video/mp4"} and title "In This Town - Episode N". It returns a shell command: run it in Bash (it prints a finalize call when done), then call `vidiq_video_upload` with just the `uploadId` until status is "ready". Its `videoUrl` is a public link (use it only for the Windsor fallback).
3. YouTube (vidIQ connector first; Windsor only as fallback). The owner connected @bigsecretalex to vidIQ on 2026-12-16; vidIQ's free plan allows 3 YouTube uploads a day, Windsor's free plan only 1 a day (both reset at midnight Pacific).
   1. Use the `uploadId` from step 2 (the same one for TikTok in step 4).
   2. `vidiq_social_post_draft_create`: `media` = [{type: "video", id: uploadId}], one destination: platform `YOUTUBE`, platformAccountId `UC_xOeNtFJuyuoS1301Kj9cQ`, title ≤100 chars ending in ` #Shorts` (e.g. "In This Town, <rule>... #Shorts"), privacyStatus `public`, categoryId `1`, tags, text (= description): 2 lines of hook + "Animated with AI." + 5 hashtags. Skip the optional paid "polish" edits.
   3. `vidiq_social_post_publish` with postId and revision (standing approval from the owner covers this), then `vidiq_social_post_status` after ~60 s for the postUrl.
   4. Only if vidIQ YouTube fails (account missing/canPublish false, daily limit, refused after one retry): Windsor `youtube_upload_video` account `209642`, video_url = the `videoUrl` from step 2, same title/description/tags, privacy_status `public`, made_for_kids `false`, category_id `1`. If both fail, log it and tell the owner (they may need to re-authorize YouTube in vidIQ).
4. TikTok via **Buffer** (owner's decision 2026-12-17, replaces vidIQ for TikTok; vidIQ TikTok posts hang, see notes below). Standing approval covers posting each new episode publicly with comments on and the AI-generated label.
   1. Load the Buffer tools with ToolSearch ("+Buffer post channel"). Organization "My organization" = `6b246173a61e47d990c91ac2` (free plan: 3 channels, 10 scheduled posts per channel; API rate limit 600 requests/day).
   2. `list_channels` → the TikTok channel (service tiktok, Bigsecretalex). If there is none or it is disconnected, skip TikTok and tell the owner to add/reconnect TikTok in Buffer (publish.buffer.com → Channels → Connect TikTok).
   3. Upload: `upload_asset` with organizationId and `file` = {name: "epNNN.mp4", size: `wc -c`}; it returns an upload URL; run `curl -sS --fail-with-body -X PUT --data-binary "@videos/epNNN.mp4" "<url>"` in Bash (works from the workspace; answer has status "ready").
   4. `create_post`: channelId (TikTok), schedulingType `automatic`, mode `shareNow`, text = caption (hook + " #AIanimation" + 5 hashtags), assets [{video: {id}}], metadata.tiktok {isAiGenerated: true}.
   5. Check with `get_post` every ~2 min until status "sent" (link in the post) or "error" (read the error field). Never create a second Buffer post for the same episode unless the first one is status error.
   6. Proven 2026-12-17 (ep7): sent in ~2 min, get_post returns the TikTok link in `externalLink`.
   7. Log the result. Do NOT also post the episode to TikTok through vidIQ (duplicate risk).
   Old vidIQ TikTok notes (kept for reference):
   (OLD, do not use) TikTok via vidIQ (the owner gave standing approval on 2026-12-16 to post every new episode automatically with these settings, so do not ask or wait for a yes):
   1. Use the `uploadId` from step 2.
   2. `vidiq_social_post_draft_create`: `text` = caption (hook + " #AIanimation" + 5 hashtags), `media` = [{type: "video", id: uploadId}], one destination: platform `TIKTOK`, platformAccountId `_0001GDyLvs4rvzN3eZ8yPjp5ulykDTK8Q6V` (Bigsecretalex), privacyLevel `PUBLIC_TO_EVERYONE`, allowComment `true`, musicUsageConfirmed `true`, isAiGenerated `true`. Skip the optional paid "polish" edits it offers (the video already has captions).
   3. `vidiq_social_post_publish` with the draft's postId and revision. Publishing runs in the background.
   - Always a SEPARATE draft for TikTok (never in one draft together with YouTube), audio 48 kHz (step 5 does this), caption like eps 3–4 (#AIanimation #inthistown #animation #funny #fyp).
   - Before posting, `vidiq_social_post_list` platforms TIKTOK: if an earlier TikTok post is still submitted/inProgress, the new one queues behind it (vidIQ sends one at a time per account), so expect a wait.
   - **Known problem since 2026-12-17 (eps 5–6):** every vidIQ TikTok post hangs on "TikTok is still processing the post" and ends in reconciliationRequired; nothing reaches the profile (owner checked). Eps 3–4 (2026-12-16) went through in ~1 min with practically the same files. Ruled out: audio sample rate (ep5's first try still had the eps 3–4 mix), upload path (localFile and url import both hang), separate vs combined draft. Bug reported to vidIQ (feedbackId 45ad4838-cb73-45f5-b43d-c5a453866f5b). Until it works again: make exactly ONE TikTok attempt per episode (never retry or repost the same episode: repeated attempts look like spam to TikTok and vidIQ already warns "too_close"), keep ≥1 h between TikTok attempts, and log the result.
   - **Diagnosis 2026-12-17 (ep7, owner asked to solve it):** a SELF_ONLY (private) test post of ep7 via vidIQ hung exactly like the public ones ("TikTok is still processing" after 3 attempts), so it is NOT TikTok's public-post moderation but the media transfer between vidIQ and TikTok. Developer reports (conductor PR #729, Nov 2026) show TikTok's PULL_FROM_URL download queue sometimes stalls for hours (~24 h); if the source link expires first, the post hangs forever. Only vidIQ can fix that. vidIQ offers no inbox/draft delivery for this account ("TikTok posts need a privacy level"). Windsor's TikTok action refuses every URL not on a domain verified for Windsor's own TikTok app (tested again with the vidIQ storage URL: refused), so Windsor cannot work.
   - **Fix in use since 2026-12-17: Buffer** (step 4 above).
   - Keep checking `vidiq_social_post_status` every ~2 min for up to 30 min until it is completed with a postUrl; eps 3–4 finished in ~1 min, ep5 (2026-12-17) hung on "TikTok is still processing the post" for over an hour. If it is still stuck at the end of the run, schedule a follow-up check (send_later, ~30 min) instead of reposting, so the channel does not get duplicates; the owner does not want to post manually.
   4. If the account is missing or canPublish is false (`vidiq_social_account_list` platform TIKTOK), or publishing fails after one retry, fall back: send the owner the mp4 with SendUserFile plus the caption, and tell them the TikTok connection in vidIQ needs reconnecting.
   (Windsor's TikTok action refuses raw.githubusercontent.com URLs; do not use it.)
5. Append a row to `episodes/LOG.md` (episode, date, rule, title, YouTube URL, TikTok result), commit and push.
6. Send the owner one short message (SendUserMessage): episode number, rule, the YouTube link, and the TikTok result (posted, or the fallback file + caption).
