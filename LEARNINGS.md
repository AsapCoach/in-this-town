# What works — living notes for "In this town..." episodes

Every episode run reads this before writing the story. The research task (twice a week) rewrites it from fresh research and our own YouTube stats. Last update: 2026-12-17. Learn patterns only; never copy other creators' stories, characters, lines or audio.

## Top 3 changes for the next episodes
1. **Shorter: aim for 65–72 s, never 90.** Our episodes run 83–92 s. The breakout "In this town" Roblox Shorts this month run 34–56 s, and retention guides put story Shorts at 30–45 s. We keep the 65 s floor (TikTok Creator Rewards), so cut to ≈17–19 narration lines / ≈170 words and drop the weakest jokes.
2. **Rule in the first 2 seconds, as one visual you can see.** The top hit opens on the rule *happening* ("In this town, the rain falls up...") in frame one, with the rule finished by 0:02. No intro, no name, no "hi". Write line 1 so the first shot already shows the weirdness.
3. **Close the loop and ask for comments.** We have 0 comments on every episode. End on a callback to line 1 (the hero's "mistake" becomes what the whole town copies) plus one short question the viewer can answer ("What would YOUR rule be?"), shown as a caption for 1–2 s and in the pinned comment / description. No long "like and subscribe" speech.

## Hook and story shape
- Line 1 = "In this town, <rule>..." — one rule, plainly, done by 0:02. Rules you can see in one shot win (physics flips, things that grow/shrink/sink/float).
- Shape that works now: **rule → everyone copes the "right" way → hero does it the "wrong"/normal way and is laughed at → the rule causes a hidden problem → hero's odd way fixes it → whole town copies him** (underdog payoff). Use it about every other episode; rotate with other shapes (backfire, Noodle saves the day, hero loses) so no two of the last 5 match (monetization rule in PIPELINE).
- Underdog self-insert ("Everybody <does X>... except me") still works; use sometimes, not every time.
- A satisfying visual payoff in the last 10 s (something blooms, lights up, a crowd cheers) rewards finishing the video.
- A Roblox-style "rank tag" gag works: a pop-up label over the hero ("NOOB" → "LEGEND"). Invent our own labels.
- Cliffhanger only when we will actually make Part 2; otherwise prefer the full-circle callback (it loops better).

## Pacing and edit
- New shot every 2–3 s (top hit: ~4–5 cuts per 10 s). Never hold a shot over 4 s.
- One idea per narration line; lines short (≤10 words).
- Music drops out for the big moments; SFX on every physical action (whoosh, splash, pop, level-up chime).

## Captions and voice
- Word-by-word / 2–3-word pop-in captions, bold rounded font, yellow with thick black outline, middle-lower third (we already do this: keep it).
- Narrator: upbeat, youthful storybook voice (our am_puck fits).
- Keep the face above the caption band.

## Our recurring bits (owner's requests — keep)
- **Milo** (orange hoodie, the brand look) and **Noodle** in every episode; **Mayor Hush** at most every other episode.
- **"Papa frita!"** in every episode: one surprise beat where a character shouts it (narrator voice says it, big caption; never the meme audio clip). Same wording every time.
- **Chantable refrain**: one short nonsense sound repeated 3+ times on a rhythm, our own each time (never "huss"), in narration and captions.
- Holiday rules around Christmas and New Year (date-tied rules spike for a day).

## Titles, captions, hashtags, timing
- YouTube title: "In This Town, <Rule>..." + emoji, end with " #Shorts". Our only video without "#Shorts" in the title got 20 views vs ~1,400 for the others (tiny sample, but keep it).
- 3–5 hashtags; always #inthistown #roblox #robloxstory #shorts (+ one topic tag). More is not better.
- Post when possible in the evening for the US audience (≈18:00–23:00 ET, i.e. 00:00–05:00 CET) or weekend mornings; consistency (daily) beats bursts.

## Trend status (2026-12-17)
- The "huss huss huss" wave peaked mid-November and is fading (lip-sync creators/day on TikTok: 0–3 this week). The "In this town" story format itself is still producing breakouts on YouTube Shorts from tiny channels (e.g. a 5.5K-sub channel got 410K views in 4 days with a 56 s rain-falls-up story; a 885-sub channel 25K views with a 34 s one). The format, not the channel size, carries it.
- Copycat accounts that spam the same template burn out within ~2 weeks ("too much salt ruins the dish"). Variety is also our monetization safety.

## Our results (YouTube, lifetime, read 2026-12-17 via Windsor)
| Ep | Title (short) | Length | Views | Likes | Like % | Comments | Avg view % |
|----|---------------|--------|-------|-------|--------|----------|------------|
| 1 | Theme song / kazoo (re-upload XErOy4-5Bbc, no #Shorts) | 1:32 | 20 | 0 | 0 | 0 | n/a |
| 2 | Every lie becomes a balloon | 1:27 | 1,421 | 26 | 1.8 | 0 | n/a |
| 3 | Embarrassed makes you shrink | 1:28 | 1,449 | 24 | 1.7 | 0 | n/a |
| 4 | One yawn puts everyone to sleep | 1:23 | 1,344 | 23 | 1.7 | 0 | n/a |
- All three #Shorts episodes landed at ~1.4K views in their first day: a flat start, no breakout yet. Like rate (1.7–1.8%) is in line with breakout "In this town" Shorts (1–2%), so the content is liked; reach and comments are the gap.
- Average view % / duration is not in YouTube Analytics yet (1–3 day lag). Next run: compare avg view % per episode and check whether shorter episodes hold better.
- Ep1's logged link (q7MT-w_jC-Q) no longer appears on the channel; only the re-upload does.

## Owner's standing rules (keep in every episode)
- Voice: the free local **am_puck** (Kokoro, engine/voice.py) only. No ElevenLabs, no vidIQ voiceover, no paid voice; never change it.
- **"Papa frita!"** running gag in every episode (put it in `BIG_PHRASES` in scenes.py so it gets the big yellow caption; render.py supports this since ep5).
- Story variety every episode (YouTube inauthentic-content policy): new setting, new kind of problem, new ending vs the last 5.
- Own music only (audio.py); never a trending or claimed song.
- **65 s minimum** (TikTok Creator Rewards counts only videos over 1 minute); aim for 65–72 s.
- Everything free: never spend vidIQ credits (TikTok analytics tools cost 5 credits each, so skip them), never commit mp4s.

## Monetization progress
Thresholds (checked 2026-12-17, re-checked in the ep6 run):
- YouTube Partner Program (ads): 1,000 subscribers AND 10M Shorts views in 90 days (or 4,000 watch hours in 12 months). From 1 Feb 2027 new applicants need 1,000 subs AND 20M Shorts views in 90 days (or 8,000 watch hours), and Shorts ad revenue needs ≥10M Shorts views per rolling 90 days. Lower tier (fan funding only): 500 subs, 3 uploads in 90 days, 3M Shorts views in 90 days. Apply: YouTube Studio → Earn (needs AdSense).
- TikTok Creator Rewards: 10,000 followers AND 100,000 views in the last 30 days, original videos over 1 minute, 18+, eligible country. Apply: TikTok app → Creator Rewards.

| Date | YT subs | YT views (lifetime, approx.) | TikTok followers | TikTok views | Notes |
|------|---------|------------------------------|------------------|--------------|-------|
| 2026-12-17 | 13 | ≈4.2K (eps 1–4) | 5 (app) | ≈3.2K total, 563–876 per video; 275 likes (app) | Far from both; Windsor trial only gives 30 days and YT analytics lags 1–3 days |
| 2026-12-17 (ep6 run) | not re-read | not re-read (no free source used this run) | not re-read | not re-read (TikTok analytics cost credits) | Thresholds re-checked: unchanged (YPP doubles to 20M Shorts views / 8K hours for new applicants from 1 Feb 2027). Far from both. |
| 2026-12-17 (ep7 run, 22:30 UTC) | 14 (Windsor) | 5,973 channel lifetime (Windsor); eps 2–4 ≈1.35–1.44K each, ep5 1,166, ep6 152 | not read (no free source) | not read (TikTok analytics cost credits) | Thresholds re-checked: unchanged. YPP: 14/1,000 subs, ≈6K/10M Shorts views. TikTok: far from 10K followers / 100K views. |
| 2026-12-18 (ep8 run, 12:15 UTC) | 15 (Windsor) | 7,521 channel lifetime (Windsor) | not read (no free source) | not read (TikTok analytics cost credits) | Thresholds re-checked (search): unchanged; YPP 20M Shorts views / 8K hours for new applicants from 1 Feb 2027. YPP: 15/1,000 subs, ≈7.5K/10M views. Far from both. |
| 2026-12-18 (ep9 run, 17:20 UTC) | 17 (Windsor) | Windsor 30-day views 1,682 (analytics lag; last lifetime read 7,521) | not read (no free source) | not read (TikTok analytics cost credits) | Thresholds re-checked (search): unchanged; YPP 20M Shorts views / 8K hours for new applicants from 1 Feb 2027. YPP: 17/1,000 subs. Far from both. Windsor trial only reads the last 30 days now. |
| 2026-12-18 (ep10 run, 21:15 UTC) | 17 (Windsor, cache ~4 h) | Windsor 30-day views 1,682 (same cached read as ep9 run; analytics lag) | not read (no free source) | not read (TikTok analytics cost credits) | Thresholds re-checked (search): unchanged; YPP doubles to 20M Shorts views / 8K hours for new applicants from 1 Feb 2027. YPP: 17/1,000 subs. Far from both. |
| 2026-12-19 (ep11 run, ~12:15 UTC) | not re-read (no free source used this run) | not re-read | not read (no free source) | not read (TikTok analytics cost credits) | Thresholds re-checked (search): unchanged; YPP doubles to 20M Shorts views / 8K hours for new applicants from 1 Feb 2027. Last read 17/1,000 subs. Far from both. |
| 2026-12-19 (ep12 run, ~17:10 UTC) | not re-read (Windsor 30-day: +11 subs gained; last lifetime read 17) | Windsor 30-day views 5,934 (analytics lag) | not read (no free source) | not read (TikTok analytics cost credits) | Thresholds re-checked (search): unchanged; YPP doubles to 20M Shorts views / 8K hours for new applicants from 1 Feb 2027. Far from both. |
| 2026-12-19 (ep13 run, ~21:10 UTC) | not re-read (no free source used this run) | not re-read | not read (no free source) | not read (TikTok analytics cost credits) | Thresholds re-checked (search): unchanged; YPP doubles to 20M Shorts views / 8K hours for new applicants from 1 Feb 2027. Last read 17/1,000 subs. Far from both. |

## TikTok data sources (2026-12-17)
- Windsor `tiktok_organic` is only good for checking WHICH videos exist (video_id, video_caption, video_create_datetime, video_share_url). Its views/followers are wrong (it showed 0 everywhere while the app showed 5 followers, 275 likes, 563–876 views per video). Never report Windsor TikTok views/followers as real numbers.
- vidIQ TikTok analytics cost 5 credits: not used. Real numbers come from the owner's app screenshot.
- Ep5 TikTok uploads via vidIQ hung in "TikTok is still processing" and ended in reconciliationRequired three times (2026-12-17); eps 3–4 went through in ~1 min.

## Episode notes
- Ep6 (2026-12-17): 22 lines / 197 words came out at 62.1 s VO → 65.9 s total, right at the floor. That is the minimum: never fewer than ~195 words with am_puck.
- Ep7 (2026-12-17): 23 lines / 216 words → 70.7 s VO, 74.5 s total. Park set + hide-and-seek, no mayor; one-off seeker Granny Pickle; color changes via `person(... stages)` tint helper (whole body incl. skin) and a tintable/rainbow `noodle()` in ep007/scenes.py: reuse them.
- vidIQ free plan: 3 YouTube uploads per day (resets midnight Pacific = 08:00 UTC). Ep7 used the last one of 2026-12-17 (Pacific day); a run before 08:00 UTC the next day must use the Windsor fallback (1/day).
- Ep8 (2026-12-18): 23 lines / 215 words → 72.6 s VO, 76.5 s total. New gym 'picture day' set, `person(o, body, head, ...)` head-swap helper (any CHARS head or 'ham' hamster head), `noodle(..., head='mayor')`, puff cloud, tripod camera, newspaper frame you see the 3D group through — all in ep008/scenes.py. Render ≈27 min (3 chunks). A front wall in a set blocks the usual z≈10 cameras: keep sets open at +z.
- Ep6 framing: close-up cameras must sit 6–7.5 units from the character (camera z = character z + 6.5), not at absolute z≈6–7; the first stills were all far too close.
- Ep9 (2026-12-18): 23 lines / 212 words → 67.4 s VO, 71.2 s total. Milo's street + living room (new sets in ep009/scenes.py: `street()` with roof-lift house and giant presents, `room()` living room with tree, `present()` with ribbon/bow, `bloops()` stepwise growth, `hearts()`, `crane()`, `scissors()`, `cardbox()`, `grum()` = Mister Grumbleton with cap/pink cheeks). Render ≈15 min (2 chunks). Human faces on Noodle (SMUG) show a mustache: use HAM/HAMSHOUT/GRIN/BLUSH for him. Street trees/houses at +z block z≈10 cameras: far row now at z≈17.
- Ep10 (2026-12-18): 24 lines / 204 words → 64.6 s VO, 68.4 s total (just over the floor: keep ≥205 words). New supermarket set in ep010/scenes.py: `store()` (shelf units with product rows, open chest `freezer()`, `checkout()` with belt + register, `fish_counter()`, hanging aisle-'3' 7-seg sign, shopping `cart()`), `kitchen()` with table, `pudding()`, `hand_pos()` (world position of a hand for held props), `poof()` teleport puff, `milo()` with Noodle on his shoulder (scale 0.56) and `nood_pud()`. Render ≈20 min (3 chunks). Portrait frame is narrow: aim cameras at one shelf unit at a time.
- Ep11 (2026-12-19): 24 lines / 227 words → 74.2 s VO, 78.0 s total (a bit over the 72 s target: ~210 words is enough). Snowy Sled Hill set in ep011/scenes.py: `hill()` (ellipsoid hill, snowy pines, cabin; gold/gray tint), `fall()` colored snow / fries / seeds / pencils, `bubble()` thought bubbles with icons (straw, cocoa, bun, seed, test, fries, none), mood `snowman()` (smile/frown, fry-man), `frypile()`, `school()` with red X. Milo's head center is y≈2.24 (not 2.62): aim close-ups at target y≈1.9–2.1 from 8–10 units away so the face sits above the caption. Noodle on Milo's head: y=2.66. Render ≈25 min (3 chunks).
- Ep12 (2026-12-19): 25 lines / 238 words → 73.3 s VO, 77.1 s total (a bit long; ~215 words is enough). New barbershop set in ep012/scenes.py: `shop()` (mirror, counter, back-wall door that swings open, scrolling barber `pole()`, wall `clock()`, waiting bench, `xtree()` Christmas tree, ceiling), red barber `chair()`, `cape()`, `seated()` (root y=0.4, legs -1.45; seated head center y≈2.64), `tower()` growing hair column, `long_hair()` (mayor's flowing hair), `clumps()` falling cut hair, `hair_floor()`, `scissors()` + `snip_op()`, `trim()` barber with scissors in hand, Noodle foam `beard()` + `santa_hat()` via `nood()`, `foam_bowl()`, `foam_blobs()`, `frame3d()` gold photo frame in front of the camera (dist 2.2, w 0.42, h 0.74), `hair_river()`. CHARS 'trim', 'baldmayor' (mayor body + bald head: `person(o, 'mayor', 'baldmayor', ...)`), 'mom'. Render ≈18 min (2 chunks).
- Ep13 (2026-12-19): 23 lines / 222 words → 67.1 s VO, 70.9 s total (on target). Frozen-lake set in ep013/scenes.py: `lake()` (ice disk, pine ring, big `xtree()`, lamps, `stand()` fry snack stand with striped awning + steam, `snowfall()`), `skater()` (person copy with blades, winter `hat`, Lady Twirl `tutu`/tiara, five `pill`ows, Noodle in the hood via `nood=`), `fall_back()`/`fall_side()` domino falls, `ring()` of 12 fallen skaters seen from above (snowflake; camera 19 units up), `flake()` glowing lines, `trophy()` golden skate, `frybox()`/`frypile()`. SMUG face has a mustache: never on female characters. Render ≈15 min (2 chunks).
- Ep6 re-rendered 2026-12-18 (voice.py reproduced words.py exactly) and posted to TikTok via Buffer; render ≈13 min.
