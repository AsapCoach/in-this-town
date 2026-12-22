# What works — living notes for "In this town..." episodes

Every episode run reads this before writing the story. The research task (twice a week) rewrites it. Last update: 2026-12-21. Engine helpers, render notes, monetization history and TikTok data notes: `episodes/NOTES.md` (read it too). Learn patterns only; never copy other creators' stories, characters, lines or audio.

## Top 3 changes for the next episodes
1. **Cut every ~1.8 s: two shots per narration line.** @synelite1 uses ~32 shots in 60 s; we use one shot per line (~25 shots in 75 s, ≈3 s each). In scenes.py split each line's scene at a mid-line word (`at(word)`): shot A wide/establishing, shot B push-in or reaction close-up. Target 36–42 SCENES entries per episode, none longer than 2.5 s.
2. **Shorter and loopable: VO 64–68 s, end card ≤1 s, last line flows into line 1.** Our best retention is ep10 (69 s, 80% avg view = replays), the 83–88 s ones sit at 45–54%. Set the end-card scene to 1.0 s (not 3.3 s) so the replay starts on the hook; with the short card the VO itself must reach ≥64.5 s (total ≥65.5 s). The last spoken line must make sense followed by "In this town..." (e.g. end on `{huss}` or "...and that's how it works in this town.").
3. **Give the rule a "catch" and a comment-bait question built into the story.** @synelite1's 1.6M video states the rule AND its catch in 4 s ("...you get one dollar. But saying your own name gets you nothing."), and their 4K-comment video is a ban rule ("clapping is illegal"). Viewers comment their own answer (their name, what they'd do). We have 2 comments on 16 videos. Line 2 = the catch; pick rules where every viewer has a personal answer; end the YouTube description with that question ("What would your name earn?"), no on-screen CTA.

## Hook and story shape
- Line 1 = "In this town, <rule>." — done by 0:03, first shot already shows it: a high-angle overhead town shot pushing down onto the rule happening (synelite opens this way).
- Line 2 = the catch/limit of the rule. Then a rapid montage of townsfolk living the rule (~1 s each, a repeated sound each time), then the hero is the exception (underdog), a turning point, the whole town copies, hero ends on top or back alone.
- "In this town every <X>... except me" still works: use it about every other episode, not every time (variety rule).
- Rotate shapes so no two of the last 5 match (backfire, Noodle saves the day, hero loses, one-off rival, mayor wins). Ban/illegal rules and money/reward rules are proven; physics flips still fine.
- Satisfying visual payoff in the last 10 s (a pile of something, a crowd cheering, the town copying the hero).

## Pacing and edit (build these in)
- Shots: see Top 1. Camera: push-ins on reveals, low-angle on the winner/villain, overhead tracking for crowds, `cam(..., shake=0.05*pulse(t, hit, 0.3))` on every landing/impact.
- Narration ≈3 words/s (am_puck at speed 1.0 already gives this; never change the voice). No dead air between lines.
- **Rule motif sound:** give each episode's rule ONE signature SFX (synelite: a coin ding every time the rule pays). In audio.py make a short `motif()` (e.g. `chime()` pitched up, or `bloop()`/`color_pop()`) and fire it on every montage example and on the payoff, 6–10 times per episode.
- Other SFX to place: sad descending slide/violin (`violin_swell()`/`sad_kazoo()`) at the low point, record `scratch()` + `thud()` on any "CANCELED/NO" moment, `cheer()` at the win, rapid repeated motif hits for the "jackpot" payoff, cartoon sneeze/squeak gags.
- Music: bouncy pizzicato/synth-pop at **120–128 BPM**. At the sad beat don't stop it: low-pass it (`lp(music_segment, 600)`) for 4–7 s; build energy from the turning point to the end. Full drop-out only for one big hit.

## Captions, faces, voice
- Captions (engine already does this, keep): 1 word at a time, bold Poppins, **white with thick black outline**, pop-in scale, 37% from the bottom; meme words and BIG_PHRASES big yellow. Add the rule's key word to `BIG_PHRASES` (e.g. ['dollar']) so it pops big each time (synelite enlarges names/numbers).
- Faces switch on every beat. **Add two faces to engine/faces.py** (atlas is full at 16 tiles: make it 4×5, S*4 × S*5, and fix the UV row count where the atlas is sampled): `STAR` (yellow 5-point star eyes + open smile: joy/greed/winning) and `CRY` (SAD face + one blue tear drop under the left eye: the hero's low point). Use STAR at the payoff, CRY at the low point.
- Keep faces above the caption band (target y≈1.9–2.1 on close-ups).

## Our recurring bits (owner's requests — keep)
- **Milo** (player skin since 2026-12-21: black jacket, ASAP COACH print, gold chain, braids; confident player energy) and **Noodle** in every episode; **Mayor Hush** at most every other episode.
- **All three original meme sounds in EVERY episode** (owner 2026-12-20): lines exactly `{huss}`, `{patryk}`, `{papa_fritas}` in narration.txt, never spoken by the narrator; voice.py inserts the clips + big yellow captions. `{huss}` right after the hook, `{patryk}` when someone calls/shouts, `{papa_fritas}` at the big happy beat (≈3 s). Cast: Dribble Dan (huss kid), Patryk the bunny, Papa Frita the potato (our designs). The clips add ≈10 s, so ≈185–195 spoken words give 64–68 s VO.
- Papa-Fritas clip is from a real song: keep ≤3 s, once. If a claim/mute appears, log it and tell the owner.
- Holiday rules around Christmas/New Year.

## Titles, captions, hashtags, timing
- YouTube title: "In This Town, <Rule>..." + emoji + " #Shorts" (the one without #Shorts got 27 views).
- Description: 2-line hook, "Animated with AI.", the comment question from Top 3, 3–5 hashtags (#inthistown #roblox #robloxstory #shorts + 1 topic).
- TikTok caption like synelite: "In this town <rule> <emoji>" + #inthistown #roblox #robloxstory #robloxanimation + 1 topic (+ #AIanimation).
- Post evenings US time / weekend mornings; daily consistency beats bursts.

## Style model: TikTok @synelite1 (owner 2026-12-20: copy look, sound, edit, captions, format; stories stay ours)
- Numbers (read 2026-12-21): pinned hits from 11-20: "everybody huss" 27.2M, "GTA 6 except me" 18.0M, "every ball sleeps" 14.3M. Since then 0.2–1.6M each: "someone says your name you get $1" 1.6M, "clapping is illegal" 1.5M (4K comments), "Santa doesn't say ho ho ho" 0.8M, "every huss costs one dollar" 0.6M. Length 60–66 s. Posts ~1–2 a day.
- Watched 2026-12-21: "name = $1" (61 s). Overhead town shot → rule + catch by 0:04 → montage of rich townsfolk whose names are common words, coin ding on each → hero nobody names (tear face, sad strings, music low-passed) → night discovery → tournament, town copies the trend → coin waterfall, hero on a gold pile (low angle, star eyes), old rich folk frown → last "huss huss" flows into "In this town". ~32 shots, 1.85 s average. Young male narrator ~3 words/s. Music 120–128 BPM pizzicato/synth pop. Captions 1–3 words, white + black outline, scale pop; names in caps. No on-screen CTA. They reuse a small recurring cast (huss kid, bunny) across episodes — like our Dan/Patryk/Papa Frita.
- Earlier notes still valid: classic blocky R6 avatars, faces switch per beat, basketball dribble under huss scenes, crowd chants/cheers, music switches style when people party.
- Learn patterns only: never reuse their characters, lines, videos or audio.

## Trend status (2026-12-21)
- The pinned huss mega-hits are a month old; synelite's new videos get 0.2–1.6M, so the huss wave is over but the format still pulls on a big account. Trend trackers count "In this town/world" as the steadiest Roblox-story theme (82 of 2.6K tracked videos, "Steady"); rules with stakes (money, bans, secrets) and early conflict lead.
- Retention guides (2026): hook in 1–3 s; replays push avg view % over 100% on short videos; aim ≥70–80% avg view on ~60 s Shorts. Only engaged views count for YPP.
- Copycat template spam burns out in ~2 weeks: variety is also our monetization safety.

## Our results (YouTube, read 2026-12-21 via Windsor; views/likes lifetime, avg view % = last 30 days, eps 11–16 not in analytics yet)
| Ep | Rule (short) | Length | Views | Likes | Like % | Com. | Avg view % | Subs+ |
|----|--------------|--------|-------|-------|--------|------|------------|-------|
| 1 | Theme song (no #Shorts) | 1:32 | 27 | 0 | 0 | 0 | 58 | 0 |
| 2 | Lies = balloons | 1:27 | 1,443 | 26 | 1.8 | 0 | 45 | 2 |
| 3 | Embarrassed → shrink | 1:28 | 1,446 | 24 | 1.7 | 0 | 51 | 6 |
| 4 | Yawn = sleep | 1:23 | 1,353 | 24 | 1.8 | 0 | 54 | 0 |
| 5 | Grumpy snow | 1:09 | 1,452 | 20 | 1.4 | 0 | 48 | 1 |
| 6 | Sing → float | 1:06 | 493 | 6 | 1.2 | 0 | 62 | 1 |
| 7 | Color of food | 1:15 | 1,326 | 23 | 1.7 | 1 | 64 | 4 |
| 8 | Sneeze swaps heads | 1:17 | 1,201 | 18 | 1.5 | 0 | 64 | 2 |
| 9 | Presents grow | 1:12 | 15 | 0 | 0 | 0 | 37 | 0 |
| 10 | Hiccup teleports | 1:09 | 1,075 | 19 | 1.8 | 0 | **80** | 4 |
| 11 | Snow tastes like thoughts | 1:18 | 932 | 13 | 1.4 | 0 | – | – |
| 12 | Laugh → hair grows | 1:18 | 990 | 17 | 1.7 | 0 | – | – |
| 13 | Fall → all fall | 1:11 | 843 | 10 | 1.2 | 0 | – | – |
| 14 | Everybody bounces (memes) | 1:16 | 864 | 7 | 0.8 | 1 | – | – |
| 15 | Drawings come alive | 1:14 | 852 | 7 | 0.8 | 0 | – | – |
| 16 | Every pet flies | 1:15 | 781 | 4 | 0.5 | 0 | – | – |
- Channel: 28 subs, 16.1K lifetime views. Every Short stalls at ~0.8–1.5K views: the seed audience never expands. Retention is the lever: shorter episodes (ep6–10, 66–77 s) hold 62–80% vs 45–54% for 83–88 s.
- Ep9 got only 15 views (all others ≥490): YouTube likely never pushed it. Owner could check it in YouTube Studio for a restriction/claim.
- Eps 14–16 (first with meme clips) have the lowest like rate (0.5–0.8% vs 1.2–1.8%), but they are only 1–2 days old. Re-check next run before judging the memes.

## Owner's standing rules (keep in every episode)
- Voice: the free local **am_puck** (Kokoro, engine/voice.py) only, always with the helium effect (high + fast). No ElevenLabs, no vidIQ voiceover, no paid voice; never change it or remove the helium.
- ≥8 emotion tags per episode; Noodle in every episode with his own deep voice (≥2 `[noodle]` lines, shown on screen while he talks); exactly one `{helly}` line by Noodle after the most absurd moment (own deadpan, desaturated close-up shot).
- Graphics: the upgraded look of 2026-12-21 (engine/cast.py + engine/faces.py + engine/engine.py) in every episode; stories, characters, voice and format stay the same.
- Milo always in his player skin (black jacket, ASAP COACH print, gold chain, braids); never the old orange hoodie.
- **All three original meme sounds in every episode** via `{huss}`, `{patryk}`, `{papa_fritas}` lines in narration.txt; the narrator never says these words.
- Story variety every episode (YouTube inauthentic-content policy): new setting, new kind of problem, new ending vs the last 5.
- Own music only (audio.py); never a trending or claimed song.
- **65 s minimum** (TikTok Creator Rewards counts only videos over 1 minute).
- Episode runs spend no vidIQ credits (only this research task has the owner's 15-credit budget per run); never commit mp4s.

## Monetization (thresholds unchanged; history in episodes/NOTES.md)
- YPP: 1,000 subs + 10M Shorts views in 90 days (20M for new applicants from 1 Feb 2027). TikTok Creator Rewards: 10K followers + 100K views in 30 days, videos >1 min.
- 2026-12-21: 28/1,000 subs, ≈16K lifetime views. Far from both.
- 2026-12-22 (ep21 run): no new numbers read (no free source this run); thresholds re-checked, unchanged (YPP doubles for new applicants from 1 Feb 2027). Far from both.
- 2026-12-22 (ep20 run): no new numbers read (no free source this run); thresholds re-checked, unchanged (YPP doubles for new applicants from 1 Feb 2027). Far from both.
- 2026-12-21 (ep19 run): no new numbers read (no free source this run); thresholds re-checked, unchanged (YPP doubles for new applicants from 1 Feb 2027). Far from both.
- 2026-12-21 (ep18 run): no new numbers read (no free source this run); thresholds re-checked, unchanged. Far from both.
- 2026-12-21 (ep17 run): no new numbers read (no free source this run); thresholds re-checked, unchanged. Far from both.

## Owner voice rules (2026-12-20, standing)
- Narrator = am_puck with the helium effect (high + fast), built into engine/voice.py.
- Emotions audible: emotion tags on lines ([excited] [angry] [loud] [sad] [whisper] [suspense] [confused]).
- Noodle the hamster is in every episode with his own deep, slowed voice: his lines start with `[noodle]`.
- Every episode has exactly one `{helly}` line, dropped by Noodle out of nowhere: extremely deep, slowed "What the helly, bruv?" with a hard cut, right after the most absurd moment, with a shocked close-up shot.
