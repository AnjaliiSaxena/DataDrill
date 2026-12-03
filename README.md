# DataDrill

Daily practice website for aspiring data analysts and data scientists. Plain HTML, CSS and JavaScript, with no web framework. Supabase provides accounts and rooms.

## Features
- 100 datasets, each with 10 questions in SQL, Python, Power BI DAX and Excel (4 Easy, 4 Medium, 2 Advanced)
- One Check per question: 1 point if correct, 0 if wrong. Hints and solutions
- Practice spreadsheet and Excel export
- Statistics and Machine Learning worked examples with Python code
- 100 Domain Knowledge topics and 100 Tech Words topics
- Day 1 at signup, streak calendar, 3-line menu
- Email login, names, 20 avatars, individual and group rooms with scores

## Folders
| Path | What it holds |
|---|---|
| `src/` | All source code. Edit files here |
| `supabase/` | Database setup scripts, plus test SQL |
| `dist/site/` | The built full website. Upload this folder |
| `dist/page.html` | Built practice-only page, without accounts. It has no html or head wrapper |

## Source files
| File | Purpose |
|---|---|
| `body.html`, `app.css` | Page layout and styles |
| `app.js` | Practice screens, menu, scoring, export, daily lessons |
| `engines.js` | Runs SQL and Python, evaluates DAX and Excel, checks answers |
| `data.js`, `questions.js` | Dataset 1 and its questions |
| `generator.js`, `bank.js` | Datasets 2 to 100 and the question bank |
| `analysis.js` | Statistics and Machine Learning examples |
| `learning.js`, `lessons_*.js` | Daily lessons |
| `streak.js` | Day count, calendar and streak |
| `account.js`, `account.css`, `avatars.js` | Login, profile, rooms and avatars |

`outputs.json` holds the saved results shown under the Statistics and ML code.

## Run it
1. To go online with login and rooms, follow `SETUP.md`.
2. To try it on your computer after building, run `python3 -m http.server 8000 --directory dist/site`, then open `http://localhost:8000`. With a blank `config.js`, choose "Preview without an account". An internet connection is needed because the SQL, Python, Excel and login libraries load from public CDNs.

## Change and rebuild
Edit files in `src/`, then run `python3 build.py` (on Windows the command may be `python`). It rewrites `dist/page.html` and `dist/site/index.html`. It does not overwrite `dist/site/config.js`. Do not edit the built HTML by hand.

### Add or edit a lesson
Each topic starts with `## Title`. Each concept is one line: `term | what it means | example`. Do not use `|` or backticks inside the text, and avoid backslashes. A new lesson file must also be listed in `build.py`.

### Update Statistics and ML results
Needed only if the datasets or example code change. Install pandas, numpy, scipy and scikit-learn, then run `node export.js` followed by `python3 run_snippets.py`, then rebuild.

## Tests
Run `npm install` first.

- `npm test`: checks the reference solutions for all datasets. This checks that solutions run in this site's checkers, not in real Excel or Power BI.
- Browser tests need Python Playwright (`pip install playwright`, then `playwright install chromium`).
  - `python3 days_test.py`: signup days, lessons and menu
  - `python3 streak_test.py`: streak calendar
- `python3 e2e.py`: login, rooms and scores. It was written for a Linux test machine: run as root, with PostgreSQL 16 in `/usr/lib/postgresql/16/bin`. It uses `mock.js` in place of Supabase.
- `learn.py` and `menuhelp.py` are helpers used by these tests.
- `supabase/test.sql` and `supabase/test_streak.sql` are for a throwaway local database only. Never run them in your real project.

## Known limits
- Login, email, rooms and streak have not been tested on a live Supabase project or hosted site.
- Answers are checked in the browser, so a skilled user could fake a score and can see the solutions in the code.
- DAX and Excel use the site's own evaluators, which cover a subset of functions.
- Python is plain Python in the browser, without pandas.
- Lessons were mostly written from AI model knowledge and have not been checked one by one against sources. Review them before a public launch, especially finance, health, insurance, legal, tax and data protection topics.
- Individual practice progress is saved only in the browser.

## Security
Put only the Supabase **publishable** key in `config.js`. Never add a secret or service_role key to any file in this project.
