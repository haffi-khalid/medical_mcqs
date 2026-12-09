# Adding a past paper year filter to a quiz site

How the year filter on this site was built, written so another Claude can add the same thing to a different revision site built with this kit. Read it all before starting.

## What the student gets

- A "Years" button next to "Topics" on each quiz page. It opens a list of years (newest first) with a question count beside each. She can tick one or several.
- Topics and Years combine: a question shows only if it is in a ticked topic AND was asked in a ticked year. The counts in each picker reflect the other picker's choice.
- Each question card shows a small tag such as "Asked: 2022, 2024".
- The year choice is remembered on the phone under a NEW storage key `<KEY>_yr_v1`. No existing key changes, so her saved answers are safe.

## Where the year comes from

The year is not guessed from the question. It is traced back to the paper the question was extracted from:

1. Every final MCQ in `final/<CH>.json` has `cids`, the cluster ids of the duplicate group it was built from.
2. `clusters.json` maps each cluster id to its `members`, the uids of the raw extracted questions.
3. Each raw question in `all_raw.json` has `paper` (the paper's name as written on it) and `source_file`.
4. The year of a raw question is a year written in its `paper` name (only 2010 to 2029, so text such as "2006 items" is not read as a year).
5. If the paper name has no year, a small hand-made table keyed by `source_file` gives the label. Use a real year only when the file is clearly one year's papers (for example `ENT 2022.pdf`). Big compilations whose papers do not show their own year get their own label such as "Compiled file 2023" so they are not passed off as that year's paper. Anything left over is "Year not shown".
6. A final MCQ gets every year from every raw question merged into it, so a question asked in 2022 and 2024 appears under both.

Two traps found on this site:
- Reviewers sometimes split one cluster into several items. Their cids look like `C00209#U00786` (one named raw question) or `C00441#S2` (a second item from the whole cluster). Take the part after `#` if it starts with `U`; otherwise use the whole cluster before `#`.
- `final/` also contains `<CH>.dropped.json` files with a different shape. Skip any file with more than one dot in its name.

## Steps

1. Look at the papers first. In each subject's work folder run a short Python listing of `(source_file, paper)` pairs from `all_raw.json` with their counts, and mark the ones whose paper name has no year. Decide a label for each of those files and write them to a JSON file, for example:
   ```json
   {"ENT 2022.pdf": "2022", "ENT Compiled File 23.pdf": "Compiled file 2023"}
   ```
2. Tag the items: `python tools/mcq-kit/scripts/add_years.py work/<subject> labels.json` for each subject. It writes a `years` list into every item in `final/` and prints counts per label and the number of items it could not trace (this must be 0; if not, look at those items' cids).
3. Use this kit's updated files (copy them into the other site's kit if it has an older copy):
   - `tools/mcq-kit/scripts/build_quiz.py` passes `'y': it.get('years', [])` for each question.
   - `tools/mcq-kit/templates/quiz_template.html` has the Years button (`#ypick`), its sheet (`#ysheet`), the filters `inTop` (topics), `inYr` (years) and `inSel` (both), the year sort, the "Asked:" tag, and the `<KEY>_yr_v1` storage key. If a page has no years at all the button stays hidden, so older banks still work.
4. Rebuild each quiz page with the same arguments as before (same title, same storage KEY).
5. Before publishing, prove nothing else changed: load the DATA array from the old and new page and check the id list is identical and every item is identical apart from the new `y` field. Also confirm no em or en dashes in the pages.
6. Test at phone size (375 by 812): pick one year, check the count and that every listed question carries that year; then also pick a topic section and check the count equals the number of questions in both; reload and check both choices are remembered; answer a question; no console errors. Clear the test localStorage afterwards, and make sure you run that in the local tab, not a tab on the live site.
7. Copy the tagged `final/` files into the site's kept data folder (here `tools/data/<subject>/final/`), bump the cache version in `sw.js`, get the owner's go-ahead, run `git remote -v` and confirm it is that site's own repository, then commit and push. After 1 to 3 minutes check the live quiz pages return 200 and contain `id="ypick"`.

## Rules that still apply

- Never change an existing storage key, and never reorder or delete published questions. This feature only adds a field and a new key.
- Never commit books, past papers or `work/`.
- Each site is separate: do not read or copy progress keys or data from another student's site.
