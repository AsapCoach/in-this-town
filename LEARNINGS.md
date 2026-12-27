# What works — living notes for "In this town..." episodes

Every episode run reads this before writing the story. The research task (twice a week) rewrites it. Last update: 2026-12-24. Engine helpers, render notes, monetization history and TikTok data notes: `episodes/NOTES.md` (read it too). Learn patterns only; never copy other creators' stories, characters, lines or audio.

## Next 3 changes (2026-12-24, from our own curves)
1. **Show the rule's CONSEQUENCE in shot 1, by 0.5 s, with the motif SFX.** Ep22-25 still lose 12-21 points between 1 s and 2 s (biggest step of the whole video), and 1 s retention did not move (72 % vs 71 %). Frame 1 shows Milo posing; the first splat / receipt / empty tree only comes in shot 2 at ~1.2 s, and frame 0 only has a soft whoosh. Start mid-action: someone is already being hit by the rule in frame 1 (ep25 would have been: kid gets SPLAT at 0.3 s right behind Milo's big face). Set `FIRST_HIT = 0.3` in scenes.py and fire `motif()` at `Z.FIRST_HIT` in audio.py; `engine/check.py` now checks it (WARN if missing, FAIL if later than 0.6 s or after shot 1).
2. **Make a second version of ep12's idea** ("laughing makes your hair grow"): it is our best video on both platforms (TikTok 1,158 views = 5.8x our median of 198, 47 % still there at 5 s, 23 s average watch; YouTube 83 % average view = best). Same mechanic (an emotion makes a body part grow), new body part + stakes, e.g. "In this town, every time you laugh you get taller... and the shortest kid is banned from the party." Keep the new opening. (Ep9 "presents grow with love", 1,756 views, is the other >3x one but kept viewers worst: 28 % at 5 s, so its reach was luck.)
3. **Cut the dead beat after {huss}.** In ep22 and ep23 the step after the huss clip ("Me?...") costs 3-5 points in one second, where the rest of 10-30 s loses ~0.5/s. Go straight from the last "Huss!" into a moving shot with the hero already doing something (no "Me?" pause line), and keep huss after 0:10.

## Our results (TikTok via Windsor, read 2026-12-24, lifetime; retention = % still watching)
| Ep | Views | Len s | 1 s | 2 s | 5 s | 10 s | 30 s | Full % | Avg watch s |
|----|-------|-------|-----|-----|-----|------|------|--------|-------------|
| Median ep1-21 | 369 | 75 | 71 | 55 | 34 | 25 | 15 | 2.8 | 15.2 |
| **Median ep22-25 (new opening)** | **164** | **65** | **72** | **59** | **39** | **31** | **19** | **8.6** | **17.2** |
| 4 | 1075 | 83 | 70 | 57 | 38 | 27 | 13 | 3.2 | 15.3 |
| 9 | 1756 | 71 | 62 | 43 | 28 | 23 | 15 | 1.9 | 12.1 |
| 12 | 1158 | 77 | 73 | 63 | 47 | 38 | 26 | 3.1 | 23.2 |
| 17 | 410 | 71 | 70 | 56 | 28 | 20 | 11 | 4.9 | 10.9 |
| 18 | 130 | 81 | 76 | 60 | 36 | 29 | 13 | 4.0 | 15.2 |
| 19 | 77 | 68 | 80 | 69 | 46 | 36 | 25 | 9.1 | 19.0 |
| 20 | 369 | 80 | 72 | 57 | 34 | 27 | 18 | 3.8 | 15.1 |
| 21 | 164 | 74 | 71 | 55 | 39 | 33 | 13 | 6.5 | 15.3 |
| 22 | 144 | 63 | 75 | 60 | 40 | 32 | 21 | 12.1 | 17.8 |
| 23 | 82 | 66 | 83 | 62 | 46 | 37 | 19 | 5.5 | 17.6 |
| 24 | 227 | 66 | 69 | 54 | 38 | 30 | 19 | 11.6 | 16.9 |
| 25 | 184 | 65 | 70 | 58 | 37 | 24 | 12 | 5.4 | 11.6 |
- **Verdict on the new opening: slightly better from 2 s on, not yet provable.** +4 points at 2 s, +5 at 5 s, +6 at 10 s, +4 at 30 s, full watches 2.8 % -> 8.6 % (partly just because 65 s is shorter than 75 s). 1 s unchanged. All four new videos have 82-227 views (under ~300 = noise) and are 1-2 days old; ep25 alone is back at the old level. Re-read on the next run.
- Views per video are falling (ep1-12 mostly 600-1,750, ep13+ mostly 80-400) while retention held: TikTok is pushing us less, not losing viewers faster. No new video beat 3x the median (594).
- YouTube (Windsor, analytics only up to ep17 so far, lifetime): ep2-17 mostly 780-1,450 views, ep9 17 and ep1 28 (never pushed). Avg view %: ep12 83, ep10 75, ep7 66, ep8 64; worst ep16 36, ep17 46, ep2 45. Engaged views ≈ 60-65 % of views. 0-6 subs per video.
- Windsor TikTok data: the retention + views fields now match the app (NOTES.md 2026-12-17 said views were 0; that is fixed). Use them.

## THE FIRST 5 SECONDS (measured 2026-12-22, confirmed 2026-12-24)
Old median: 29 % gone after 1 s, 66 % after 5 s, ~3 % finish. The story is fine, almost nobody reaches it.
1. **Frame 1 = big readable face + crowd + hook text + the rule already happening** (see Next 3 #1). No establishing shot, no roofs, no empty snow. Milo (or the victim) >=10 % of frame height, 20-40 townsfolk LIVING the rule behind him (`crowd()` in engine/kit.py), `HOOK = ['SAYING NO', 'IS ILLEGAL']` (max 2 lines, 2-4 words). Better HOOK = the consequence/open loop ("LOSE IT ALL"), not only the rule. Rule fully spoken by 3 s; shots 2 and 3 within the first 4 s; line 2 = personal consequence.
2. **No meme clip before 0:10** (huss at 0:03 cost viewers). All three stay in every episode (owner), later and inside the story.
3. **62-66 s, no end card, real loop.** Last line flows into line 1, last shot = first shot.
4. **1.2-1.5 s per shot, no dead air.** render.py adds a snap zoom on every cut.
5. **Rules with stakes beat cute physics** (forbidden / costs money / splits the town / someone takes your stuff).
6. **`EP=... python3 engine/check.py` must say PASS before rendering.** Model episode: **ep022** (scenes + audio + kit.py).

## Luck or system? (2026-12-22, vidIQ; still valid)
- @synelite1: three hits of 14-27M posted on ONE day (Nov 20) = timing; normal posts 0.1-1.8M = system + big account.
- rofusion: same look, topic switch to rule/conflict stories took most posts from 10-75K to >380K.
- The Town Says (3.1K subs): two outliers are the SAME idea twice -> when ours beats 3x median, make a second version with a new object (now: ep12, see Next 3 #2).
- Viewer comments: "use the other voice", one hates the memes. Owner decides; never change voice or memes on your own.

## Hook and story shape
- Line 1 = "In this town, <rule>." done by ~2 s; line 2 = the catch. Montage of townsfolk living the rule (~1 s each, motif SFX each time), hero is the exception, turning point, town copies, hero on top or back alone.
- "...except me" about every other episode. Rotate shapes so no two of the last 5 match (backfire, Noodle saves the day, hero loses, one-off rival, mayor wins).
- Satisfying visual payoff in the last 10 s (a pile, a cheering crowd, the town copying the hero).

## Pacing, sound, captions, faces
- Camera: push-ins on reveals, low angle on winner/villain, overhead for crowds, `shake=0.05*pulse(...)` on every impact.
- Narration ≈3 words/s (am_puck at 1.0); no dead air.
- Rule motif SFX (`motif()` in audio.py) on every example and the payoff, 6-10 times, the FIRST one at `FIRST_HIT` (≤0.5 s).
- Sad slide at the low point, `scratch()`+`thud()` on any NO moment, `cheer()` at the win. Music 120-128 BPM pizzicato/synth-pop; low-pass (not stop) it 4-7 s at the sad beat.
- Captions: 1 word at a time, bold Poppins, white + thick black outline, pop-in, 37 % from bottom; meme words and the rule's key word (`BIG_PHRASES`) big yellow.
- Faces switch on every beat; STAR face at the payoff, CRY at the low point (still to add in engine/faces.py: atlas 4x5, fix the UV row count). Faces above the caption band.

## Style model: TikTok @synelite1 (owner 2026-12-20: copy look, sound, edit, captions, format; stories stay ours)
- Not re-watched this run (vidIQ balance 17 < 30). Last read 2026-12-21: pinned hits 27.2M / 18.0M / 14.3M from Nov 20; newer posts 0.2-1.6M ("name = $1" 1.6M, "clapping is illegal" 1.5M). Length 60-66 s, 1-2 posts a day.
- Watched "name = $1" (61 s): rule + catch by 0:04, montage with a coin ding on each, hero nobody names (tear face, sad strings, low-passed music), night discovery, town copies, coin waterfall + hero on a gold pile (low angle, star eyes), last line flows into "In this town". ~32 shots, 1.85 s avg. Young male narrator ~3 words/s. Captions 1-3 words, white + black outline, scale pop, names in caps. No on-screen CTA. Small recurring cast across episodes (like our Dan/Patryk/Papa Frita).
- Taken over so far: rule motif ding, montage, tear/star faces, low-passed sad beat, loop ending, caption style, crowd in frame 1, no CTA, 60-66 s, caption format. Not yet: STAR/CRY faces in the atlas.
- Classic blocky R6 avatars, faces switch per beat, crowd chants, music switches style when people party.

## Trend status (2026-12-24, Virlo)
- "In this town" Roblox story: fresh trend first seen Dec 14 (260 videos, 61 creators in 7 days, top 129K), daily new creators peaked Dec 18 and were 0 on Dec 21-23. Many creators use the song "One More Time": we do NOT (own music rule).
- "Everybody goes out partying except me" (+"Huss!") still peaking (557M views), "The monster dances first" fading (-94 %).
- Roblox storytelling overall "Steady"; top hook pattern: impossible rule + dilemma/conflict in the first 5 s ("...the day before you die, your shadow disappears" 7.8M). Retention guides: land the stopping element in 2 s, show the result first and the cause after, change something every 3-5 s, 3-s hold target >65 % (ours: ~50 %).
- Copycat template spam burns out in ~2 weeks: variety is also our monetization safety.

## Titles, captions, hashtags, timing
- YouTube title: "In This Town, <Rule>..." + emoji + " #Shorts". Description: 2-line hook, "Animated with AI.", a comment question, 3-5 hashtags (#inthistown #roblox #robloxstory #shorts + 1 topic).
- TikTok caption: "In this town <rule> <emoji>" + a question + #inthistown #roblox #robloxstory #robloxanimation + 1 topic + #AIanimation.
- Post evenings US time / weekend mornings; daily consistency beats bursts.

## Our recurring bits (owner's requests — keep)
- **Milo** (player skin: black jacket, ASAP COACH print, gold chain, braids) and **Noodle** in every episode; **Mayor Hush** at most every other episode.
- Meme cast: Dribble Dan (huss kid), Patryk the bunny, Papa Frita the potato (our designs). `{patryk}` when someone calls/shouts, `{papa_fritas}` at the big happy beat (clip ≤3 s, once; log any claim/mute and tell the owner). The clips add ≈10 s, so ≈225-235 words give 62-64 s.
- Holiday rules around Christmas/New Year.

## Owner's standing rules (keep in every episode)
- Voice: the free local **am_puck** (Kokoro, engine/voice.py) only, always with the helium effect (high + fast). No ElevenLabs, no vidIQ voiceover, no paid voice; never change it or remove the helium.
- ≥8 emotion tags per episode; Noodle in every episode with his own deep voice (≥2 `[noodle]` lines, on screen while he talks); exactly one `{helly}` line by Noodle after the most absurd moment (deep slowed "What the helly, bruv?", hard cut, deadpan desaturated close-up).
- Graphics: the upgraded look of 2026-12-21 (engine/cast.py + faces.py + engine.py) in every episode.
- Milo always in his player skin; never the old orange hoodie.
- **All three ORIGINAL meme sounds in every episode** via `{huss}`, `{patryk}`, `{papa_fritas}` lines in narration.txt; the narrator never says these words.
- Story variety every episode (YouTube inauthentic-content policy): new setting, new kind of problem, new ending vs the last 5.
- Own music only (audio.py); never a trending or claimed song.
- **62 s minimum** (TikTok Creator Rewards counts only videos over 1 minute).
- Episode runs spend no vidIQ credits (only this research task has the owner's 15-credit budget per run); never commit mp4s.

## Monetization (history in episodes/NOTES.md)
- YPP: 1,000 subs + 10M Shorts views in 90 days (20M for new applicants from 1 Feb 2027). TikTok Creator Rewards: 10K followers + 100K views in 30 days, videos >1 min. Last read 28/1,000 YouTube subs (2026-12-21); TikTok 2026-12-24: ≈10.6K views total over 25 videos. Far from both.
- 2026-12-24 (ep26 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep26 = the second version of ep12's idea (Next 3 #2) with FIRST_HIT in shot 1 and no pause line after huss (Next 3 #1 and #3): compare its curve on the next research run.
- 2026-12-24 (ep27 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep27 (complain = it disappears) used the last free vidIQ YouTube upload of Pacific day 2026-12-24: the next run before 2026-12-25 08:00 UTC must use Windsor (1/day) or wait as a vidIQ draft.
- 2026-12-24 (ep28 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep28 (yawn = swap houses) went to YouTube via the Windsor fallback (vidIQ 3/3 used): Pacific day 2026-12-24 has no YouTube slot left; the next run before 2026-12-25 08:00 UTC must wait as a vidIQ draft.
- 2026-12-25 (ep29 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep29 (smallest snowman shovels the whole town; one-off judge Pip, Noodle saves the day, no mayor) used 1 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-25.
- 2026-12-25 (ep30 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep30 (whatever you put down, anybody can take; new park set, mayor loses by his own rule, Noodle takes the sack) used 2 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-25.
- 2026-12-25 (ep31 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep31 (say thank you = all your presents go to that person; town square under a giant tree, no villain, no mayor, Grandma saves the day, backfire ending) used the last of 3 free vidIQ YouTube uploads for Pacific day 2026-12-25: the next run before 2026-12-26 08:00 UTC must use Windsor (1/day) or wait as a vidIQ draft.
- 2026-12-26 (ep32 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep32 (tell a lie = your pants fall down; election on the main street, new stage set, mayor loses by lying, Milo wins then loses, the bunny becomes mayor) used 1 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-26.
- 2026-12-26 (ep33 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep33 (cheat = you get stuck inside the game; new town-hall game-night set, one-off rival Lucky Lou, no mayor, Milo wins then becomes the king of clubs, Noodle keeps the trophy) used 2 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-26.
- 2026-12-26 (ep34 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep34 (eat the last cookie = wash every dish; new kitchen set, mayor wins, hero loses) used the last of 3 free vidIQ YouTube uploads for Pacific day 2026-12-26: the next run before 2026-12-27 08:00 UTC must use Windsor (1/day) or wait as a vidIQ draft.
- 2026-12-27 (ep35 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep35 (every step costs one coin; snowy main street, one-off rival Penny Pockets + giant piggy bank, Noodle saves the day in his hamster ball, no mayor) used 1 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-27.
- 2026-12-27 (ep36 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep36 (fall asleep in class = they draw on your face; new classroom set, mayor loses by his own rule, Noodle's idea, hero stays a unicorn) used 2 of 3 free vidIQ YouTube uploads for Pacific day 2026-12-27.
- 2026-12-27 (ep37 run): no new numbers read (no free source this run); thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). Far from both. Ep37 (cut in line = back of every line forever; supermarket line on the main street, line around the world, no villain, no mayor, Grandma wins) used the last of 3 free vidIQ YouTube uploads for Pacific day 2026-12-27: the next run before 2026-12-28 08:00 UTC must use Windsor (1/day) or wait as a vidIQ draft.
- vidIQ free plan: 3 YouTube uploads per Pacific day (reset 08:00 UTC), Windsor 1/day as fallback; a 4th episode waits as a vidIQ draft.
- vidIQ credits 2026-12-24: 17 left, renews 2027-01-16. Research runs skip vidIQ until then unless the balance is ≥30.
