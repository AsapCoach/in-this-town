# What works — living notes for "In this town..." episodes

Every episode run reads this before writing the story. The research task (twice a week) rewrites it. Last update: 2026-12-31. Engine helpers, render notes, monetization history and TikTok data notes: `episodes/NOTES.md` (read it too). Learn patterns only; never copy other creators' stories, characters, lines or audio.

## Next 3 changes (2026-12-31, from our own curves)
1. **Break the roll-call template.** Every episode since ep26 runs lines 3-6 the same way: "Grandma ... Now ...", "The baker ...", "The mailman ...", "So nobody ... Ever." (even the emotion tags repeat: excited, confused, angry, sad). ep38-46 lose more in exactly that stretch than ep26-37: 3 s → 10 s median 45 → 28 % (-17) vs 48.5 → 34 % (-14.5); second 3 → 4 alone -7 vs -3.5. Viewers who saw one episode know the next 7 seconds, and YouTube's inauthentic-content policy names "templated storylines". New rule: townsfolk who fit the SETTING (arcade: the ticket lady, the kid with 1,000 tokens; theater: the usher, the tuba player), max 1 stock person (Grandma/baker/mailman/Dan...) shared with any of the last 3 episodes, no "So nobody ... Ever." line twice in a row, and every other episode skip the roll call: line 2 drops straight into the story ("Today I broke it."). **`engine/check.py` now FAILs** a roll call that shares 2+ stock townsfolk with any of the last 3 episodes, or a repeated "nobody ... ever" line (ep46 and ep29 would both have failed).
2. **Keep `{huss}` at 25 s+ (it worked), drop the flash-forward.** With huss inside the story the 10 → 20 s stretch went from -15.5 points (ep26-37) to -8 (ep38-46), and 20 s is 20 % vs 18.5 %. Huss still costs ~21 % of the viewers left in its 5 s window (was 27.5 %), so give it a big visual (the ball catches fire, the floor shakes) on the same frame. The one flash-forward test (ep38, 144 views) was not better at 1-5 s (68 / 50 / 35 %): stay with FIRST_HIT on a kid in shot 1.
3. **Tighten the last 10 s.** Full watches fell from 7.2 % (ep22-37) to 4.5 % (ep38-46). `{papa_fritas}` at ~57 s loses 38 % of the viewers still there in 5 s (worst relative drop in the video), then come Noodle's line and the "because..." loop. Put papa_fritas on the big happy beat at ~48-52 s, and make 55 s → end ONE fast beat: the backfire image + Noodle's 3-word line + the loop line, ≤ 6 s, no new setup.

## Our results (TikTok via Windsor, read 2026-12-31, lifetime; % still watching; ep1-4 outside the 14-day window)
| Group | Videos | Views (median / total) | Len s | 1 s | 2 s | 5 s | 10 s | 20 s | 30 s | End (full %) | Avg watch s |
|----|----|----|----|----|----|----|----|----|----|----|----|
| ep5-21 (old opening) | 16 | 167 / 6,669 | 74 | 71 | 56 | 33.5 | 24.5 | 18.5 | 13.5 | 2.7 | 12.4 |
| ep22-37 (new opening, huss 11-15 s) | 16 | 198 / 2,918 | 65.5 | 71.5 | 56.5 | 41 | 34 | 18.5 | 16 | 7.2 | 15.4 |
| ep38-46 (huss 25-31 s, ep38 flash-forward) | 9 | 133 / 1,296 | 66 | 69 | 54 | 35 | 28 | 20 | 16 | 4.5 | 13.8 |
| View-weighted ep5-21 / ep22-37 / ep38-46 | | | | 67.5 / 72 / 70 | 52 / 57 / 54 | 34 / 40 / 36 | 27 / 31.5 / 28.5 | 20.5 / 20 / 20.5 | 17 / 16 / 16 | 2.7 / 7.4 / 5.4 | |
| ep38 (flash-forward) | | 144 | 66 | 68 | 50 | 35 | 28 | | 17 | 4.5 | 13.8 |
| ep39 / 41 / 44 (best of the new) | | 133 / 119 / 231 | 66 | 69-70 | 54-56 | 39-42 | 32-34 | | 17-19 | 4.4-7.8 | 15.5-17.3 |
| ep40 / 43 (weakest) | | 72 / 89 | 66 | 68-69 | 46-52 | 24-28 | 18-19 | | 10-11 | 1.8-4.4 | 9.7-11.2 |
| ep37 (now 353 views; 5 s was 51 % at 130 views) | | 353 | 65 | 76 | 59 | 33 | 25 | | 12 | 4.4 | 12.3 |
- **Verdict (honest):** the new opening of 2026-12-22 still beats ep5-21 at 5 s (+7.5 points, 16 videos), at 10 s (+9.5) and in full watches (2.7 → 7.2 %). ep38-46 gave back most of the 5-10 s gain (35 / 28 %) but kept 20-30 s level. Every one of ep38-46 is under 300 views and 0-3 days old (curves shift as views come in: ep37 fell from 51 % to 33 % at 5 s), so single videos are noise; the direction (8 of 9 below ep26-37's 5 s median) is a lead.
- Where viewers leave (median ep38-46): 1 → 2 s -15, 2 → 3 s -9, **3 → 4 s -7 (start of the roll call)**, huss window ~-4, helly -3 (25 % of those left), patryk -2, **papa_fritas ~57 s -3 of 8 (38 %)**.
- No video beat 3x our TikTok median (165 views → 495). Best new ones: ep37 (TikTok 353; YouTube 1,056 / 63 %), ep36 (YouTube 945 / 72 %, 20 likes), ep29 (YouTube 598 / 70 %). No second version required by the 3x rule; if one is wanted, ep37 (cut in line) has the best numbers on both platforms.
- **YouTube** (Windsor, last 14 days, analytics up to ep40): median avg view % ep1-21 49 / ep22-37 56 / ep38-40 51; median views 583 / 906 / 370 (ep38-40 only 1-3 days of data); subs 21 / 30 / 1. Best ever avg view %: ep28 90 % (219 views), ep12 83 %, ep10 75 %, ep36 72 %, ep29 70 %.

## THE FIRST 5 SECONDS (measured 2026-12-22, re-checked 2026-12-31: still 33.5 → 35-41 % at 5 s vs the old opening)
1. **Frame 1 = big readable face + crowd + hook text + the rule already happening** (FIRST_HIT ≤ 0.5 s with the motif SFX). No establishing shot, no flash-forward. Hero or victim ≥10 % of frame height, 20-40 townsfolk living the rule (`crowd()` in engine/kit.py), `HOOK` = 2 lines of 2-4 words, ideally the consequence ("LOSE IT ALL"). Rule fully spoken by 3 s; shots 2 and 3 within the first 4 s.
2. **Second 3-10 must be new every episode** (Next 3 #1): no fixed roll call.
3. **No meme clip before 25 s** (huss at 0:03 cost viewers in ep14-21; at 11-15 s it cost 27.5 % of those left in ep22-37; at 25 s+ 21 %).
4. **62-66 s, no end card, real loop.** Last line flows into line 1, last shot = first shot.
5. **1.0-1.4 s per shot, no dead air.** render.py adds a snap zoom on every cut.
6. **Rules with stakes beat cute physics** (costs money, lose your place or home, someone takes your stuff).
7. **`EP=... python3 engine/check.py` must say PASS before rendering.** Model episode for opening and pacing: ep037 (huss later, new roll call).

## Hook and story shape
- Top "In this town" videos: one rule, a few scenes, a twist (playinthistown, 2 Dec). Biggest Shorts are often stranger/spooky rules ("The Knocker Copies Your Voice" 31.4M, "you are a chess piece" 22.5M, "your report card decides how big your house is" 20.8M). Virlo (3 Dec): conflict or betrayal inside the first 5 s. Keep the shape (rule → a few examples → "but me" → trigger → escalation → town watches → flip), but the examples change every time.
- Line 1 = "In this town, <rule>." done by ~2 s; line 2 = the catch. Montage ~1 s per person with the motif SFX each, the hero is the exception, turning point, the town copies, the hero on top or back alone.
- Rotate shapes so no two of the last 5 match (backfire, Noodle saves the day, hero loses, one-off rival, mayor wins). Satisfying visual payoff in the last 10 s.

## Pacing, sound, captions, faces
- Camera: push-ins on reveals, low angle on the winner or villain, overhead for crowds, `shake=0.05*pulse(...)` on every impact.
- Narration ≈3 words/s, the narrator never stops (no gaps over 0.3 s).
- Rule motif SFX (`motif()` in audio.py) 6-10 times, the first at `FIRST_HIT`. `scratch()`+`thud()` on any NO moment, `cheer()` at the win. Music 120-128 BPM pizzicato/synth-pop; low-pass it 4-7 s at the sad beat.
- Captions: 1 word at a time, bold Poppins, white + thick black outline, pop-in, 37 % from bottom; meme words and the rule's key word (`BIG_PHRASES`) big yellow.
- Faces switch on every beat; STAR face at the payoff, CRY at the low point. Faces above the caption band.

## Style model: TikTok @synelite1 (owner 2026-12-20: copy look, sound, edit, captions, format; stories stay ours)
- Not re-watched this run: vidIQ balance 9 < 30 (renews 2027-01-16), so 0 credits spent; web search finds nothing new on the account. Last watch 2026-12-21 ("name = $1", 61 s): rule + catch by 0:04, montage with a coin ding on each, sad strings + low-passed music at the low point, night discovery, the town copies, coin waterfall + hero on a gold pile (low angle, star eyes), last line flows into "In this town". ~32 shots, 1.85 s average. Young male narrator ~3 words/s. Captions 1-3 words, white + black outline, scale pop. No CTA. Small recurring cast.
- Background (growthcurve, unverified): started 20 Nov as a follower of the original (@larpniverse, 13 Nov), posted more often with the same formula, passed it in plays (~103M in its first full week), then plays dropped within about two weeks: the template wore out. Lesson for us: copy the craft, not one fixed script.
- Taken over so far: rule motif ding, montage, tear/star faces, low-passed sad beat, loop ending, caption style, crowd in frame 1, no CTA, 60-66 s, 1-2 posts a day. Still open: STAR/CRY faces in the atlas; next paid watch (when balance ≥30) should check how they vary the montage between videos.

## Trend status (2026-12-31)
- "Everybody goes out partying except me" (+"Huss!"): **fading** (Virlo, 28 Dec): 594.2M views over 1,859 TikToks, 5 creators in the last 7 days (14 the week before), 0-2 new creators a day; "late, only worth it if it fits you really well". The broader "In this town/world" story theme is "steady" (Virlo Roblox storytelling, 82 of 2.6K analysed videos; breakout creators @blockotown, @neyroblox23). The chant lives on in non-story clips ("nobody is locked in except me", New Engen, Dec).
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
- **All three ORIGINAL meme sounds in every episode** via `{huss}`, `{patryk}`, `{papa_fritas}` lines in narration.txt; the narrator never says these words. Huss after 0:10 (check.py requires 25 s).
- Story variety every episode (YouTube inauthentic-content policy): new setting, new kind of problem, new ending vs the last 5.
- Own music only (audio.py); never a trending or claimed song.
- **62 s minimum** (TikTok Creator Rewards counts only videos over 1 minute).
- Episode runs spend no vidIQ credits (only this research task has the owner's 15-credit budget per run); never commit mp4s.

## Monetization and upload limits (run log: episodes/NOTES.md)
- YPP: 1,000 subs + 10M Shorts views in 90 days (20M for new applicants from 1 Feb 2027). TikTok Creator Rewards: 10K followers + 100K views in 30 days, videos >1 min. TikTok 2026-12-31: ≈10.9K views over ep5-46 (Windsor). Far from both.
- vidIQ free plan: 3 YouTube uploads per Pacific day (reset 08:00 UTC), Windsor 1/day as fallback; a 4th episode waits as a vidIQ draft.
- 2026-12-31 (ep47 run): thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). No new numbers read this run (last: TikTok ≈10.9K views total over ep5-46). Far from both.
- 2026-12-31 (ep48 run): thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). No new numbers read (no free source this run; last: TikTok ≈10.9K views over ep5-46). Far from both.
- 2026-12-31 (ep49 run): thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). No new numbers read (no free source this run; last: TikTok ≈10.9K views over ep5-46). Far from both.
- 2027-01-01 (ep50 run): thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). No new numbers read (no free source this run; last: TikTok ≈10.9K views over ep5-46). Far from both.
- 2027-01-01 (ep51 run): thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). No new numbers read (no free source this run; last: TikTok ≈10.9K views over ep5-46). Far from both.
- 2027-01-01 (ep52 run): thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). No new numbers read (no free source this run; last: TikTok ≈10.9K views over ep5-46). Far from both. vidIQ's 3 free YouTube uploads for Pacific day 2027-01-01 are used up (next after 2027-01-02 08:00 UTC; Windsor 1/day as fallback).
- 2027-01-02 (ep53 run): thresholds re-checked (search), unchanged (YPP 1K subs + 10M Shorts views/90 days, 20M for new applicants from 1 Feb 2027; TikTok 10K followers + 100K views/30 days, videos >1 min). No new numbers read (no free source this run; last: TikTok ≈10.9K views over ep5-46). Far from both. Ep53 used 1 of 3 free vidIQ YouTube uploads for Pacific day 2027-01-02.
- vidIQ credits 2026-12-31: 9 left, renews 2027-01-16. Research runs skip paid vidIQ calls until the balance is ≥30. Per-run episode notes now go to episodes/NOTES.md, not here.
