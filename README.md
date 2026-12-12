# Forge PWA: publish on GitHub Pages

1. Create a GitHub repo and upload everything in this folder to its root (`index.html`, `sw.js`, `manifest.webmanifest`, the three icons, and the `fonts/` folder).
2. In Repo Settings > Pages, choose Deploy from branch > `main` > `/ (root)`. Wait for the site to publish.
3. Open the published URL on your phone. Android Chrome: menu > Install app. iPhone Safari: Share > Add to Home Screen.

## Food and session editing (v76)

- Fuel > Log any food: search 90 Indian raw foods and 51 cooked dishes, estimate a dish you do not know (pick the closest dish, how it was cooked and the portion; you get a range), or build a custom meal from raw or cooked ingredients and save it for good. Protein, carbs and fat show for the day.
- After a finished session the bar offers Edit session instead of Train again; swipe the bar away to dismiss it. Today keeps an Edit today's session row to add or delete logged sets and exercises.
- Food values are Indian food-table figures entered from memory, not each re-read against the IFCT PDF; see the v76 changelog in index.html.

## Data and offline use

- Training data is stored in browser storage for this exact site URL. Keep using the same URL and create backups in Progress > Data before replacing the site or changing its address.
- Progress photos stay in separate on-device storage and are not included in the text backup.
- Once the app has loaded online and the service worker has installed, the app shell and icons are cached for offline use. A first visit still needs a connection.
- Forge Coach is available from a floating button on Today, Week, and Progress. It proactively surfaces training guidance from your logged sessions, set effort, readiness, skipped days, lift trends, and measurements. It uses on-device rules; it is not a question-and-answer bot or an external AI service.
- Load suggestions use recent comparable sessions, wait for repeatable evidence before increasing or reducing weight, and show how confident the rule is. A lighter week is suggested only when declining performance lines up with other recovery signals.
- During and between sessions, Forge uses logged reps in reserve to shape targets: it avoids adding reps after a failure set, can lower the next set load or rep target, and can add one rep after a clearly easy set. After a long break it restarts near the bottom of the range. A chosen low-energy day or active recovery week suppresses otherwise-earned load increases for that day.
- The weekly volume view shows both logged effective sets and the full plan’s totals against Forge’s starting bands. Those bands are heuristics, not individualized medical or coaching targets.
- Today and Week let you swap a planned movement for a same-muscle exercise in its movement family. Choices are saved by day; each movement keeps its own load history.
- Choose an approximate 25, 45, 60, or 75-minute session. Forge selects from that day’s plan, prioritizing muscle groups with the largest remaining volume gaps. Short sessions count as partial sessions.
- Progress includes recent set-by-set exercise history and Forge’s current load suggestion. The half-kneeling glute hold is logged in seconds. Each exercise demo shows its working muscles (red) and a green body-alignment guide. Exercise instructions include a common form error and a direct correction.
- Coach connects a persistent same-lift stall to a relevant form cue, while explicitly treating it as something to check rather than claiming logs reveal technique.
- Exercise substitutions are included in data backups. Invalid or duplicate substitutions are rejected during restore, and imported sessions are sorted by date.
- The research library now cites the published Pelland 2026 meta-regression and the 2026 ACSM position stand. Forge’s displayed volume bands remain starting heuristics.

## Design (v17)

- Today leads with the session and a single Start button; optional check-ins (calibration, readiness, weekly measurements, posture notes) sit below under "Check-ins".
- Coach opens from the sparkle button in each page header as a bottom sheet.
- Geist and Newsreader are bundled in `fonts/` and cached by the service worker, so typography is identical offline.
- v25 atlas: muscles are drawn by head with their tendons and attachments (3 quad heads + patellar tendon, 2 hamstring heads, glute max and med, both gastrocnemius heads + soleus + Achilles, biceps long/short head + brachialis, 3 triceps parts, 3 deltoid heads, upper/mid/lower trap, lats, teres major, infraspinatus, pec upper/lower, serratus, obliques, rectus abdominis). Primary movers are red; secondary movers are amber.
- v26 refinement: anatomical feet (heel, arch, toes, ankle bone) and hands (palm, curled fingers, thumb, finger lines) in side and front/back views; hair, ears, brow and neck muscle on the head.
- v27 exercise-motion audit: all 32 demos were checked against their technique. Fixed: Prone Y raise (now lying face-down, arms lifting off the floor), Half-kneeling glute squeeze (tuck, then forward shift, hands on hips), Band pull-apart, Face pull and Reverse fly (straight arms, with arm foreshortening when they point toward or away from the viewer), Wall push-up plus (blade protraction at the top).
- v28 smoothness and timing: the demo now draws the ghosts and path once and only updates the moving parts in place (about 42 KB of markup per frame instead of 124 KB, with no DOM rebuild), and it drops to 30 fps automatically on slow phones instead of stuttering. Every exercise has its own tempo taken from its method cues (for example a 2 s lowering on bench, 3 s lowering on preacher curl and reverse crunch, 1 s pause at the top of leg extension, 2 s hold at the top of the glute bridge and prone Y). Joint timing is natural in the Romanian deadlift (hips lead, torso follows) and the lateral raise (elbows lead, hands follow).
- v29 multi-angle camera: exercises that one view cannot explain now have a second angle, with an Orbit mode that swings between them every two reps (or tap Orbit, Side, Back, Top to pick one). Prone Y raise: side plus top-down (shows the Y spread). Band pull-apart, face pull, reverse fly, wall slide: front or back plus side (shows straight arms and hand height). Chest-supported row: now on an incline pad, plus a back view (elbow flare and blade squeeze). Wall push-up plus: side plus back view (blade protraction).
- Presentation only: training, progression, volume, readiness, Coach rules, backups and storage are unchanged from v16.

## Form guide and logo (v18)

- Every exercise demo now has three views: **Movement** (the original animation), **Right position** (a numbered posture guide with a green alignment line), and **Mistakes** (animated red-versus-green comparisons of the common errors, with a short fix for each).
- All 33 exercises are covered, most with two mistakes. Each mistake is shown from the exercise's own camera angle, so frontal-plane faults such as knee cave are replaced by errors that view can show.
- The figures are stylised procedural animations drawn in the app, not photographs or GIFs, so they work offline and need no extra files.
- New app icon: an anvil built from stacked weight plates, with a glowing heat seam under the face, with a maskable variant that survives circular and rounded launcher masks.
- The guide data lives in the `GV` table inside `index.html`. Presentation only: no training, progression or storage logic changed.

## Motion engine v2 + anatomy figure (v30)

- The mannequin is replaced by an anatomical figure: real muscle shapes with fibre lines (pecs, abs, obliques, lats, traps, erectors, deltoids, biceps, triceps, forearms, glutes, quads, hamstrings, calves) attached to the skeleton and deforming with every pose. Side view and front/back views both use it.
- The working muscles for each exercise light up red on their actual shapes and pulse gently; every other muscle stays grey.
- Movement runs on an eased timeline (lift, hold, slower return, settle, light breathing), with faint ghosts of both ends of the range, a dashed path trace with a live dot, and the cue captions cycling per rep.
- The alignment line is a thin curved spine ribbon that blends green to red; in Mistakes a ghost of the correct position sits behind the faulty one.
- v24 clean-up: each muscle has soft volume shading, fibre lines are fewer and fainter, outlines are thinner, and ghosts are flat silhouettes so they no longer add clutter.
- v25 atlas: muscles are drawn by head with their tendons and attachments (3 quad heads + patellar tendon, 2 hamstring heads, glute max and med, both gastrocnemius heads + soleus + Achilles, biceps long/short head + brachialis, 3 triceps parts, 3 deltoid heads, upper/mid/lower trap, lats, teres major, infraspinatus, pec upper/lower, serratus, obliques, rectus abdominis). Primary movers are red; secondary movers are amber.
- v26 refinement: anatomical feet (heel, arch, toes, ankle bone) and hands (palm, curled fingers, thumb, finger lines) in side and front/back views; hair, ears, brow and neck muscle on the head.
- v27 exercise-motion audit: all 32 demos were checked against their technique. Fixed: Prone Y raise (now lying face-down, arms lifting off the floor), Half-kneeling glute squeeze (tuck, then forward shift, hands on hips), Band pull-apart, Face pull and Reverse fly (straight arms, with arm foreshortening when they point toward or away from the viewer), Wall push-up plus (blade protraction at the top).
- v28 smoothness and timing: the demo now draws the ghosts and path once and only updates the moving parts in place (about 42 KB of markup per frame instead of 124 KB, with no DOM rebuild), and it drops to 30 fps automatically on slow phones instead of stuttering. Every exercise has its own tempo taken from its method cues (for example a 2 s lowering on bench, 3 s lowering on preacher curl and reverse crunch, 1 s pause at the top of leg extension, 2 s hold at the top of the glute bridge and prone Y). Joint timing is natural in the Romanian deadlift (hips lead, torso follows) and the lateral raise (elbows lead, hands follow).
- v29 multi-angle camera: exercises that one view cannot explain now have a second angle, with an Orbit mode that swings between them every two reps (or tap Orbit, Side, Back, Top to pick one). Prone Y raise: side plus top-down (shows the Y spread). Band pull-apart, face pull, reverse fly, wall slide: front or back plus side (shows straight arms and hand height). Chest-supported row: now on an incline pad, plus a back view (elbow flare and blade squeeze). Wall push-up plus: side plus back view (blade protraction).
- Presentation only: training, progression, volume, readiness, Coach, backups and storage are unchanged.

## Handover (v33)

- The in-code handover now also holds everything from the original external handover (owner context, programme, logic rules, research log including the v31 and v32 sources, how the build was tested). No behaviour change.

## Daily walk (v32)

- Today shows a daily step target and an optional treadmill block once you have logged steps on at least 5 of the last 14 days; Progress > Body shows energy estimates for three treadmill settings. The target is your own average plus 1,500 steps, capped at 10,000, and is held when recovery signals are on. The treadmill block keeps the incline modest around leg days. No trial has shown an ideal treadmill speed or incline for recomposition, so these are judgement defaults with energy estimates from two published equations, and Forge never changes calories from steps alone. Nothing new is saved.

## Training intelligence (v31)

- Week replanning now uses one planner: missed sessions, volume deficits against Forge's bands, readiness, the minutes you have each day (chips on Week), exercise priority and fatigue. Fatigue check separates local muscle fatigue from body-wide fatigue; a local trim happens only at Moderate confidence and can be undone with Keep full volume. A Recomposition card reads weight and waist trends with steps, training and your optional calorie target, and suggests a small calorie change only after several gates pass. Every recommendation has a Why link showing the reasoning, the data, the confidence and what would change it. All on-device; thresholds are Forge judgement and are not validated on real data yet.

## Treadmill and Forge Score (v34)

- Progress > Cardio logs treadmill sessions as segments of speed and incline, live (with a timer) or after the fact, and shows a weekly minutes target, a plan, trends and your sessions. The target (about 90 to 120 minutes a week in 3 to 5 sessions, on non-leg days first) is a judgement default: no trial gives an ideal treadmill speed, incline or minutes cut-off for people who lift. Energy is an estimate from the ACSM equations and never changes calorie advice by itself.
- The You tab shows the Forge Score (0 to 1000), made of Growth (strength against your own start, momentum, body direction) and Form (consistency, training dose, habits), plus level, XP, weekly streak, quests and badges. It is a motivational composite built from your own logs, not a validated measure of muscle gain. Everything except badge dates and weekly snapshots is derived from your logs.
- Appearance can be Auto, Light or Dark. Fonts now sit in both the repo root and `fonts/`, so either layout works.

## Profile, goals and plan (v36)

- First launch on a fresh install runs a short setup (name, focus, time per day, optional focus muscles, starting measurements). Existing installs see a dismissible card on Today. You can change everything later on the You tab.
- You > Goals tracks weight, waist or lift targets from your own logs and projects a date only when your trend supports one.
- You > Plan sets your usual minutes per weekday (or Off), up to two focus muscles and lets you reset exercise swaps. These feed the existing planner; the base programme is unchanged.
- You > Profile > App shows the installed version, checks GitHub for a newer one (Update now), and has Force reload, which clears the offline cache and loads fresh files without touching your data. Reset app erases all data on the device after two confirmations. When you publish a new version, bump the version in `patch.py` style (cache name in `sw.js` and the version shown in the app must match).

## Look and feel (v37)

The dock, tab switchers, sheets, notices and the week strips use frosted glass over a soft ambient backdrop, in light and dark. Devices or settings that cannot do it (no backdrop-filter, or Reduce transparency on) get plain solid panels. The styling lives in the last style block of `index.html` (the one that starts with the v37 comment).

## Motion (v38)

Screens slide in the direction you navigate, tab switchers glide on a spring thumb, cards ease in as you scroll, sheets can be swiped down to dismiss, and finishing a session gets a short celebration. Everything switches off when the device has Reduce motion turned on. The code is the last style block and the last script block in `index.html` (both start with a v38 comment).

## Handover lives in the code

index.html contains a plain-text block (script id="handover") with the full handover, the changelog and the standing rule: every change made in any chat is written into that block in the same delivery, so no separate handover is needed. Read it first.

## Shipping an update

Replace the app files, then change the `CACHE` version in `sw.js` (for example, from `forge-v37` to `forge-v38`). Open the site online once and reload it to install the new app shell. Keep the published URL unchanged so the browser keeps access to the same local data.

## Silhouette (v39)

- Torso, neck, head and leg profiles in the side and front/back figures were reshaped (V-taper, trapezius slope, jaw, fuller thigh and calf). Ghosts, path trace and alignment guide are unchanged.
- v39 also adds trapezius, neck, clavicle and leg detail to the front and back figures, two fibre lines per muscle, deeper muscle shading and a larger demo stage.

## 3D figure (v40)

- The Movement view now renders a lit 3D anatomical figure (three.js, embedded in index.html) with lofted, striated muscles, glowing working muscles, drag-to-rotate and a Classic toggle. Right position and Mistakes still use the SVG engine.
- three.js r160 is MIT licensed and embedded in index.html, so the app works as a single file.

## Week tab (v41)

- The Replanned week card is now a clean grid: muscle name, one status on the right, a clipped done/planned bar, and a single detail line.

## 3D cleanup (v43)

- Smooth body shells with muscles painted on the surface, arms outside the torso, near-profile cameras for side exercises, better head and neck proportions.

## Face and exercise check (v44)

- Detailed face (front vs back), lateral arm paths for fly, Y raise, pulldown, bench, rows, wall behind the figure for wall slides.

## Form audit (v45)

- Measured every exercise pose against published form standards and corrected pec fly, leg press, cable crunch, RDL, seated shoulder press, bench and incline press, chest-supported row.

## App shell (v46)

- Sticky app header with the coach button, cleaner Weekly sets card and exercise rows.

## Clarity pass (v47)

- Real app icon and a new wordmark in the header, fonts embedded so they load from any URL, explanations tucked behind small (i) buttons, repeated information shown once, tighter spacing.

## v52

- Eight swap-only exercises from the owner's gym routine and a Classic split option (You > Plan). New demos reuse the nearest existing animation.

## v53

- Skull crusher; own animations for all new exercises.

## v54

- Face pull rope-high cue and swaps; pose and cue audit fixes for the new exercises.

## v55

- Rendered-and-fixed pass: bent-over row, lying leg curl (prone), face pull rope and high pulley.

## v56

- Wrist curl and reverse wrist curl (new Forearms group, scheduled), posture/mistake/tempo data for every new exercise.

## v57

- + Add exercise to today's session (Today list and in-session Exercises sheet), with search, set count and remove.

## v58

- Audit fixes: atomic workout and treadmill saves, backup round trip (split included), added-exercise limits and cleanup, midnight date attribution.

## v59

- Forge Coach rebuilt as an on-device personal trainer: a behaviour ledger, pain log, ranked insights with research explanations, exercise ranking and swaps, stall doctor, in-session notes, finish debrief and a Brief / Ask / Review coach. Rule-based, nothing leaves the phone.

## v60

- Coach edge-case fixes: consistent 14-day pain window, no assumed body weight for protein targets, safe recent-event filtering, stricter backup validation, correct Ask word matching, and discard tracking after reload.
- Added a Node regression suite: `node --test tests/coach-regressions.test.cjs`.

## v70 - Today's insight
- New Today's insight card (under the session card): one short insight a day from the research and the build, with its confidence, an In Forge line, Read the note and Another insight.
- New launch insight: a one-line card on a cold open (tap to skip, about 2 s). Not shown for new users or mid-session. It is a short deliberate screen, not a loader.
- Progress > Library > Insights lists all 34. You > Profile > Appearance has On/Off switches for the card and the launch insight.
- Every insight comes from a Library note or the handover; nothing new was researched this round (see the v70 RESEARCH LOG in the in-code handover).

## v69

- Research round on the whole app. The recomposition engine now reads logged calories, and will not suggest a further cut when the log sits 300 kcal or more below the estimated burn while weight and waist are flat (the log probably misses food).
- The cut calorie target is 20% under burn but never more than 500 kcal a day.
- Two new Library notes (accuracy of reps left, food logs run low) and a corrected handover (deload is signal-driven, not every sixth week).
- The HANDOVER v69 changelog and research log list what was checked and left unchanged (rest times, progression, estimated one-rep max, missed-day rules) and what was not read.

## v68

- Edge-case fixes in the v67 nutrition code: no more NaN or phantom burn from sets without a reps-left value or empty sessions; a session timer left running is limited to what the sets suggest; absurd body weights and calorie targets are ignored; age must be 18 or more; quote characters in custom food names are escaped; weekly sums are safe against bad saved values; calibration now corrects only the resting part and refuses when logs and scale disagree wildly; a goal chosen in Body details no longer freezes. Full list in the HANDOVER changelog (v68).

## v67

- Foods now carry Indian figures (IFCT 2017 per 100 g, with stated cooking assumptions): chapati, rice bowl, glass of milk, bowl of dal, plus paneer, banana, groundnuts and more under More foods. Every portion is editable in Edit portions.
- Protein and calories are scored per day. Today shows progress; past days get a 0-100 score. A Calories and deficit card shows burn, intake and deficit, and the finish screen shows an Estimated burn for the session.
- Burn uses Mifflin-St Jeor x a lifestyle factor, plus the logged session (MET method, plus or minus 25%). After about three weeks of logs and weigh-ins Forge can calibrate the formula to you.
- Research rule: all research done for any change, with sources, how each was read, values used and what was not verified, now goes into the HANDOVER block (RESEARCH LOG) in the same delivery. See rule 8 there.

## v66

- Your split now starts on Monday with chest and triceps. Abs are trained four times a week and forearms four times, two sets each, spread through the week.
- Protein counter on Today: tap + for chicken (grams per tap), eggs and protein scoops, and − to undo. Scoop size (26 g to start), chicken step and the protein per food are editable under You > Profile > Protein counter or Edit portions on Today.

## v65

- Your split is now the default: back + biceps + forearms, chest + triceps + abs, shoulders + legs + hips, each twice a week, with posture and anterior pelvic tilt drills (breathing, dead bug, glute bridge, half-kneeling glute squeeze, wall slides) built in. Switch back to the old Forge split any time in Plan.

## v64

- Your own exercises: pec fly machine, seated cable high-to-low fly, preacher machine, standing calf machine, machine shoulder press, barbell and dumbbell curls and bench dips, all drawn the way you do them. The default plan and the Classic split are rebuilt around your list.
- Change exercise during a live session: tap the link under the exercise name. Logged sets stay, the remaining sets move to the new exercise.

## v63

- Review fixes: restored the broken doctype (stray text at the top of the page and quirks mode), saved Coach events when the app is hidden, Off-day aware Coach Brief and Ask, bodyweight drills no longer show 0 kg, calorie questions answered in Ask, changelog order corrected.
- `tests/coach-regressions.test.cjs` was not in the zip reviewed for v63; restore it from your copy.

## v62

- Fixed Off-day starts, missing-weight estimates, quick-session filtering, Coach save-failure reporting, strength-session wake lock, Three.js cleanup, lift goal modes and editable measurements. Energy estimates now require measured body weight; switching a lift-goal mode preserves typed targets.

## v61

- Protein advice, fatigue, recomposition, Forge Score, weekly quests, badges and Coach now use one current measured-weight source. Future-dated measurements are ignored; protein targets are withheld until a weight is logged.
- Coach records usefulness feedback in its backed-up event ledger, keeps safety alerts visible, and hides a repeated lower-priority cue for 14 days when marked not relevant. Short follow-up questions are recognized and clarified against the preceding Ask.
- Service-worker cache bumped to `forge-v61`.

**v71**: five tabs (Today, Train, Fuel, Progress, You). Today is feedback only; Train has the week pathway and a docked Start / Resume bar; Fuel takes protein and calories. Exercise pages (plan, technique, resistance, FAQ, muscles, history), warm-up ramp, You > Muscles and Records, optional film grain. Fixes the Start session state after a short session and three text leaks.

**v72**: fixes the session ending early when the last exercise is picked from the list, adds a two-beep sound and pulse at 15 s of rest (Rest sounds On/Off in You > Profile), shows treadmill totals while recording and saving, and lets you edit any saved treadmill session.

**v73**: data-safety release. A change that cannot be saved is now undone and reported instead of shown as saved; a window that finds newer data from another Forge window reloads it instead of overwriting it; restoring a backup only discards an unfinished workout after the restore has been saved; a discarded treadmill session stays discarded; the treadmill no longer loses short intervals or mis-attributes time after 200 segments; blank manual fields are rejected; editing a session keeps untouched durations exactly; all older treadmill sessions can be opened (Show all); Rest vibration has its own On/Off switch (Rest sounds is audio only); body details are saved. Not in the text backup, on purpose: unfinished workouts and treadmill sessions (Forge warns when one is open), progress photos, and device settings such as theme, film grain, rest sound and rest vibration.


## v74: body fat, resting rate and recomposition timeline

- Progress > Body has two new cards: Body fat (tape, relative fat mass, skinfolds, smart scale or lab scan, combined with a plus-or-minus) and Recomposition timeline (weeks to a target body fat, with a likely range and three eating scenarios).
- Photos are not turned into a number. The full reasoning, sources and what was not verified are in the HANDOVER block inside `index.html` (v74 changelog and RESEARCH LOG).
- With a body-fat estimate, the resting rate comes from fat-free mass. In Fuel, mark days you logged everything ("Log quality"); Forge learns your real burn from those days.
- Fixes a v73 bug: the Recomposition card never showed on Progress > Body.
- Tests: `python3 tests/v74_bodyfat.py 8721` (new), plus the two existing suites.
- Upgrade: replace the files on GitHub Pages at the same URL; your data is kept, old backups restore as before.

## v75: set controls

- On the exercise screen, under "Set x of n": a minus and a plus change the number of sets for this session, and an i explains why the exercise has that many (weekly volume, band, planner changes).
- A set you removed makes the session count as short; a set you added does not. The plan for next week is unchanged.
- Tests: `python3 tests/v75_sets.py 8731`.
