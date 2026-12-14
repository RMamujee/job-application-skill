# Handshake internship application skill for Claude Code

A [Claude Code](https://claude.com/claude-code) skill that finds internships on Handshake and
fills out the applications in your own Chrome browser. You stay in control: Claude shows you
each role and asks yes or no, fills the whole application, and stops on the final page so
that **you** click Submit.

## What it does

1. Searches Handshake for roles that match your preferences and skips anything you have
   already applied to.
2. Opens each job page in your browser, gives you a short digest (pay, dates, location,
   deadline, class-year requirement) and asks one yes/no question.
3. On yes, fills the application on Handshake or on the employer's portal (Workday,
   Greenhouse, iCIMS, Cornerstone, SuccessFactors, UKG): resume upload, a one-page cover
   letter written from your resume, work history cleanup, screening questions.
4. Stops with the final Submit button in view and tells you which answers were judgment
   calls. You review and submit.
5. Logs the application to a tracker (a local CSV, or a Google Sheet if you set one up).

## What it will not do

- Click the final Submit. That is always you.
- Type, choose or store passwords, enter emailed verification codes, or solve CAPTCHAs.
  When a portal needs a new account, Claude types your email and you finish the sign-up.
- Answer factual questions it has no recorded answer for. It asks you once and remembers.
- Write a cover letter or essay when a posting says not to use AI.

## Requirements

- Claude Code with the Claude in Chrome extension connected (`/chrome` inside Claude Code).
- Chrome signed in to your Handshake account.
- Python 3.9+ with PyMuPDF, for the cover letter PDFs.
- Node.js 18+, for the tracker.

## Install

Clone this repository into your Claude Code skills folder so that `SKILL.md` sits at the top
of a folder named `internship-application`:

```bash
# macOS / Linux
git clone <this-repo-url> ~/.claude/skills/internship-application
cd ~/.claude/skills/internship-application
pip install -r requirements.txt
```

```powershell
# Windows
git clone <this-repo-url> "$env:USERPROFILE\.claude\skills\internship-application"
cd "$env:USERPROFILE\.claude\skills\internship-application"
py -m pip install -r requirements.txt
```

Then start Claude Code and say:

> set up the internship application skill

Claude copies `profile.example.md` to `profile.md` and `config.example.json` to
`config.json`, reads your resume, and asks you for the rest. You can also fill both files in
by hand.

## Use

> apply to internships on Handshake

or paste job links:

> internship application: https://app.joinhandshake.com/jobs/1234567

## Your personal files

| File | What it holds | Committed? |
| --- | --- | --- |
| `profile.md` | Your contact details, school, work authorization, demographic answers, resume paths, search preferences | No (git-ignored) |
| `config.json` | Your name and contact line for cover letters, output folder, tracker settings | No (git-ignored) |
| `tracker.csv` | Your application log | No (git-ignored) |

Cover letter PDFs go to the `output_dir` in `config.json`, outside this folder. Every JSON
file in this folder other than the two shipped ones is git-ignored, along with PDFs and Word
files. Keep resumes and service-account keys outside this folder anyway, and check
`git status` before you push a fork.

## Optional: track applications in a Google Sheet

By default applications are logged to `tracker.csv`. To use a Google Sheet instead:

1. Create a sheet with a tab named `Main` and this header row:
   `Company, Role, Location, Date Applied, Status, Last Update, Next Step, Applied Via, Notes`
2. Create a Google Cloud service account, enable the Google Sheets API, and download its JSON
   key to a folder outside this repository.
3. Share the sheet with the service account's email address as an editor.
4. Run `npm install` in this folder.
5. In `config.json`, set `tracker.google_sheet_id` (the long id in the sheet's URL) and
   `tracker.google_service_account_key` (the path to the JSON key).

New applications are inserted at row 2, newest first.

## Scripts

| Command | Purpose |
| --- | --- |
| `node scripts/tracker.js list` | Print every logged company and role |
| `node scripts/tracker.js add row.json` | Log one application; refuses duplicates |
| `python scripts/make_cover_letter.py letter.json` | Render a one-page cover letter PDF |
| `python scripts/merge_pdfs.py out.pdf a.pdf b.pdf` | Merge a resume and letter into one file |

Run them from the skill folder. On Windows use `py` in place of `python`; on macOS and Linux
use `python3` if `python` is not available.

## A note on honesty

The skill fills in what your profile and resume say. Keep them accurate: the application is
submitted in your name, and you are the one who reviews and submits it.
