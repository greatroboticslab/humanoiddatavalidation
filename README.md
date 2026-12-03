# MTSU Task Validation

Checks whether the tasks extracted from YouTube farming videos **match what is going on in each video** at their
timestamps. For every subtask it looks at frames from that subtask's time range and reads what is said there, asks an
LLM whether they match, and suggests the correct task (and the correct time) when they don't. A web dashboard runs
the validations and lets you review the results while watching the videos.

The task files are in `data/`, one `<video_id>.json` per video.

![Dataset tab](docs/screenshots/01-dataset.png)

## Quick start

### Windows

**Option 1: one click.** Double-click **`run_windows.bat`**.

- **First run:** it finds Python 3.10–3.14 (or installs Python 3.12 with winget), creates `venv\`, installs
  `requirements.txt`, and creates `.env` from `.env.example`. Notepad opens: fill in the `LLM_*` settings, save, close.
- **Later runs:** it starts straight away and opens http://127.0.0.1:8765.
- **Stop:** close the window.

**Option 2: by hand.** Needs Python 3.10–3.14. In a terminal (Command Prompt or PowerShell) in the project folder:

```bat
python -m venv venv
venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

Fill in the `LLM_*` settings in `.env`, then start the dashboard:

```bat
venv\Scripts\python dashboard\app.py --open
```

`--open` opens http://127.0.0.1:8765 in the browser. Later runs need only this last command. Stop: Ctrl+C.

### Linux (Docker)

```bash
cp .env.example .env        # fill in the LLM_* settings
docker compose up -d        # the first start builds the image
```

Open http://localhost:8765. Logs: `docker compose logs -f`. Stop: `docker compose down`. After updating the code:
`docker compose up -d --build`.

## Settings (`.env`)

| Setting | What it is |
|---|---|
| `LLM_PROVIDER`, `LLM_URL`, `LLM_API_KEY`, `LLM_MODEL` | The LLM: a local OpenAI-compatible server (vLLM, LM Studio, Ollama), OpenAI, or Anthropic (Claude). The model must accept images |
| `DASHBOARD_PORT` | Dashboard port, default 8765 |
| `WHISPER_MODEL` | Local speech-to-text model: `tiny` / `base` / `small` / `medium` |
| `TRANSCRIPTS_DIR` | Optional: existing Whisper transcripts |
| `YT_COOKIES_FROM_BROWSER`, `YT_COOKIES` | Optional: sign in to YouTube (browser login or a cookies.txt) if it blocks downloads with "confirm you're not a bot" |

## Validating

1. On the **Dataset** tab, select videos (tick cards, **Select all not validated**, **20-video sample** or **Random 20**) and click **Validate**.
   Jobs run in the background on the **Jobs** tab. For each video it:
   - reads the YouTube title, description and chapters;
   - downloads the video (360p, with sound) once;
   - for every subtask, takes a frame about every 5 s inside its time range (4–12 frames) and the words said in that
     same window (local Whisper speech-to-text);
   - asks the LLM whether what is shown and said there **matches the subtask** (yes / partly / no), with **the correct
     subtask** and, if it is said at another time, **the correct time**;
   - gives the video one verdict: **Matches · Partly matches · Does not match · Unavailable**.
2. Open a video to review it: each subtask shows its frames, what was said, the result and the correction. Mark
   subtasks ✓/✗ and accept or edit corrections. Everything saves automatically.
3. **Output:** every validated video gets a corrected task file, `output/tasks/<video_id>.json`, in the same format
   as `data/`: wrong subtasks get the correct text or time (your corrections win), with the original kept next to
   it. **Export CSV** gives one row per video with the verdict, reasons, corrections and your answers.

If YouTube asks this computer to slow down ("confirm you're not a bot"), the jobs wait and retry by themselves
(after 15, 30, then 60 minutes); signing in to YouTube (`YT_COOKIES_FROM_BROWSER` or `YT_COOKIES`) avoids it.

Command line: `python -m validator validate --sample 20` (see `validator/README.md`).

## Sharing the results for review

A reviewer can open the same dashboard, with every verdict, frame, transcript and correction, without an LLM server
and without the downloaded videos (the player streams from YouTube).

1. When validation is finished, free the disk with **Delete local videos** on the Dataset tab (not "Delete videos +
   frames": the reviewer needs the frames).
2. Zip the project, leaving out your settings, downloads and job queue (run in the folder that contains
   `MTSU-Validation`):

   ```bash
   zip -r MTSU-Validation-review.zip MTSU-Validation -x "MTSU-Validation/.env" "MTSU-Validation/.git/*" \
     "MTSU-Validation/work/videos/*" "MTSU-Validation/work/audio/*" "MTSU-Validation/work/models/*" \
     "MTSU-Validation/work/huggingface/*" "MTSU-Validation/work/queue.json" "MTSU-Validation/work/dashboard.pid" \
     "*/__pycache__/*"
   ```

   Never include `.env` (LLM address and key) or `work/queue.json` (it would start your queued jobs on their PC).
3. The reviewer unzips it and starts the dashboard as in [Quick start](#quick-start): `run_windows.bat` on Windows
   (when Notepad opens `.env`, just close it: no LLM is needed to review) or `docker compose up -d` on Linux/macOS,
   then opens http://127.0.0.1:8765. They should not click **Validate** / **Re-validate** (that needs an LLM).
4. Their ✓/✗ marks, corrections and notes save on their PC (`work/reviews.json`, `output/tasks/`). **Export CSV** on
   the Dataset tab gives one file with the validator's verdicts and their answers, to send back.

## Screenshots

### Dataset

Every video in `data/` as a card with its verdict badge, task and subtask counts. Filter, search by title or ID, and
see how much disk the downloaded videos use (**Local storage**).

![Dataset tab](docs/screenshots/01-dataset.png)

### Selecting videos to validate

Tick cards (or use **Select page**, **Select all not validated** (every video without a verdict; ones already queued are not queued twice), **20-video sample**, **Random 20**). The bar at the bottom starts the
validation (**Validate N**), with options to re-validate or delete the videos afterwards, and exports the selection
as CSV.

![Dataset with three videos selected](docs/screenshots/02-dataset-selected.png)

### Video page

Click a card to open a video: the YouTube player, the dataset title, the **Validation** panel (verdict and
**Validate** / **Re-validate** button) and **Your review** (does the task list make sense? plus notes).

![Video page](docs/screenshots/03-video-detail.png)

### Opening a task

Below the player is the **Task Tree**: every task (T1, T2, …) with its subtasks and their time ranges. Clicking a
timestamp highlights that subtask and plays that moment in the player (here subtask 2.2 at 0:26). Use ✓ / ✗ to
mark each task or subtask as right or wrong. After validation, each subtask also shows its frames, what was said,
the match result (green / amber / red) and the suggested correction with **Use as correction**.

![Task tree with subtask 2.2 opened](docs/screenshots/04-task-opened.png)

### Jobs

Validations run here in the background, two videos at a time. Each job shows its status (queued, running, done,
failed, stopped) and can be cancelled, retried or removed; jobs continue after a restart. Tick jobs (or **Select
all**) and click **Stop**: queued jobs leave the queue, and running ones stop within seconds at their next step
(nothing half-done is saved). A stopped job can be retried later.

![Jobs tab](docs/screenshots/05-jobs.png)

### How it works

A built-in page with the full validation flow: the evidence collected, what the LLM decides, how the verdict is
computed, and what each verdict and per-subtask result means.

![How it works tab](docs/screenshots/06-how-it-works.png)

## Project layout

```
run_windows.bat        start on Windows
docker-compose.yml     start on Linux / Docker
requirements.txt       Python packages
.env.example           settings template (copy to .env)

data/                  input: the task files that are validated, one <video_id>.json per video
output/                output: corrected task files (output/tasks/) and validation.csv / .html (not in git)
validator/             the validation engine (see validator/README.md)
  sources/               collecting the evidence: YouTube info, video and frames, speech
  checks/                judging: exact rules, pre-check, per-subtask check, verdict
  llm/                   LLM client, one provider per API, and every prompt
dashboard/             web dashboard: Flask app.py + static/ (HTML, CSS, JavaScript)
tests/                 offline tests and planted-error self-tests (with their latest results)
docs/screenshots/      dashboard screenshots used in this README
scripts/               stop_dashboard.ps1
work/                  working files: downloads, frames, transcripts, intermediate results, reviews (not in git)
```
