# Plan: practice website (kids solve questions online, the site learns what they get wrong)

**Status: finished (2026-11-12).** All tasks are done; this file is now the record of the design and the
parent's decisions. New exam questions: use `/new-questions` (see CLAUDE.md).

**How it was resumed while in progress:** open Claude Code in this repo and say *"continue PLAN.md"*. The agent reads this file,
finds the first unchecked `[ ]` task, and goes on from there. Tick tasks `[x]` as they are done and add a
line to the **Log** at the bottom (date, what was done, what is next). Keep this file the single source of
truth for this project; decisions change here, not only in chat.

## Goal

Deniz and Toprak (about 10, grade 3-4) open the website on the family desktop, pick their profile, and
solve Math Kangaroo style questions on screen. Every answer is saved. The site is **personalized per child**:
it gives more of what each child gets wrong, adapts the difficulty, and explains mistakes.
The PDF exams (`make_exam.py`, the GitHub Actions workflow, the exam page) keep working unchanged.

## Decisions (made with the parent, 2026-11-11)

- **Profiles:** `Deniz`, `Toprak`, `Koray`. Koray is the parent; **always test with Koray**, never with the
  kids' profiles. No passwords for the kids; just their names, **no emojis/avatars** ("Who's practising?").
- **Desktop only.** No phone/tablet work. Style with kt-styles (see CLAUDE.md / `~/github/koraytugay/kt-styles`);
  missing UI elements are added to kt-styles first.
- **Generators stay Python; no rewrite to JS.** One source, two outputs: PDF (as now) and a pre-generated
  **question bank** (JSON + SVG figures) built in GitHub Actions and published with the site.
- **Database: Postgres on Neon** (the parent already has an account), used **directly from the browser** with
  Neon's serverless driver (`@neondatabase/serverless`, SQL over HTTPS). The connection string is **locked with
  the site password** exactly like the GitHub token (PBKDF2 + AES-GCM, `site/lock-token.mjs`), in the same
  locked file: one password unlocks both. The site asks for the password when it opens ("Remember on this
  device"), so the kids don't type it. Safety: the site uses a **limited Postgres role** (only
  SELECT/INSERT/UPDATE on our tables, no DDL/DELETE), a strong passphrase, and Neon's point-in-time restore.
  (Earlier idea, not needed now: Neon Data API + Neon Auth, or a Cloudflare Worker proxy.)
- **Write the website text to the kids** ("you"), never about them (see feedback memory / CLAUDE.md).
- **No gamification and no counts** (parent, 2026-11-12): no points, scores, totals, "today" counters,
  streaks or badges anywhere the kids see them; they can be discouraging. Feedback is right/wrong + the
  solution, and the summary shows only "Look at these once more". Effort goes into personalization.
  Updated 2026-11-14 (parent): **encouraging words only** - "Three in a row!", "Good comeback!", "Part C -
  brilliant!" - still no points, totals or badges, nothing the brothers can compare. Sessions are endless
  (batches of 10 picked as they go) with a soft "want a break?" every 15 questions or 25 minutes.

## Architecture

```
generators/*.py ──► site/bank.py (GitHub Actions) ──► _site/bank/<generator>.json  (questions + SVG)
                                                     _site/bank/index.json        (skills, counts)
_site/practice.html + practice.js  ── reads the bank, shows questions, records answers ──► Store
Store = LocalStore (Phase 1, browser only)  →  DbStore (Phase 2, Neon)   — same interface
```

Bank entry (one question):
`{id, gen, variant, seed, harder, difficulty, text, after, figure(svg|null), choices[5], choice_figures[5]|null,
answer, solution}` — `id = "<gen>|<variant>|<seed>|<h0/h1>"`, so the same id always rebuilds the same question.
Per generator in index.json: `{key, label, contest, keywords, skill, topics, counts}`.

Store interface (JS): `attempts(profile)`, `recordAttempt(profile, attempt)`; Phase 3 adds
`skillState(profile)`, `saveSkillState(profile, gen, state)`.

Database tables (Phase 2):
- `profiles(id, name, avatar, is_parent)`
- `attempts(id, profile_id, question_id, gen, variant, difficulty, chosen, correct, seconds, created_at)`
- `skill_state(profile_id, gen, level, box, due_at, streak, updated_at)` — primary key (profile_id, gen)
- `achievements(profile_id, code, earned_at)`

## Phases and tasks

### Phase 1 — Question bank + practice page (no database; answers kept in the browser)
- [x] 1.1 `site/bank.py`: export every generator × variant × seeds (normal + harder) to `_site/bank/*.json`;
      figures and choice figures as inline SVG; reportlab markup (`<b> <i> <br/> <sup> <font>`) passed as HTML.
      Seeds per variant configurable (start 20). Check the answer with `Question.check` while exporting.
- [x] 1.2 Run bank export in `.github/workflows/pages.yml` (after `site/build.py`).
- [x] 1.3 `site/practice.html` + `site/practice.js`: "Who's practising?" (Deniz, Toprak, Koray),
      a session of 10 questions, click an option → right/wrong + solution, end-of-session summary.
- [x] 1.4 `LocalStore` (localStorage) behind the Store interface; per profile attempts + skill state.
- [x] 1.5 Simple choice of questions: weak skills first (most wrong recently), then unseen skills.
- [x] 1.6 Link between the exam page (`index.html`) and the practice page.
- [x] 1.7 Test with the Koray profile (screenshots), commit, push, check the live site.

### Phase 2 — Postgres on Neon
- [x] 2.1 Parent: Neon project/database for this site. Replace CHANGE_ME in `db/001_init.sql` (already
      written) with a strong password and run it in the Neon SQL editor: tables + limited role `mk_site`.
- [x] 2.2 Lock file holds several secrets: extend `site/lock-token.mjs` + the page to `{github, db}`
      (keep reading the old one-secret file). Parent runs it locally with `MK_TOKEN`, `MK_DB` (the
      `mk_site` connection string) and `MK_PASSWORD`, so the secrets never go through chat.
- [x] 2.3 Unlock on page open (one password for exams + practice), then the profile picker.
- [x] 2.4 `DbStore` implementing the Store interface; switch practice.js to it; keep LocalStore as offline fallback.
- [x] 2.5 One-time import of any LocalStore data from Phase 1 into the database.

### Phase 3 — Smart practice
- [x] 3.1 Per kid per skill (generator): Leitner box + due date. Wrong → box 1 (due tomorrow);
      right → next box (1, 3, 7, 21 days).
- [x] 3.2 Adaptive difficulty per skill: level A→B→C→C harder; **each right answer = one level up, each wrong
      = one level down** (parent, 2026-11-12: "harder ones once the easy one is solved"); also inside a session.
- [x] 3.3 Session builder: ~60% due/weak skills, ~25% review, ~15% new or maintenance; never the same
      question id twice in a row; avoid repeats seen in the last 2 weeks.
- [x] 3.4 After a wrong answer: show the solution, offer the generator's "How to think about it" page
      (`teach()`, export it to the bank) and its warm-ups.

### Phase 4 — Learning from mistakes (parent picked these on 2026-11-12)
- [x] 4.1 **One more try + hint.** First wrong click: "Not quite, try once more" + a hint (first sentence of
      the solution, or `Question.hint` when a generator sets one). Second wrong click: show the answer.
      Only the first click counts (`correct`); store `second_try` too (new nullable column, `db/002_*.sql`).
- [x] 4.2 **Guessing does not level up.** A right first answer faster than a minimum time (Part A 4 s, B 6 s,
      C 8 s) keeps the level (box still moves). Applies in smart.js, so PDFs follow too.
- [x] 4.3 **Warm-ups for a stuck skill.** When a child missed a skill twice in a row, the next session starts
      that skill with 1-2 warm-ups (export `@warmup` questions to the bank: `bank/<key>.warmup.json`).
      Warm-ups are recorded with `variant = "warmup:<name>"` and do not change the level.
- [x] 4.4 **Mistake labels.** Wrong options carry the mistake they stand for. Extend `numeric_choices` /
      `text_choices` (backwards compatible) to accept labels, add them to `Question.meta["mistakes"]`
      (index -> short text), export to the bank, show "This is what you get if you <mistake>" after a wrong
      answer, and store `chosen` (already there) so the parent page can group mistakes. Add labels to
      generators gradually, most-missed skills first.
- [x] 4.5 **Hidden parent page** `parent.html` (not linked anywhere; needs the site password like the rest):
      per child each skill as *needs work / getting there / solid* (from smart.js states), recent mistakes
      with the option picked (and its mistake label), and what the next session will focus on.

Not now (parent's choice): recording paper-exam results, more teach pages, a "report a question" button
(the kids will tell the parent instead), new token/password, backups (Neon keeps data permanently; the
restore window of the free plan is 6 hours, and mk_site cannot delete anything).

### Phase 5 — Quality
- [x] 5.1 **Wording sweep** of every generator variant: things that can be read two ways (like "exactly 2
      wagons"), unclear counting rules (ends included? start counted?), options/units that do not match the
      question. Method: dump one question per variant (`scratch dump`), read all, fix generators (bump
      version), `python check.py`, look at previews. Progress per contest in the Log.

## What the parent needs to provide
- Phase 1: nothing.
- Phase 2: done (Neon project `math-kang` / `morning-glitter-66992696`, database `neondb`, limited role
  `mk_site`; site password unlocks both secrets). To redo the lock: `MK_TOKEN=... MK_DB=... MK_PASSWORD=...
  node site/lock-token.mjs` (the mk_site connection string is only in the parent's Neon account / the lock).

## Log
- 2026-11-11: Plan written. Exam website (site/index.html) already live with password-locked token.
  Next: Phase 1, task 1.1.
- 2026-11-11: Decided: Neon used from the browser with the connection string locked by the site password
  (no Neon Auth / proxy). Started Phase 1.
- 2026-11-11: Phase 1 tasks 1.1-1.6 done: site/bank.py (5,635 questions, 20 seeds/variant, ~30 MB, gzip
  ~150 KB for the largest file), site/practice.html + practice.js (profiles Deniz/Toprak/Koray, 10-question
  sessions, feedback + solution, summary with pictures), LocalStore, weak-skill weighting, links between the
  exam and practice pages. kt-styles got card tones (.kt-card--success/--danger).
  Next: 1.7 check the live site with the Koray profile, then Phase 2 (needs the parent: Neon, see 2.1).
- 2026-11-11: 1.7 done, practice page live (35 skills, 5,635 questions). db/001_init.sql written.
  Next: Phase 2, waiting for the parent (task 2.1).
- 2026-11-12: Phase 2 done. Neon via CLI login: tables from db/001_init.sql; mk_site created with one
  standalone SQL statement (roles made in the Neon console/CLI join neon_superuser - don't). mk_site can
  select/insert (update on skill_state, achievements), cannot delete/create/drop (tested). token.json v2 =
  {github, db} locked with the site password; secrets.js shared by both pages; practice page asks for the
  password first, saves answers to Neon, keeps unsaved ones locally and uploads them later. Tested end to end
  with Koray (Chrome via puppeteer-core in the scratchpad, not in the repo).
- 2026-11-12: Parent: remove counts/points, drop gamification, focus on personalization. Done on the page;
  plan updated (Phase 4 = parent view only). Next: Phase 3 (smart practice), task 3.1.
- 2026-11-12: Phase 3 done (3.4 without warm-ups: only the teach page). The per-skill state is replayed from
  the attempts table on every session (practice.js skillStates: Leitner box with GAP 0/1/3/7/21 days, level
  A/B/C/harder: 3 right in a row up, 2 wrong down); the skill_state table is not used yet. planSkills: up to
  5 weak, 3 due, 3 new, weak skills twice, then the rest; questions never seen first. Teaching pages exported
  to bank/*.teach.json (5 generators have one) and shown after a wrong answer.
  Next: Phase 4 parent view (4.1), or more teach() pages / warm-ups for skills the kids miss most.
- 2026-11-12: Personal PDF exams (4.2) added; planning code moved to site/smart.js (shared by both pages).
  Emojis removed from the profiles. Next: 4.1 parent view, or more teach() pages for the most-missed skills.
- 2026-11-12: Levels now move one step per answer (right up, wrong down), also for a skill's second question
  in the same session (practice.js adaptLater). Personal PDF exams use the same levels.
- 2026-11-12: GitHub Pages source set to "GitHub Actions" (it was "Deploy from a branch", which served the
  README). If the README ever shows again, check Settings -> Pages -> Source, then re-run "Publish website".
- 2026-11-12: New Phase 4 (learning from mistakes) planned with the parent: 4.1 try again + hint, 4.2 guesses
  do not level up, 4.3 warm-ups, 4.4 mistake labels, 4.5 hidden parent page. Old Phase 5 folded into 4.4.
- 2026-11-12: 4.1 + 4.2 done. Hint = the generator's META["skill"] (the method, never the answer).
  db/002_second_try.sql applied. Guess thresholds in smart.js MIN_SECONDS. Next: 4.3 warm-ups.
- 2026-11-12: 4.3 done: bank/<key>.warmup.json (5 generators have warm-ups); smart.js counts `stuck` (wrong
  first tries in a row, warm-ups ignored); stuck >= 2 -> up to 2 warm-ups right before that skill's question.
  Next: 4.5 hidden parent page, then 4.4 mistake labels.
- 2026-11-12: 4.5 done: site/parent.html + parent.js (not linked; password like the rest; noindex). Shows per
  child: summary, next-session focus, skills table (status from the review box), recent mistakes with the
  picked option. Next: 4.4 mistake labels (generators + kangaroo/choices.py).
- 2026-11-12: 4.4 done (mechanism + first generators). kangaroo.choices: mistakes may be (value, "what you
  did") pairs -> Choices list with .mistakes -> Question.meta["mistakes"] (registry) -> bank "mistakes".
  Practice: first wrong click hint "Did you ...?", final feedback "X is what you get if you ...";
  parent page shows it. Labelled so far: y2007_q04 (digit sum), y2025_q10 (runners). Label more
  generators gradually, most-missed first (see the parent page). Phase 4 complete.
- 2026-11-12: New algorithm in smart.js (parent: "1 easy right is not strong; 2 rights should already show it
  less; don't discourage"). Score 0-100 per skill: right A/B/C/C+ +15/20/25/30, quick guess or right on 2nd
  try +5, wrong -20; fades 10%/week after a week without practice. Status (parent page only): needs work
  (<15 with a real mistake) / getting there / solid (>=60 and 3+ rights). Weight = 1 + (100-score)/10
  (+ up to 2 when long unseen), untried 6, x up to 2 for skills added to the pool in the last 60 days
  (bank index "added" from git; pages.yml checks out full history). Sessions: max 3 weak skills, never two
  in a row, start and end with a strong skill; after 2 misses in a row the next question is a strong or
  untried one. End screen: "You're getting stronger at" / "You tried something new" first, then
  "Worth another look". Never the exact same question again (seen ones only if a skill runs out).
- 2026-11-12: 5.1 wording sweep: read one question per variant of all 35 generators (~175). No wrong answers.
  Fixed two-way readings: 2003 Q9 ("outside is red" -> every cube you can see, also below and behind),
  2007 Q3 ("letters in common" -> "different letters in common"). Fixed unclear solutions: 2003 Q10,
  2002 Q1, 2003 Q18, 2007 Q21 (a/an), 2007 Q23, 2024 Q24 and 2007 Q3 (singular/plural). Versions bumped.
  Only seed 11 per variant was read; plural/grammar slips in other seeds are still possible.
- 2026-11-12: Second sweep (parent asked to double-check): 3,040 generated questions of the 8 changed
  generators, every one re-checked with its independent answer check: 0 mismatches; only text was changed
  (git diff). It caught two of my own slips (2003 Q10 solution rounded mm away; "a 8 x 8") and three older
  ones (1 layers / they are in A / only 1 are) - all fixed. 2007 Q3 wording reverted to the contest's
  "How many common letters ...?": noticing that a repeated letter counts once IS the skill, so the question
  must not say "different". Rule: keep the contest's wording when the "ambiguity" is the trap being taught.
- 2026-11-12: Parent: a second session right after the first should practise other skills. smart.js: skills
  answered in the last 30 minutes are left out of the plan (weak ones too) and only fill up when there are
  not enough others (also for personal PDFs). Found and fixed a real bug on the way: answers came back in row
  order, not time order (answers uploaded later from the browser's offline queue looked like the newest), so
  "last practised", scores and levels could be replayed in the wrong order. Now sorted by created_at (SQL)
  and by time in skillStates. Browser test: two sessions back to back, 5 runs, 0 repeated skills.
- 2026-11-12: New pool question Austria 2023 Q12 (houses and streets: north + south = east + west), with teach page and warm-ups.
- 2026-11-12: New pool question Austria 2023 Q15 (fewest colours for circles joined by lines), teach page + warm-ups; shared solver kangaroo/solve.py colourings/min_colours and pictures.node_graph.
- 2026-11-12: New pool question Austria 2023 Q9 (fill a shape with pieces: which piece is on the dot), warm-ups; new shared module kangaroo/halfsquares.py (shapes of squares and half squares, tiling solver).
- 2026-11-12: New pool question Austria 2023 Q19 (count the orders that keep 'not first' rules), teach page + warm-ups.
- 2026-11-12: New pool question Austria 2023 Q22 (turning machine and printing machine: which order), teach page + warm-ups.
- 2026-11-12: New pool question Austria 2023 Q23 (sums of neighbours in a ring: guess and go around), teach page + warm-ups.
- 2026-11-12: New pool question Austria 2023 Q24 (one guess is right, the others have all but one right), teach page + warm-ups.
- 2026-11-13: Question layout (site + PDF): question text may use blank lines (paragraphs) and "- " lines (bullets), see kangaroo/layout.py; the final question sentence gets its own paragraph automatically. Rules/clues turned into bullet lists in 12 generators (cookies, pets, orders, houses, caterpillar, T-shirts, machines, digit cards, guesses, frogs, flag, thick wall).
- 2026-11-13: Removed the "Make a PDF exam instead" link from the practice page.
- 2026-11-13: Practice: "I'm not sure - skip this question" button. A skip is saved as chosen = -1, correct = false (counts like a wrong answer for the skill: score, level down, same skill easier later in the session, "worth another look"). Parent page: orange "Skipped - not sure" badge in "Recent mistakes and skips" and a Skipped count per skill.
- 2026-11-13: Practice answers use the new kt-styles choices (.kt-choice: letter key, no corner mark): pictures and short answers in a row, long answers one per line.
- 2026-11-13: Skip now simply moves on: no answer or solution is shown (also not in the end summary, which says "You skipped this one"). Still saved as a skip (counts like not knowing it).
- 2026-11-14: Kids misclicked while scrolling, so answering is two steps: a click (or a letter key) only picks an option, "Check my answer" (or Enter) locks it in. Kept the start at Part A: levels are per question and already move up after each right answer. Figures were cut slightly at the sides: bank.py now writes the exact SVG size (reportlab rounded it down) with a 2pt margin, and drops the shared id="clip" clip path.
- 2026-11-14: Practice got stuck on "Getting your questions ready…" after Stop and picking the profile again. Any error while building a session now shows "Could not get the questions ready" with a Try again button (20 s timeout), failed bank downloads are no longer cached, and a newer profile click wins. Also: the practice page did not load second_try, so a right second try counted like a wrong answer in its scoring (the parent page was right).
- 2026-11-14: Endless practice sessions: the next 10 are picked in the background 3 questions before the end (skills from the last 30 minutes wait, as before; warm-ups once per session). No progress bar, "Question N". Soft break hint every 15 questions / 25 minutes with "Stop for now". Encouraging words in the feedback title (streak of 3/5/8+, back on track after two misses, a skill missed before now right, Part C right, second-try comeback); no numbers or points.
- 2026-11-14: Test profile Koray: each question opens with the right answer already picked (one click on Check to test a right answer, pick another to test a wrong one).
- 2026-11-14: Parent page: "Recent mistakes and skips" table replaced by "To study together": every exact question answered wrong on the first try or skipped (newest first, one card per question), shown in full (text, figure, options with the pick in red and the answer in green, mistake label, skill, solution behind a toggle). "Studied together" moves it to a collapsed "Studied together" list (undo there). Saved in the unused achievements table as studied:<question id> (undo renames it to unstudied:<id>:<time>; the site cannot delete). Does not change what the kids are asked.
- 2026-11-14: Practice: no "Question N" in the header; the skip button is now "Skip question", large like "Check my answer", on the right of the same row.
- 2026-11-14: Parent "To study together": no answer and no pick shown; options are clickable with "Check answer" (wrong: "Not quite - try again" + the mistake hint) and "Show answer", then the solution. A question also moves to "Done" by itself when a later question of the same skill was right on the first try (not a quick guess), badge "Got a similar one right on <date>".
- 2026-11-14: Practice header: no name or Part badge; a row of circles instead (right green, right on the 2nd try light green, wrong an empty ring - "a learning opportunity", never red - skipped grey). ?profile=Deniz in the URL (set when a profile starts, opens it straight away). Feedback: a big cheer only (no solution after a right answer, it was never read); after a wrong answer neither the answer nor the solution is shown (it would be memorised), only what the picked option stands for; the end summary no longer shows answers either.
- 2026-11-14: Feedback text the same size as the question text (cheer semibold, not big and bold).
- 2026-11-14: Kid messages ("Not quite. Try once more!" + hint, feedback, break hint) at question-text size, no bold.
- 2026-11-14: End summary buttons: "Keep practising" (back to the same session and its circles, next question) and "Start over" (a new session); "Switch profile" removed (the start page still has the profiles).
- 2026-11-14: One text size (fs-lg) for everything the kids read on the practice page (question, messages, end summary), no bold except headings. kt-styles alerts now inherit the surrounding text size (they were always fs-sm).
- 2026-11-14: Parent page: "Sessions" table (last 10, newest first): when, minutes, questions, right first try, right second try, wrong, skipped, skills. No session column in the database: answers less than 30 minutes apart are one session; "now" badge when the last answer is under 10 minutes old. Only this table reloads every minute (and when the tab comes back), so study cards in use are not reset.
- 2026-11-14: Parent Sessions table: the Skills column (no use to the parent) replaced by one column per level (0 Part A, 1 Part B, 2 Part C, 3 Part C harder): questions answered at that level, right first try in brackets.
- 2026-11-14: countdown.html (parent asked for a page to hype the kids): days to the contest (March 21, 2027) with a ticking clock, both kids **combined** (never per child, nothing to compare): questions answered, right first try, mistakes turned into learning (same rule as the parent page), days practised; next goal (25 ... 5000) with a bar and "about N a day until the contest"; a sticker book (19 stickers, locked ones show how to earn them, confetti for new ones - remembered per browser). Not linked anywhere yet. A deliberate exception to "no counts" for this page only: the parent asked for it, and it is shared, not a comparison.
- 2026-11-14: Countdown goals set with the parent: ~12 study weekends x ~75 questions together + the first 100 = **1,000 on contest day (contest goal)**, **1,250 the ultimate goal**. Flags every 100 up to there in one row (100 ... 1,000, 1,250), normal spacing; a 🍔 (McDonald's treat) on 300, 600, 900 and 1,250. New "Weekend goal" bar: 75 together per weekend (Sat+Sun; on weekdays it shows the last weekend). New stickers: Weekend warrior (75 in a weekend), Super weekend (100), Five great weekends.
- 2026-11-14: Countdown goal flags, the goal bar and the 1,000 / 1,250 stickers now count answers **right on the first try** (not a quick guess), not all answers: answers alone filled the flags too fast (parent). The "right on the first try" card uses the same number. The weekend goal (75) still counts answers.
- 2026-11-14: Ultimate goal is now **1,500 right on the first try = a real Pokémon booster pack** (the kids agreed and were hyped). Flags 100 ... 1,000 (contest goal), 1,250 🍔, 1,500 🎴; the 1,250 sticker became "Booster pack!" at 1,500. 🍔 = a McDonald's treat at 300, 600, 900, 1,250.
- 2026-11-14: Practice: the row of answer circles (mk-dots) removed - distracting (parent). Only the Stop button is left in that row.
- 2026-11-14: Countdown: 1,500 is no longer a small pill; it has its own big shiny pill under the flags ("1,500 ⚡ POKÉMON BOOSTER PACK! ⚡ N to go", yellow/blue, glowing, a shine sweeping across; "YOU DID IT!" when reached).
- 2026-11-14: Countdown goals lowered (they count right-first-try answers now): flags 100 ... 1,000 (**ultimate goal**), then the big **Pokémon booster pack pill at 1,250**; 🍔 McDonald's treat at 200, 400, 600, 800 and 1,000. The "88 / 100 right on the first try" text next to the goal title removed.
- 2026-11-14: Countdown goals count **right answers: first try (not a quick guess) or second try** (a son: a right second try is right too). The booster pack is back in the flag row as its last pill ("⚡ 1,250 POKÉMON PACK! ⚡"): same height, it fills the rest of the row, yellow with a blue edge and a shine sweeping across.
- 2026-11-14: Countdown: weekend goal removed completely (section and its 3 stickers; nobody cared). Smaller header: one line "127 days to go!" and the cheer, no date line, no hours/minutes clock.
- 2026-11-14: Pokémon pill text: "1,250 4 Pokémon Packs!" (no emojis); the reward is 4 packs (note line and sticker say so too).
- 2026-11-14: Sticker book grown from 20 to 71 stickers in 9 groups with headings and "N of M" each: Questions, Right answers, Learning from mistakes (second tries, learned, warm-ups), Tough ones (Part B/C, hardest numbers, 2+ minutes of thinking), In a row (right first try in a row per child, practice days in a row), Practice time (days, big days, total thinking time, before 9 am), Skills (tried, solid, "gym badge" = every question of one past exam solid), Topics (25 right in logic/spatial/counting/arithmetic/geometry/patterns), On the way to March 21 (100/50/10 days left, winter holidays, Jan 1, March 20, contest day). All both kids together.
- 2026-11-14: Stickers moved to site/stickers.js (shared). Practice page: when a child unlocks a sticker with an answer (worked out from **their own** answers, so it shows even if the brother has it already), a big "You unlocked a sticker!!!" pop-up with the sticker and confetti; Enter / Escape / "Awesome!" closes it. The countdown page stays the team's book (both kids together). Nothing is saved for stickers anywhere (always worked out from the answers). Test profile Koray: also a random sticker after 25% of the answers, to see the pop-up; Koray's answers never count on the countdown page. A deliberate exception to "no counts or badges for the kids" on the practice page: the parent asked for it.
- 2026-11-15: 53 new stickers (124 in all). **One per skill**: `META["sticker"] = (emoji, name)` in every generator, exported in bank/index.json, grouped by exam in the sticker book ("Skills from Austrian Kangaroo 2023"), earned when the skill is solid once; `check.py` fails a pool question without a sticker or with a name used twice, so new questions bring their own. **Level up**: Part C right (not a guess) in 1/5/10/20 skills, hardest numbers in 1/5/10. **Turnarounds**: a skill that was "needs work" once becomes solid (1/3/5/10). smart.js skillStates keeps `everSolid` and `turned`; the solid-skill stickers (Skill star, gym badges) now use "solid once" too, so no sticker is lost when a score fades (and none pops up twice).
- 2026-11-16: New question Austrian Kangaroo 2022 Q16 (which postcard is whose: start with the clue that fits only one card). Simple icon cards (sun, moon, star, heart, flower; `kangaroo.pictures.picture_card`) instead of the contest's photos, at the parent's request. Sticker 📮 "Postcard sorter". The parent decided: no more teaching pages or warm-ups for new questions (the kids don't use them); removed from CLAUDE.md and the new-questions skill.
- 2026-11-17: New question Austrian Kangaroo 2022 Q24 (coloured cards hide numbers, row sums: put two rows together or compare rows; twist: missing column sum = all rows − other columns). Sticker 🟫 "Colour code breaker". `kangaroo.solve.linear_value` (exact elimination) for the answer checks.
- 2026-11-17: New question Austrian Kangaroo 2022 Q17 (fewest shapes for several "exactly" rules: one shape counts for two rules; also the largest number and which shape is surely chosen). Sticker 🔺 "Shape picker".
- 2026-11-17: New question Austrian Kangaroo 2022 Q19 (ant crawling over a pyramid of cubes, drawn from the front: add all ups, all downs, all flat pieces; stairs, towers with dips, how much longer than the floor, find the cube side). Sticker 🐜 "Ant trail".
- 2026-11-17: New question Austrian Kangaroo 2022 Q20 (road tiles in a hexagon between six houses: follow the roads that meet, check every rule incl. the "not"; our own tiles, never turned, roads that meet have one meeting point). Sticker 🛣️ "Road tiler".
- 2026-11-17: y2022_q17 v2: the "largest number" solution now explains why (shapes that break no rule + at most the rule numbers, and which rule has no shape that fits it alone), after the parent found the old one made no sense.
- 2026-11-17: y2022_q17 v3: removed the "largest number" variant - "I have chosen exactly ..." describes the whole choice, so adding shapes that fit no rule makes no sense (parent). New variant which_group: five chosen groups in numbered boxes, only one matches every "exactly" (the others are one shape off in one rule).
- 2026-11-19: New question Canada 2026 Q7 (cutting a stack of overlapping paper squares on a grid: cut each sheet on its own, also the hidden parts, a line along an edge does not cut; how many squares / pieces / not squares / squares of one colour, 3 sheets or 4, 2 or 3 cuts). Solved without an answer key (answer 5). Sticker 🥞 "Stack slicer".
- 2026-11-19: New question Canada 2026 Q9 (picture puzzle on a grid, four of five pieces fill the white squares: all pieces minus the empty squares is the piece left over; two pieces of that size, a lost piece, two of six left out, all pieces the same size). Solved without an answer key (answer A). Sticker 💝 "Heart puzzler". New kangaroo.polyomino.place_inside.
- 2026-11-21: New question Canada 2026 Q14 (towers of cubes seen from the front: look along each line from your end, a tower is seen only if taller than all in front; how many seen / hidden, from another side, cube faces seen, seen from front or back). Answer D from our own key (UNOFFICIAL). Sticker 🔭 "Tower spotter".
- 2026-11-21: New question Canada 2026 Q16 (coloured paper strip folded in half, cut, folded again: matching squares share a colour, link the pairs of every fold and count the groups; most colours, bigger cut, squares with the colour of square 1, two cuts, how many squares were cut off). Answer B (1) from our own key (UNOFFICIAL). Sticker 🎀 "Ribbon folder".
- 2026-11-21: y2026_q16 v2: the strip question was too hard for the kids (parent). Three easier difficulty-1 variants: one_fold (only one fold, how many colours), which_square (which square matches square k), short_strip (4 or 6 squares, one cut).
- 2026-11-21: New question Canada 2026 Q22 (big 3x3x3 cube of black and white cubes, three faces drawn: copy the cubes you can already see, turn the picture for the new side, then use the colour totals for the hidden cubes; how many cubes are hidden, how many hidden are black/white, what she sees when the hidden cubes are all one colour, what she could see from the left / from behind). Answer B from our own key (UNOFFICIAL), confirmed by trying every filling of the 8 hidden cubes. Sticker 👀 "Side peeker".
- 2026-11-21: New questions Canada 2026 Q23 (sweets in a grid, numbers = sweets of the neighbours: add the neighbours of a square, rows of 3-4, 2x3 grid, one hidden square, the 3x3 total; sticker 🍬 "Sweet solver") and Q24 (drawing balls, how many to be SURE: worst luck = all the other colours first, then one more; pictured boxes with 2-3 colours, reverse with one unknown colour, two clues, all colours, the three-clue contest question; sticker 🎩 "Sure-draw wizard"). Parent asked for easy versions: 2 easy variants for Q23, 3 for Q24. Both answers from our own key (UNOFFICIAL): A (16) and C (7), confirmed by brute force.
- 2026-11-21: Exam page (index.html): the contest pills are now one row per set ("All" on its own row, then Set 01 ..., Set 03 ...), parent request.
- 2026-11-21: Exam page: no more 12px jump when switching contests (the space between contests is now only between visible ones: a hidden contest left a margin on the next one, so only the first, 2002, sat higher); pill rows closer together. Checked in headless Chrome: content top is the same for every pill.
- 2026-11-23: **Harder practice, rungs.** Parent: the kids say practice starts too easy. The log (Deniz and Toprak, 11-22 Nov, ~120 answers each): 82-83% right, about half of all questions Part A style, level 3 answered right as often as level 1. Reading the 10 newest generators against their contest originals showed our "Part A/B/C" levels are only steps inside a skill, not the contest parts: for a Part C original (Q17-24) step 1 is much easier than the contest question, for a Part A original it is aligned. So: (1) each generator rates its four steps with `META["rungs"]` = easier / aligned / harder compared with the original (default from the contest part; the 10 newest are rated by hand; `python check.py --rungs`). (2) smart.js: a skill's level is now a rung (0 easier, 1 aligned, 2 harder); every skill starts at aligned, right = one rung up, wrong = one down; a question is picked on the rung, else the nearest one with fresh questions, and 15% of the time from another rung (nothing disappears). Parent page and study cards show Easier / Aligned / Harder instead of Part A/B/C. (3) Weight = 0.4 + (100 - score) / 9 (a mastered skill ~30 times rarer than a weak one, never zero) + 1 review place per 8 questions for a solid skill. (4) New-in-pool boost 3x fading over 21 days (was 2x over 60), and up to 2 untried new skills get a place in every session. (5) "Skip question" is now "Skip - Study with Dad". The attempts table is unchanged (difficulty + harder are steps; rungs are mapped with the generator's rungs). Open: 19 skills have only one aligned variant (`check.py --rungs`), so aligned questions run out sooner there; add variants over time. The PDFs still print "Part A/B/C" headers (steps).
- 2026-11-23 (later): Rungs per variant. `@variant(difficulty=N, rungs=(normal, harder))` rates one variant (the step rating stays the default); bank/index.json carries `vr` {variant: [rung, rung with harder numbers]} so the site and the parent page use it (the exam page sends `key@r<rung>`, make_exam.py picks a variant on that rung). Rated by hand, from the wording and the sizes: the 19 skills that had one aligned variant (y2007_q24's "which design cannot be made" is the contest question, so it is aligned; harder=True often lands on the contest's own size). Three skills still had one aligned variant, so new ones: y2026_q23 one_row (how many sweets in a row; a middle-square question was dropped, its answer was almost always 1), y2026_q24 three_clues_total (the contest clues, all balls in the box), y2003_q18 two_of_five (five pieces, which two cover the hole). Every skill now has 2+ aligned variants. The other 35 skills use the step ratings by contest part (not reviewed variant by variant).
- 2026-11-23 (later still): **Studied together -> retry early.** New table `study_notes` (db/003_study_notes.sql, created by the parent in the Neon editor; mk_site has select/insert/update; the 14 old `studied:` rows of the achievements table were copied over, achievements is no longer used). Clicking "Studied together" stores the question (kind 'studied') and a note to retry its skill (kind 'retry'); undo sets done_at (and the retry, if no other question of that skill is still marked). The child's next session (first batch) puts every owed skill in the first 3 questions: places 2 and 3 (place 1 stays a confident skill), or from place 1 when 3+ are owed (smart.js planSkills `retries`); the question is a new one of that skill, on the aligned rung at most; it stays owed until the child answers one question of it (a skip does not count), then done_at is set. The swap after two misses in a row leaves it in place. Checked with the real table (profile koray) and a 400-plan simulation.
- 2026-11-23 (later still): the 14 questions studied before this feature got retry notes too (7 skills each for Deniz and Toprak); at most 3 owed skills go into one session, the rest follow in the next ones until each has been answered once.
- 2026-11-24: Review follow-ups. (1) Time per answer is saved as at most 300 s (practice.js MAX_SECONDS): three of the 383 logged answers were 5-7 minutes (idle tabs); only the "too fast = guess" rule reads seconds, so scoring is unchanged. (2) New tests for smart.js: `node --test tests/smart.test.mjs` (scoring, rungs, fade, status, planSkills incl. owed skills in the first 3 places). (3) Checked and left alone: seed 0 is not favoured by the retry flow (the 23 variants with only 1-2 distinct questions always keep seed 0; the bank is otherwise uniform); repo size is not a CI problem (checkout 10 s of a 3 min build, 115 s is bank.py).
- 2026-11-24: New question from set-01 2021 (Q21, cookies shared between children): y2021_q21, sticker 🍰 Fair sharer (first keyword "fair sharing"); 5 variants, answer key D (36).
- 2026-11-29: First questions from set-02 (IKMC 2020, Ecolier Class 3-4; new CONTESTS entry "International Kangaroo (IKMC)"): y2020_q18 (ice-cream scoops and toppings, "no two alike"), sticker 🍦 Scoop sorter, first keyword "no two alike", answer key C; y2020_q23 (cut a key into different pieces of five squares), sticker 🔑 Key cutter, first keyword "cutting keys", answer key B; y2020_q24 (letters in KAN - ROO + GA, largest result), sticker 🔝 Top digit, first keyword "biggest result", answer key D (942). The printed paper shows "chocolate with a wafer" twice in Q18 (D and E), a misprint; the key is C either way.
- 2026-11-29 (later): Review round on the three IKMC 2020 generators (v2). q18: new variant which_topping instead of how_many_never, no duplicate variant, no answer shortcuts via the biggest group, shorter solutions. q23: answer checks are brute force for every size, at most 6 (8) cuts to count, options drawn turned. q24: the aligned question keeps every letter on one side like the contest (mixed letters only in harder versions), solutions show the sums, which_digit options stay between 1 and 9, faster brute force. Not done on purpose: q18 which_topping answer is the most plentiful topping; q23 two_pieces shows few key shapes.
- 2026-11-30: New question from set-02 IKMC 2020 (Ecolier Q9, colouring interlocking ovals, outer ring red): y2020_q09, sticker 🧅 Onion peeler (first keyword "touching regions"); 5 variants (contest count, count blue/yellow with one band given, two-colour target (easier), which lettered region is red, bigger pattern described from a 4-oval picture), answer key C (3). Answer checks find the regions and which ones touch from the drawing itself (grid of points), then try every colouring.
- 2026-11-30 (later): New question from set-02 IKMC 2020 (Ecolier Q12, fence of 1 metre poles): y2020_q12, sticker 🪵 Fence builder (first keyword "fence poles"); 5 variants (contest count from a pictured short fence, a little longer (easier), other fence shapes, longest fence from a pile of poles, how many more poles to make it longer), answer key E (42). Answer checks build the fence as a set of 1 metre pieces and count them.
- 2026-11-30 (later): New question from set-02 IKMC 2020 (Ecolier Q13, kangaroo up and rabbit down the same stairs, where do they meet): y2020_q13, sticker 🐇 Bunny chaser (first keyword "meeting on stairs"); 5 variants (contest, how far the one coming down went, short stairs (easier), how many steps down each time (reversed), a head start), answer key D (70). Answer checks walk the two turn by turn.
- 2026-11-30 (later): New question from set-02 IKMC 2020 (Ecolier Q14, a secret number taken from each of three numbers): y2020_q14, sticker 🤫 Secret keeper (first keyword "secret number"); 5 variants (contest, secret number added, find the secret number (easier), four numbers, find the sum from one known number), answer key A (9). Answer checks try every secret number.
- 2026-11-30 (later): New question from set-02 IKMC 2020 (Ecolier Q15, crown of 10 pentagon tokens, matching numbers on shared sides): y2020_q15, sticker 🔷 Token turner (first keyword "crown tokens"); 4 variants (contest, X next to the placed tokens (easier), a mixed-up token, only one number known), answer key D (4). Answer checks find the shared sides from the drawing and try every way to turn the tokens (no flipping).
- 2026-11-30 (later): New question from set-02 IKMC 2020 (Ecolier Q16, a square from 1 cm and 3 cm sticks): y2020_q16, sticker 🥢 Stick squarer (first keyword "stick squares"); 5 variants (contest, only the total matters (easier), other stick lengths, which set can <b>not</b> make a square, fewest sticks for a given side), answer key B (3 short and 3 long). Answer checks try every way to put the sticks into four sides.
- 2026-11-30 (later): Review of today's six IKMC 2020 generators (v2). q16: "using all the sticks" in the question (a set with 4 equal sticks could otherwise also make a square), no one-stick-per-side answers, harder sets differ from other_sticks. q12: answer from rails x metres + posts x (metres + 1), checked by counting the drawn pieces; post pieces touch; other_fence harder rated harder. q13: "one time too many" option only when it divides exactly; how_far_down is step 2. q14: secret_added is step 2. q09: wider ranges (answers 2-4, bigger pattern 4-9). q15: token outlines drawn thicker, clearer solution end and one_number_known wording/mistake label.
- 2026-11-30 (later): Second review round (design) on the six IKMC 2020 generators (v3). q09: new wheel picture (pieces take turns, the middle is forced red), from_the_middle (the small oval is red), harder contest version asks how many are <b>not</b> red, "red" written in the picture, shorter hint; how_many_of_other removed. q16: more stick lengths on the aligned rung, how_many_more (how many short sticks to add) replaces fewest_sticks, solutions name the side length first. q13: catch_up (both go up: the gap closes by the difference), how_many_times replaces short_stairs, stepping-stones story in how_far_down. q12: double-length fence comes up often, ladder variant. q15: five_apart (the token 5 round looks the same). q14: stickers story, missing_result. Not done: q15 straight row of tokens (a straight row of regular pentagons is a different, harder picture; next_token already is the easier step), q13 number-line picture.
- 2026-11-30 (later): Third review round fixes (still v3, not yet shipped to the kids for long): q13 stepping stones say "walks ... towards stone 1" (no "back"); q09 wheel asks about red less often and has 4/6/8 (10/12) pieces, target with 8+ rings drawn bigger, "red" label size 9; q14 drops a duplicate mistake; q15 five_apart has one placed token; q12 ladder label "count one rung too many".
- 2026-11-30 (evening): **After a wrong answer: mistake + key idea, never the answer.** (Keeps the 2026-11-14 decision.) First wrong pick: "Not quite. Try once more!" + "Did you <mistake>?" as before. Second wrong pick: no cheer, no answer, no solution; three lines: "<letter> is what you get if you <mistake>.", "Key idea: <the method>", "We'll look at this one together. This kind of question will come back soon." (it is already on the parent's "To study together" list). A line with no text in the bank is left out. Key ideas are per variant (`@variant(key_idea=...)`, `Question.key_idea`, exported as `key_idea` by bank.py): all 326 variants have one. Mistake labels: the 37 generators with no labels (Canada 2002/2003/2007, Austria 2024, parts of 2025/2026) now label their wrong options, worked out from the question's numbers; filler options were replaced by real mistakes where possible (e.g. odometer: numbers on the way that repeat a digit; card digits: digits that fit every calculation but one; cards: two cards side by side as a two-digit number). `numeric_choices` now keeps the answer's position where the given mistakes can fill both sides, so fewer filler numbers. Measured over 24 questions per variant: 86.6% of wrong options are labelled, 177 of 326 variants fully; the gaps are mostly in the newer generators that had only a few labels (y2020 IKMC, y2022-y2023, y2026; e.g. y2026_q09 leave_out, y2020_q15) and small answers (0-9) where real mistakes coincide. All 64 generators: version +1. CLAUDE.md and the new-questions skill: labels on every wrong option and a key idea per variant are required for new generators.
- 2026-12-02: Pokémon pill text: no extra letter-spacing.
- 2026-12-06: New question Austria 2018 Q17 (rectangle of squares: find each square's side from the small ones, then area/perimeter; reversed: biggest square given). Sticker 🔲 "Square stacker". New "Austrian Kangaroo 2018" exam checkbox. Q18 (dragon heads growing back: count the 3rd, 6th, 9th ... cuts and take them away; also how many cuts, a sweets bag, 2 heads growing back). Sticker 🐲 "Head chopper".
- 2026-12-12: First Grade 5-6 question: Canada 2023 (Grade 5-6) Q4, cube net (which cube can you fold from this net? opposite faces are never seen together; each arrow keeps pointing at the same neighbour). New `kangaroo/cubenet.py` (fold a net, draw nets and cubes, check a cube by rolling a die along the net). Rule: Grade 5-6 skills have no harder rung (kids are in grade 4), `check.py` fails a Grade 5-6 generator with a harder variant; this one is easier/aligned only. Sticker 🥡 "Net folder". New "Canada Math Kangaroo 2023, Grade 5-6" exam checkbox.
- 2026-12-12: `check.py` stress test runs on every core and gives the full 200 rounds only to new/changed generators (all of them after a `kangaroo/` or `check.py` change, `--all` forces it); unchanged ones get 20 quick rounds. Full run of all 67: 5 min instead of ~35.
- 2026-12-12 (later): Canada 2023 (Grade 5-6) Q13, mirror clock (undo the mirror: reverse the digits and flip each one, do the clock sum on the real time, mirror the answer again; also: read the real time, what the mirror shows, earlier, how long). New `kangaroo/segdisplay.py` (seven-segment clocks, mirror, read back from the drawn segments). Easier/aligned only. Sticker 🪞 "Mirror reader". `check.py`: a brand-new `kangaroo/` file no longer makes every generator run the full stress test (only edits to existing ones do).
- 2026-12-12: Main page: the contest pills are split into grade sections ("Grade 3/4", "Grade 5/6"), each heading with a divider line; "All" stays above them.
- 2026-12-12: Canada 2023 (Grade 5-6) Q8, spiral stairs round a tower (how many steps can you not see: one whole crossing of the front shows how many steps each trip round the back hides; also: how many altogether, what is seen from the opposite side). Easier/aligned only. Sticker 🌀 "Stair spotter". No answer key: solved by us (D, 12).
- 2026-12-14: Canada 2023 (Grade 5-6) Q14, animals jumping round a ring of points (who lands exactly on F first: a jumper that passes F keeps going round and may land later, or never; also: how many moves for one animal, which animal never lands, how many moves the winner needs). Easier/aligned only. Sticker 🐾 "Lap hopper".
- 2026-12-14 (later): Canada 2023 (Grade 5-6) Q17, turning the top blocks of a stack upside down (fewest moves to sort a stack: a move reverses the top part, put the biggest in place first; also: one or two-move stacks, the stack after two given moves, pancakes with a spatula, which stack can be sorted in two moves). Easier/aligned only. Sticker 🥏 "Stack flipper".
- 2026-12-15: Canada 2023 (Grade 5-6) Q19, moving a tower two blocks at a time (which blocks touch in the new tower: the lifted pair keeps its order, so the top of one pair is under the bottom of the next, e.g. 30 under 27; also: small towers to build by hand, which block is on top of a given block, groups of three). Easier/aligned only. Sticker 🪆 "Block shifter".
- 2026-12-15: Parent view: a click on a session row opens its questions under it, newest first (text, figure, the first pick in red with its mistake label, the right answer in green, time, result, rung, the solution folded). Open sessions stay open through the minute refresh; the "now" session shows new answers as they come in. No database change.
- 2026-12-15 (later): The session questions moved to their own page, session.html?kid=…&from=… (parent asked: no expanding rows). A click on a session row (or its date) opens it; Back returns. Same cards, newest first, a stat row on top, new answers added on top every minute while the session is going on.
- 2026-12-15: Parent view, To study together / Done: (1) questions of a skill that is Solid now are left out (worked out on every page load, so no one-off script; they go by themselves as skills become solid, and come back if a skill drops below solid). (2) A "Remove" button on every card: a 'removed' study note (study_notes, no schema change), gone from both lists for good. (3) "Make a PDF (20 questions)": for both kids, not one child - 20 aligned questions (plan items key@r1 through the Generate Practice Exam workflow) from the skills of both kids' open study questions (most cards first, each once then a second time), then the Done skills, then other not-solid skills weakest first; Open PDF / Download.
- 2026-12-15: "now" on the parent view after Stop: practice.js saves an 'ended' study note (the child's clock, like the answers) when a session ends (Stop, Stop for now, or the session running out); the parent view and session page show "now" only if the last answer is under 10 minutes old AND came after the last 'ended' note. Closing the tab without Stop still shows "now" until 10 minutes after the last answer.
- 2026-12-15 (later): The both-kids study PDF has one question per skill, never two of the same skill: fewer than 20 questions when there are fewer skills (parent: no duplicate categories, do not force 20).
- 2026-12-15: Practice (parent, for the winter break: 20-30 min a day): no break hint any more (the "Stop for now" box every 15 questions / 25 minutes is gone; the Stop button stays). Morale: every session starts with 2 easy questions (the easier rung of two different skills from the child's best 8 by score, never seen before), then the plan as before (a confident first one, then the mix). After a question answered wrong, right only on the second try, or skipped, the next question is an easy one (another skill; not more than two easy ones in a row). Replaces the old "two misses in a row: swap in a good skill".
- 2026-12-16: New question Canada 2023 Grade 5-6 Q26 (two coins with hidden numbers, four sums): "coin sums", sticker 🪙 Coin tosser. Rungs easier, aligned, aligned, aligned (Grade 5-6: no harder).
- 2026-12-16 (later): 2023 Q26 coin sums v2 (parent: too hard for the kids): 3 easier variants (all four sides shown - which result is impossible; one hidden number; pick the right pair of hidden numbers) and only 2 aligned (which number can be on the back; the contest's "how many"). Smaller numbers; "largest" and "hidden sum" variants removed.
- 2026-12-16: New question Canada 2023 Grade 5-6 Q29 (numbers 1 to 15 in five groups of three, find where a number went): "missing group sum", sticker 🏫 Board splitter. Parent: make it easy - 4 easier variants (6 numbers in two groups, 9 numbers, which three numbers, the contest board's missing sum) and 2 aligned (which group holds the number, small or big missing sum).
- 2026-12-16: New questions Canada 2023 Grade 5-6 Q24 (stakes along a track, equal sections): "stakes on a track", sticker 🚧 Track marker; Q27 (shop trades, most valuable collection): "shop trades", sticker 🛍️ Shop swapper. Parent: grade 4 kids, keep them easier - each has 4 easier variants and 2 aligned, small numbers (contest-size totals).
- 2026-12-23: New questions Canada 2021 Grade 5-6 Q2 (which paint mixture is the darkest): "mixing paint", sticker 🪣 Paint mixer; Q6 (which figure can slide through the gate): "through the gate", sticker 🚪 Gate keeper; Q8 (ball bouncing on a table with four holes): "bouncing ball", sticker 🎱 Bounce master. Canada 2022 Grade 5-6 Q6 (smallest number from number cards): "joining number cards", sticker 🚂 Number train; Q14 (water depth after turning a tank): "turned water tank", sticker 🌊 Water turner. Easier/aligned only: 3 easier variants each, and 2-3 aligned.
- 2026-12-24: New questions Canada 2021 Grade 5-6 Q9 (orange and white pieces that fell off a block): "fallen pieces", sticker 🚜 Block rescuer; Q11 (pyramid of ten balls from three sides): "letter pyramid", 🛕 Pyramid turner; Q13 (cut a number for the smallest sum): "cutting a number", 🪚 Number cutter; Q14 (bus tours, around the outside): "round tours", 🚌 Tour guide; Q16 (tokens on two piles in turns): "two piles", ♟️ Pile builder; Q18 (where two trains meet): "trains meeting", 🚆 Train planner; Q19 (shade squares for four lines of symmetry): "lines of symmetry", 🕸️ Symmetry spinner. Canada 2022 Grade 5-6 Q8 (breaking spaghetti): "breaking spaghetti", 🍝 Spaghetti snapper; Q11 (elephants at a junction): "elephants at a junction", 🐘 Elephant guide; Q15 (transparent paper folded twice): "see-through paper", 📄 See-through folder; Q17 (box + box − box = box): "number boxes", 🗳️ Equation builder; Q19 (four dogs, different weights): "dog weights", 🐕 Dog weigher; Q20 (four points, distances): "points on a line", 📍 Point placer. Easier/aligned only (parent): 3 easier and 2 aligned variants each. 2022 Q6 was there already.
- 2026-12-24 (later): **Hints and a new way to pick skills** (parent, after a look at six weeks of answers: Deniz skips a lot, Toprak misreads, the same easy questions kept coming). practice.html: "Give me a hint" (green, top left, away from "Check my answer") is always there and shows the variant's key idea under the options; the first click on Skip shows the same hint, the second ("Skip anyway") skips. Right after a hint = +5, the rung does not move, a missed skill stays missed; saved as a study note of kind 'hint' with the answer's question and time (no schema change), "Used a hint" badge on the parent and session pages. After a first wrong pick the line that asks the question is marked ("Read the marked line once more"): only then, the contest marks nothing. smart.js: a random draw where missed skills (until right) and never tried ones (30% of a batch, newly added most) come often, and mastered ones (3+ clean right answers in a row) rest 14, 30, then 60 days, never zero. "Studied together" skills come first until answered right on two different days (was: one answer). Easy questions: any known skill not seen for 14 days, at random (was: the best 8). Five key ideas that gave the answer away were reworded. Simulated 4 weeks from the real answers with 5 new skills a week: a new skill appears within a day, a missed one is back after about 2 days, no easy skill twice in 14 days.
- 2026-12-24 (later still): Parent view: "Show hint" on every study card, the same hint the child gets on the practice page.
- 2026-12-24 (animations): **Animated solutions** (parent's idea). `Question.animation` holds a scene made from the question's own numbers (`kangaroo/anim.py`: actors that move, turn, fold, hop, change colour; `Scene.net` folds a cube net in 3D), played by `site/animate.js` with Back / Pause / Next. Practice page: "Animate one like this" next to the hint plays ANOTHER question of the skill with a different ending, so the method is shown but never the answer (counts as a hint: +5, the rung does not move); after a right answer "Animate the solution for me" plays the question itself; after two wrong picks only the example. 11 skills so far: 2003 Q9 hidden cubes, 2007 Q24 paper folding, 2026 Q16 folded strip, Grade 5-6 2021 Q6 through the gate, 2021 Q18 trains meeting, 2022 Q15 see-through paper, 2023 Q4 cube net, 2023 Q13 mirror clock, 2023 Q14 jumping round a ring, 2023 Q17 flipping a stack, 2023 Q19 rebuilding a tower. The `new-questions` skill adds one when a solution moves. Also `site/bank.py`: questions that differ only in their pictures are no longer dropped as duplicates (paper folding 5 -> 135 questions, building with parts 5 -> 200, about 20 picture skills grew; the bank is about 150 MB, loaded per skill).
- 2026-12-24 (more animations, cut-off pictures): animations for 7 more skills (18 in all): 2018 Q17 rectangle of squares, 2020 Q23 cutting keys, 2022 Q20 road tiles, 2023 Q12 houses and streets, 2024 Q14 puzzle-piece chains, Grade 5-6 2021 Q8 bouncing ball, 2021 Q19 lines of symmetry. The parent found a balance with its plates cut off: `balance()` was narrower than its two plates. `Fig.drawing()` now grows when something is drawn over its edge (it also cut labels in 5 other skills).
- 2026-12-24 (skip plays the animation): the first click on Skip shows the hint and also plays "one like this" when the skill has an animation (parent). The second click ("Skip anyway") skips as before.
- 2026-12-24 (rectangle of squares): in the animation every number now stands next to a side, with an arrow along it (parent: a number in the middle of a square looks like its area). The question's picture too: "2 cm" stands next to a side of a small square.
- 2026-12-24 (animations for the rest): the parent asked for animations for 25 more skills where something moves or is built (number and logic questions stay without). First 18: 2018 Q18 dragon, 2022 Q19 ant path, 2023 Q9 fill the shape, 2023 Q22 turning machine, 2024 Q21 frogs, 2024 Q23 building with parts, 2025 Q10 runners, 2020 Q13 stairs, 2002 Q9 balance, 2002 Q20 cube buildings, 2003 Q18 covering shapes, 2007 Q8 completing a rectangle, 2007 Q14 box, 2007 Q17 painted cube, 2026 Q9 piece left over, Grade 5-6 2021 Q16 two piles, 2022 Q11 elephants, 2022 Q14 water tank. Shared code: `kangaroo/fitting.py` (pieces that fill a shape), `kangaroo/cubeanim.py` (cube buildings).
- 2026-12-24 (all 25 animated): the last 7: 2026 Q7 cutting a paper stack, 2026 Q14 hidden towers (side view of each line), Grade 5-6 2021 Q9 fallen pieces, 2021 Q14 round tours, 2022 Q8 breaking spaghetti, 2022 Q20 points on a line, 2023 Q8 spiral stairs (see-through tower). Now 43 of 94 skills have an animation; the rest are number and logic questions, where nothing moves (parent agreed).
- 2026-12-24 (animations: only Previous and Next): nothing plays by itself any more, no Play / Pause (parent: too slow, let the kids click through). Next runs the moves of one step (faster than before; another click jumps ahead), Previous shows the earlier step at once. The last questions without an animation in two animated skills got one: 2003 Q9 painted cube and depth of the brick, 2007 Q24 the impossible design (folded back up).
- 2026-12-24 (23 more animations, part 1): the parent asked for the last skills where a picture can still help. First 8: 2002 Q1 missing square, 2002 Q6 perimeters, 2002 Q7 skyline pieces, 2002 Q15 flag in the wind, 2003 Q17 bar code in pairs, 2007 Q1 forks in the road, 2007 Q21 growing pattern, 2020 Q12 fence poles.
- 2026-12-24 (23 more animations, part 2): 2020 Q9 colouring regions, 2020 Q15 crown tokens, 2020 Q16 square of sticks, 2023 Q15 colouring circles, 2025 Q21 bracelet.
- 2026-12-24 (23 more animations, part 3): 2026 Q22 hidden cubes, 2002 Q22 seating, 2007 Q5 working backwards, Grade 5-6 2021 Q11 letter pyramid, 2023 Q24 stakes on a track.
- 2026-12-24 (23 more animations, part 4): 2022 Q16 cards and clues, 2024 Q19 two patterns, 2024 Q24 cookies, 2026 Q24 drawing balls, Grade 5-6 2021 Q2 mixing paint. Now 66 of 94 skills have an animation; the other 28 are pure number and logic questions.
- 2026-12-25: **New picking rules, solid made easier** (parent: the kids are bored, they get skills they already know while many are not tried yet; Deniz had "logic clues" 11 times). smart.js: no score and no fading any more. Solid = 2 clean right answers in a row at aligned or harder (easier questions, hints and guesses neither count nor break the row); a miss ends it, one such answer brings it back. Never tried skills fill the session as long as there are any, with at most 2 missed ones per 10; then missed, getting there (after 7 days), solid (after 30, then 60 days). No skill twice in a session, and the variant the child has never had (or longest ago) comes first. A new skill starts at easier (was: aligned). One easy opener (was: two), and an easy question from a skill they know after every miss, so they never struggle twice in a row. The random "other rung" questions are gone. Stickers already earned stay. Parent page: "Right in a row" instead of the score. The exam website's "For Deniz / For Toprak" uses the same rules. Simulated 10 sessions per child from the real answers with the real page code: all never tried skills are done after 2 sessions, no skill twice in a session.
