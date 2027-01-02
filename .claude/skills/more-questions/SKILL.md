---
name: more-questions
description: Find new challenging skills for the kids in past Math Kangaroo papers they have NOT solved, and blend them into the practice website. Continues from SCOUTING.md, so the parent never has to explain it again. Use for "/more-questions", "find new challenges", "more questions", "continue scouting", "scan more papers", "what was our plan for new questions?".
---

# More questions: guess what will challenge the kids next

The kids know most skills in the pool well. Instead of solving more papers to find new weak spots, we scan papers
they have not solved, guess which skills will be the hardest for them, and build those into practice. Their answers
then show which guesses were right. (Questions the kids really got wrong on paper: `/new-questions`.)

**The parent does not remember the details and must not have to.** Never ask them to explain the plan, the rules or
where we stopped: it is all here and in `SCOUTING.md`. Write to them in plain words, short, one question at a time.
No calendar and no homework for them.

## 1. Say where we are
Read `SCOUTING.md` and `feedback.md`. Tell the parent in 2-4 lines: what is scanned, how many are waiting / built, and
what you will do now. Then go to the first step that fits:
- built skills exist -> step 2 (how did the last batch do?)
- a list is waiting for the parent's yes -> step 4
- OK'd questions are not all built -> step 5
- fewer than 20 waiting -> step 3 (next round), then step 4

## 2. How did the last batch do?
Ask for the site password (say they can skip it), then:

    MK_PASSWORD='<password>' node .claude/skills/more-questions/results.mjs

It only reads. It prints, per child, the counts per status, the skills that are not solid, accuracy per topic, and the
guessed skills.
- **Never write the password or the children's results in any file of the project, commit or memory** (it is public).
- More than about 15 skills not tried yet by both children: say "they have enough for now", and build nothing unless
  the parent still wants it. Scanning and ranking is fine.
- Otherwise use it to re-rank the waiting list: skills close to what they missed go up, skills close to what they
  got right at once go down.
- No password: go on without results and say so.

## 3. Scan the next round (order in SCOUTING.md)
- **Only Grade 3-4 papers, only Q9-24** (the 4 and 5 point questions: 8 + 8). They are strong at 3-point ones.
- Papers: `set-01/by_level/Grade_03-04_Ecolier/`, `set-02/by_level/Class_03-04_Ecolier/`,
  `set-03/by_level/Grade_03-04/`. Keys: `set-01/by_level/Solutions/`, `set-02/by_level/Answer_Keys/`,
  `set-03/by_level/Answer_Keys/` (read its README).
- Render the pages (`pdftoppm -r 80 -png`, into the scratchpad) and **look at them**: the figure is often the whole
  question, and several set-02 papers are scans with no text.
- **Same year = mostly the same questions in all three sets**, in another order and wording. Take one paper as the base
  (Canada if there is one), then add only what is different in the other two. Compare the idea and the figure, not words.
- **What the kids have solved** (parent's rule, 2027-01-02): a paper (set + level + year) with questions in
  `question-pool.txt` was solved in full; one with none was never tried. Generators with `META["guessed"]` do not count
  for this rule. Leave out questions that were also in a solved paper of that year; Grade 5-6 papers in the pool count too.
- Leave out every skill we already have: read all skills in `QUESTIONS.md`. Same method with another story = covered.
- **Save to `SCOUTING.md` after every year**, not at the end, so a stopped session loses nothing: the year's status,
  the covered questions (numbers only) and one line for each question kept.

## 4. Rank, and let the parent cross out
- Rank the best 40 of everything waiting. Higher: a really new skill; an idea that comes back in several years; several
  steps or a trap; 5-point before 4-point; geometry and area; the topics the results show
  as weakest; close to recent misses. No two with the same skill: keep the better one.
- Show the **top 20** as a numbered list, one line each: the idea in plain words, the year and question, why it could be
  hard for them. Save the ranking. Ask only which numbers to cross out.
- **Build nothing before the parent answers.** Mark crossed-out ones in `SCOUTING.md`; never offer them again.

## 5. Build the OK'd ones
- Follow `.claude/skills/new-questions/SKILL.md` from step 3 on (pool, generators, checks, previews, catalog, commit,
  push), with these differences:
  - `META["guessed"] = True`: it came from a guess, not from a real mistake.
  - Grade 3-4 rungs as usual, with **at least 2 aligned variants**: these skills start at aligned.
- Work in groups of about 5: build, check, look at the previews, push, mark them *built* in `SCOUTING.md`, go on.
- **Before the first guessed skill is published, teach the site to start them at contest level** (parent, 2027-01-02),
  if `grep guessed site/smart.js` finds nothing: export `guessed` in `bank/index.json` (`site/bank.py`); in
  `site/smart.js` a never-tried guessed skill is asked at ALIGNED instead of Easier, and still counts as the new one of its
  round. After a miss an easy question follows, as now. All other skills still start at Easier. Update the rules
  at the top of `smart.js`, `tests/smart.test.mjs` and `CLAUDE.md`, simulate some sessions, add a Log line in `PLAN.md`.

## 6. Finish
Update `SCOUTING.md` ("Where we are" first), commit and push to main. Tell the parent in a few lines what is new in
practice, and that next time they only need to type `/more-questions`.
