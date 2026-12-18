# Job application skill for Claude Code

A [Claude Code](https://claude.com/claude-code) skill that finds jobs and internships and fills out
the applications in your own Chrome browser. You stay in control: Claude shows you each role
and asks yes or no, fills the whole application, and stops on the final page so that **you**
click Submit.

It is not tied to one job site. It searches the sources you list (Handshake if your school
uses it, LinkedIn, company career pages, any other board you are signed in to) and it also
works from links you paste. It handles whatever kind of role you tell it you want: full-time,
part-time, internships, co-ops.

## What it does

1. Searches your job sources for roles that match your preferences and skips anything you
   have already applied to.
2. Opens each posting in your browser, gives you a short digest (pay, dates, location,
   deadline, eligibility requirements) and asks one yes/no question.
3. On yes, fills the application on the job site or on the employer's portal: resume upload,
   a one-page cover letter written from your resume, work history cleanup, screening
   questions. It carries notes for Workday, Greenhouse, iCIMS, Cornerstone, SuccessFactors
   and UKG, and works through other portals step by step.
4. Stops with the final Submit button in view and tells you which answers were judgment
   calls. You review and submit.
5. Logs the application to `tracker.csv`, which opens in Excel or any spreadsheet app.

## What it will not do

- Click the final Submit. That is always you.
- Type, choose or store passwords, enter emailed verification codes, or solve CAPTCHAs.
  When a portal needs a new account, Claude types your email and you finish the sign-up.
- Answer factual questions it has no recorded answer for. It asks you once and remembers.
- Write a cover letter or essay when a posting says not to use AI.
- Work around a site that blocks automated use.

## Requirements

- Claude Code, with the Claude in Chrome extension installed and connected (type `/chrome`
  inside Claude Code).
- Chrome, signed in to the job sites you want to use.
- Python 3.9 or newer. Setup finds it for you, and on Windows offers to install it if it is
  missing. One Python package (PyMuPDF) is installed during setup for the cover letter PDFs.
- Your resume as a PDF file.

Nothing else: no Node.js, no API keys, no cloud accounts.

## Install on Windows

**Easiest: let Claude do it.** Open Claude Code and paste:

> Clone https://github.com/RMamujee/job-application-skill into my Claude Code skills
> folder as `job-application` (that is `.claude\skills\job-application` in my
> user folder), then read its SKILL.md and do the first-run setup with me.

**Or by hand,** in PowerShell:

```powershell
git clone https://github.com/RMamujee/job-application-skill "$env:USERPROFILE\.claude\skills\job-application"
```

No git? Use **Code > Download ZIP** on GitHub and extract it so that `SKILL.md` sits directly
inside `C:\Users\<you>\.claude\skills\job-application`.

Then restart Claude Code and say:

> set up the job application skill

### What setup does

Claude walks you through it and asks before installing anything:

1. Finds a working Python (offers to install one if there is none).
2. Creates your personal files `profile.md` and `config.json` from the examples, and installs
   PyMuPDF if it is missing.
3. Reads your resume PDF, pre-fills your profile from it, and asks you for the rest: contact
   details, education, the kind of role you want, work authorization, standard answers,
   which job sites to search.
4. Checks that Chrome is connected.
5. Runs a self-check and repeats until every line says `OK`.

You can run the self-check yourself at any time from the skill folder:

```powershell
py scripts\check_setup.py
```

### macOS and Linux

The skill has only been tested on Windows. The same steps should work with the skills folder
at `~/.claude/skills/job-application` and `python3` in place of `py`.

## Use

> apply to jobs

or paste job links:

> job application: https://example.com/careers/jobs/1234567

## Your personal files

| File | What it holds | Committed? |
| --- | --- | --- |
| `profile.md` | Your contact details, education, the kind of role you want, work authorization, demographic answers, resume paths, job sources and search preferences | No (git-ignored) |
| `config.json` | Your name and contact line for cover letters, output folder, tracker file | No (git-ignored) |
| `tracker.csv` | Your application log | No (git-ignored) |

Everything stays on your computer. Cover letter PDFs go to the `output_dir` in `config.json`
(your Downloads folder by default). JSON, CSV, Excel, PDF, Word and image files in this
folder, and any copy of `profile.md`, are git-ignored (the shipped examples excepted). Keep resumes outside this folder anyway, and check
`git status` before you push a fork.

## Scripts

Claude runs these for you; they are listed here in case you want to use them directly.

| Command | Purpose |
| --- | --- |
| `py scripts\check_setup.py` | Check that everything is ready; add `--init` to create your personal files |
| `py scripts\tracker.py list` | Print every logged company and role |
| `py scripts\tracker.py add row.json` | Log one application; refuses duplicates |
| `py scripts\make_cover_letter.py letter.json` | Render a one-page cover letter PDF |
| `py scripts\merge_pdfs.py out.pdf a.pdf b.pdf` | Merge a resume and letter into one file |

If `py` is not found, use `python` (or `python3` on macOS and Linux).

## Troubleshooting

- **"Python was not found" or the Microsoft Store opens:** that `python` is a placeholder,
  not Python. Run `winget install -e --id Python.Python.3.12`, or install Python from
  python.org with "Add python.exe to PATH" ticked, then restart Claude Code.
- **`config.json is not valid JSON`:** write Windows paths with forward slashes,
  `C:/Users/you/Downloads`, not backslashes.
- **`cannot read` or `cannot write ... tracker.csv`:** the file is open in Excel. Close it and try again.
- **Claude says the browser tools are missing:** install the Claude in Chrome extension,
  then type `/chrome` in Claude Code.
- **Claude does not recognise the skill:** check that `SKILL.md` is directly inside
  `.claude\skills\job-application` (not one folder deeper), then restart Claude Code.

## Being a good applicant

The skill fills in what your profile and resume say. Keep them accurate: every application
is submitted in your name, and you are the one who reviews and submits it. You are also
responsible for how you use your accounts, so check that the job sites you use allow
assisted applying before you point the skill at them.

## License

MIT. See [LICENSE](LICENSE).
