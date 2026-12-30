# What works — living notes for "In this town..." episodes

Every episode run reads this before writing the story. The research task (twice a week) rewrites it. Last update: 2026-12-28. Engine helpers, render notes, monetization history and TikTok data notes: `episodes/NOTES.md` (read it too). Learn patterns only; never copy other creators' stories, characters, lines or audio.

## Next 3 changes (2026-12-28, from our own curves)
1. **Move `{huss}` to 25 s or later, inside the story.** In all 12 episodes 26-37 huss sat at 11-15 s, straight after the montage, and the curve fell hardest there: median -8.5 points in the 5 s after huss starts (30 % of the viewers still watching), versus -1 point from 25 to 30 s. Put it on a story beat (a reaction at the turning point or when the town copies the hero), never as the montage's last item. **`engine/check.py` now FAILs if huss starts before 25 s** (`HUSS_MIN = 25`). The owner rule still holds: huss in every episode, after 0:10, never spoken by the narrator. Re-measure after 4 episodes.
2. **Fix the 1 s → 2 s cliff with a FLASH-FORWARD frame 1.** FIRST_HIT in shot 1 (ep26-37) moved 1 s only a little (73 % vs 71 %) and 2 s not at all (56 % vs 55 %): we still lose 16-17 points in second 2, the biggest step of the video. Next test: frame 1 = the story's biggest absurd image from the climax (the piggy bank blocking the sun, the line around the planet, the plate mountain), with HOOK text and the rule said over it. At ~1.3 s, hard cut to "It started like this..." montage. "Show the result first, the cause after." Mark it in scenes.py as `FLASH_FORWARD = True` so the next research run can compare those episodes. **First test: ep38** (house stuffed with 300 people, roof pops at 0.3 s; huss at 28.9 s).
3. **Write more rules like ep35, ep37 and ep29 (it costs you, or you lose your place), with the whole town in one giant image.** They have our best curves ever (ep37: 51 % at 5 s, 44 % at 10 s, 23 % at 30 s; ep35 and ep29: 46 % at 5 s). Our weakest new ones are "thank you" (ep31), "cheat" (ep33) and "lie" (ep32): rules with no money, place or home at stake. All are under 300 views, so this is a lead, not proof.

## Our results (TikTok via Windsor, read 2026-12-28, lifetime; % still watching)
| Ep / group | Views | Len s | 1 s | 2 s | 5 s | 10 s | 30 s | End (full %) | Avg watch s |
|----|-------|-------|-----|-----|-----|------|------|--------|-------------|
| Median ep1-21 (old opening) | 372 | 75 | 71 | 55 | 34 | 25 | 14 | 2.8 | 14.1 |
| Median ep22-25 (new opening) | 205 | 65 | 70 | 57 | 37 | 28 | 18 | 7.5 | 15.4 |
| **Median ep26-37 (+FIRST_HIT, no pause after huss)** | **123** | **66** | **73** | **57** | **43** | **34** | **16** | **7.9** | **15.8** |
| View-weighted ep1-21 / ep22-37 | 10,101 / 2,656 total | | 69 / 72 | 53 / 57 | 35 / 42 | 26 / 33 | 17 / 17 | 2.7 / 7.9 | |
| 12 (best old) | 1164 | 77 | 73 | 63 | 47 | 38 | 25 | 3.1 | 23.2 |
| 26 (ep12 v2) | 297 | 66 | 70 | 57 | 46 | 37 | 18 | 8.8 | 15.9 |
| 27 | 274 | 66 | 70 | 55 | 41 | 34 | 15 | 6.6 | 15.0 |
| 28 | 95 | 63 | 76 | 56 | 44 | 34 | 12 | 9.7 | 15.2 |
| 29 | 209 | 65 | 76 | 61 | 46 | 37 | 20 | 8.9 | 21.7 |
| 30 | 230 | 65 | 70 | 55 | 42 | 34 | 17 | 7.8 | 15.7 |
| 31 | 82 | 65 | 69 | 51 | 41 | 34 | 13 | 1.9 | 12.6 |
| 32 | 104 | 66 | 66 | 53 | 36 | 28 | 15 | 3.7 | 12.2 |
| 33 | 93 | 64 | 72 | 54 | 37 | 29 | 10 | 4.0 | 11.3 |
| 34 | 116 | 66 | 77 | 63 | 38 | 31 | 16 | 8.6 | 18.1 |
| 35 | 201 | 66 | 76 | 61 | 46 | 39 | 23 | 10.4 | 20.9 |
| 36 | 101 | 66 | 74 | 63 | 43 | 36 | 16 | 6.2 | 16.0 |
| 37 | 130 | 65 | 81 | 68 | 51 | 44 | 23 | 8.1 | 20.9 |
- **Verdict on the new opening (16 videos, 2,656 views pooled): better from 5 s on, but it did not fix seconds 1-2.** 5 s: 34 → 43 %, 10 s: 25 → 34 %, full watches 2.8 → 7.9 % (partly because the videos are 10 s shorter). 1 s 71 → 73 %, 2 s 55 → 57 %: almost no change. At 30 s the gain is gone (14 → 16 %) because huss (11-15 s) and helly (~36 s) eat it. Every single video is under 300 views (noise on its own); the direction holds in 12 of 12, so we keep the opening.
- Where viewers leave (median curve ep26-37): 1→2 s -17, 2→3 s -6.5 (line 2 / shot 3), **huss window 12-20 s: 34 → 21 %**, helly 36-41 s: about -3 points (≈20 % relative; owner rule, keep it and give it a big visual right after), flat ~0.2/s otherwise.
- Views per TikTok keep falling (ep1-12 mostly 600-1,750; ep26-37 82-297). No video beat 3x our median (597). ep26, the second version of ep12, got the most views of the new ones on both platforms (TikTok 297, YouTube 1,025), so second versions are still worth doing.
- **YouTube** (Windsor, analytics up to ep31): median avg view % old 51 / new 51 (unchanged on shorter videos), avg view duration 46 s → 38 s, median views 982 → 641 (new ones only 3-6 days old). Best new: ep30 1,104 views / 56 %, ep26 1,025 / 50 %, ep23 1,009 / 48 %; ep29 64 %. All-time best still ep12 (83 %) and ep10 (75 %). 0-4 subs per video.

## THE FIRST 5 SECONDS (measured 2026-12-22, confirmed 2026-12-28: 5 s went 34 → 43 %)
1. **Frame 1 = big readable face + crowd + hook text + the rule already happening** (FIRST_HIT ≤ 0.5 s with the motif SFX; next test: flash-forward, see Next 3 #2). No establishing shot. Hero or victim ≥10 % of frame height, 20-40 townsfolk living the rule (`crowd()` in engine/kit.py), `HOOK` = 2 lines of 2-4 words, ideally the consequence ("LOSE IT ALL"). Rule fully spoken by 3 s; shots 2 and 3 within the first 4 s.
2. **No meme clip before 25 s** (huss at 0:03 cost viewers in ep14-21; huss at 11-15 s cost 30 % of those left in ep26-37).
3. **62-66 s, no end card, real loop.** Last line flows into line 1, last shot = first shot.
4. **1.1-1.4 s per shot, no dead air.** render.py adds a snap zoom on every cut.
5. **Rules with stakes beat cute physics** (costs money, lose your place or home, someone takes your stuff).
6. **`EP=... python3 engine/check.py` must say PASS before rendering.** Model episode: **ep037** for the opening and pacing (but move huss later).

## Hook and story shape
- Top-25 "In this town" videos (fableclip, auto-captions): rule → roll call of 3-5 townsfolk, one gag each → "but me" → trigger → escalating plan → the whole town watches → flip or part-2 line. Ours already follows this; keep it.
- Line 1 = "In this town, <rule>." done by ~2 s; line 2 = the catch. Montage ~1 s per person with the motif SFX each, the hero is the exception, turning point, the town copies, the hero on top or back alone.
- Rotate shapes so no two of the last 5 match (backfire, Noodle saves the day, hero loses, one-off rival, mayor wins). Satisfying visual payoff in the last 10 s.

## Pacing, sound, captions, faces
- Camera: push-ins on reveals, low angle on the winner or villain, overhead for crowds, `shake=0.05*pulse(...)` on every impact.
- Narration ≈3 words/s, the narrator never stops (no gaps over 0.3 s).
- Rule motif SFX (`motif()` in audio.py) 6-10 times, the first at `FIRST_HIT`. `scratch()`+`thud()` on any NO moment, `cheer()` at the win. Music 120-128 BPM pizzicato/synth-pop; low-pass it 4-7 s at the sad beat.
- Captions: 1 word at a time, bold Poppins, white + thick black outline, pop-in, 37 % from bottom; meme words and the rule's key word (`BIG_PHRASES`) big yellow.
- Faces switch on every beat; STAR face at the payoff, CRY at the low point. Faces above the caption band.

## Style model: TikTok @synelite1 (owner 2026-12-20: copy look, sound, edit, captions, format; stories stay ours)
- Not re-watched this run: vidIQ balance 9 < 30 (renews 2027-01-16), so 0 credits spent. Last watch 2026-12-21 ("name = $1", 61 s): rule + catch by 0:04, montage with a coin ding on each, sad strings + low-passed music at the low point, night discovery, the town copies, coin waterfall + hero on a gold pile (low angle, star eyes), last line flows into "In this town". ~32 shots, 1.85 s average. Young male narrator ~3 words/s. Captions 1-3 words, white + black outline, scale pop. No CTA. Small recurring cast.
- Background (growthcurve, unverified figures): @synelite1 ("HUSS HERO") started on 20 Nov as a follower of the original (@larpniverse, 13 Nov), posted more often (20 vs 8 posts in week 2) with the same formula and passed it in plays (~103M in its first full week); plays dropped within about two weeks. Its posts run just over a minute.
- Taken over so far: rule motif ding, montage, tear/star faces, low-passed sad beat, loop ending, caption style, crowd in frame 1, no CTA, 60-66 s, 1-2 posts a day. Still open: STAR/CRY faces in the atlas.

## Trend status (2026-12-28)
- "Everybody goes out partying except me" (+"Huss!"): **fading, archived by Virlo on Dec 27**: 593.6M views over 1,856 TikToks, 4 creators in the last 7 days (13 the week before), 0-1 new creators a day. The chant lives on in non-story clips ("nobody is locked in except me", New Engen, Dec).
- Template copycats burn out in 2-3 weeks. Our plan: keep the format and add variety and strong stakes. Titles and captions must not lean on "huss".
- Retention guides (aibrify, vendor numbers): 0-3 s loses 30-50 %, 3-10 s another 15-25 %; a visual change every 1.5-2 s; average view under 60 % stalls Shorts reach (ours: 51 %).

## Titles, captions, hashtags, timing
- YouTube title: "In This Town, <Rule>..." + emoji + " #Shorts". Description: 2-line hook, "Animated with AI.", a comment question, 3-5 hashtags (#inthistown #roblox #robloxstory #shorts + 1 topic).
- TikTok caption: "In this town <rule> <emoji>" + a question + #inthistown #roblox #robloxstory #robloxanimation + 1 topic + #AIanimation.
- Post evenings US time / weekend mornings; daily consistency beats bursts.

## Our recurring bits (owner's requests — keep)
- **Milo** (player skin: black jacket, ASAP COACH print, gold chain, braids) and **Noodle** in every episode; **Mayor Hush** at most every other episode.
- Meme cast: Dribble Dan (huss kid), Patryk the bunny, Papa Frita the potato (our designs). `{patryk}` when someone calls or shouts, `{papa_fritas}` at the big happy beat. The clips add ≈10 s, so ≈225-235 words give 62-64 s.

## Owner's standing rules (keep in every episode)
- Voice: the free local **am_puck** (Kokoro, engine/voice.py) only, always with the helium effect (high + fast). No ElevenLabs, no vidIQ voiceover, no paid voice; never change it or remove the helium.
- ≥8 emotion tags per episode; Noodle in every episode with his own deep voice (≥2 `[noodle]` lines, on screen while he talks); exactly one `{helly}` line by Noodle after the most absurd moment (deep slowed "What the helly, bruv?", hard cut, deadpan desaturated close-up).
- Graphics: the upgraded look of 2026-12-21 (engine/cast.py + faces.py + engine.py) in every episode. Milo always in his player skin.
- **All three ORIGINAL meme sounds in every episode** via `{huss}`, `{patryk}`, `{papa_fritas}` lines in narration.txt; the narrator never says these words. Huss after 0:10 (check.py now requires 25 s).
- Story variety every episode (YouTube inauthentic-content policy): new setting, new kind of problem, new ending vs the last 5.
- Own music only (audio.py); never a trending or claimed song.
- **62 s minimum** (TikTok Creator Rewards counts only videos over 1 minute).
- Episode runs spend no vidIQ credits (only this research task has the owner's 15-credit budget per run); never commit mp4s.

## Monetization and upload limits (run log: episodes/NOTES.md)
- YPP: 1,000 subs + 10M Shorts views in 90 days (20M for new applicants from 1 Feb 2027). TikTok Creator Rewards: 10K followers + 100K views in 30 days, videos >1 min. TikTok 2026-12-28: ≈12.8K views total over 37 videos. Far from both.
- vidIQ free plan: 3 YouTube uploads per Pacific day (reset 08:00 UTC), Windsor 1/day as fallback; a 4th episode waits as a vidIQ draft.
- 2026-12-28 (ep38 run): no new numbers read (no free source); thresholds re-checked, unchanged. Far from both.
- 2026-12-28 (ep39 run): no new numbers read (no free source); thresholds re-checked (search), unchanged. Far from both. Ep39 (fall asleep before midnight = pay for every firework; New Year's Eve town square at night, mayor loses to the clock-tower loophole) used 2 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-28.
- 2026-12-28 (ep40 run): no new numbers read (no free source); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep40 (stand up = whoever takes your seat gets your life; open-air movie night on main street, one-off rival Sneaky Sid, Noodle wins, Milo ends stuck as the movie monster) used the last of 3 free vidIQ YouTube uploads for Pacific day 2026-12-28 (next after 2026-12-29 08:00 UTC).
- 2026-12-29 (ep41 run): no new numbers read (no free source); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep41 (finish eating first = pay for everybody; new Pizza Palace set, mayor loses to Milo's hair trick, Milo loses to Noodle) used 1 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-29. Render was slow (~65 min for 58 shots: the pizzeria with 50 diners + 50 chairs + 5 tables in most shots); use fewer rows in close-ups next time.
- 2026-12-29 (ep42 run): no new numbers read (no free source); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep42 (late = pay everybody one dollar; school morning on the main street, school with a face clock tower, one-off rival Tick Tock Tess loses by her own rule, Noodle saves the day, backfire on Milo; huss at 27.7 s) used 2 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-29. Render ≈55 min for 57 shots (2 cores).
- 2026-12-29 (ep43 run): no new numbers read (no free source); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep43 (win = lose everything; new Snow Mountain sled-race set, no villain, no mayor, hero wins by coming last, backfire: 300 driveways to shovel; huss at 25.3 s) used the last of 3 free vidIQ YouTube uploads for Pacific day 2026-12-29 (next after 2026-12-30 08:00 UTC). Render ≈26 min for 65 shots (2 cores).
- 2026-12-30 (ep44 run): no new numbers read (no free source); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep44 (sneeze = your money goes to whoever says bless you; new library set, mayor loses to his own pepper, backfire: Milo wears a clothespin; huss at 26.9 s) used 1 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-30. Render ≈50 min for 57 shots (2 cores).
- 2026-12-30 (ep45 run): no new numbers read (no free source); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep45 (lose a game = the winner takes whatever they want; new arcade set, the claw machine loses to itself, Noodle saves the day, backfire: Milo sleeps in the hamster cage; huss at 25.9 s) used 2 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-30. Render ≈25 min for 61 shots (2 cores).
- 2026-12-30 (ep46 run): no new numbers read (no free source); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep46 (laugh = pay whoever made you laugh one dollar; new theater/talent-show set, mayor loses to Milo's cake slapstick, backfire: Milo pays himself forever; huss at 27.3 s) used the last of 3 free vidIQ YouTube uploads for Pacific day 2026-12-30 (next after 2026-12-31 08:00 UTC). Render ≈55 min for 64 shots (2 cores). Theater note: the stage box (z 5.4-12, top y 1.1) blocks low cameras placed on it; low-angle audience shots need the camera at z < 5.4.
- vidIQ credits 2026-12-28: 9 left, renews 2027-01-16. Research runs skip vidIQ until then unless the balance is ≥30.
