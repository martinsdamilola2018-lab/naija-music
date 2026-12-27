# Go Online for Friends Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the site safe to put on PythonAnywhere's free plan for a few friends.

**Architecture:** Settings read environment variables, with today's values as the
local defaults. Songs are served only by a Django view that checks permission.
Then deploy from the private GitHub repository.

**Tech Stack:** Python 3.13, Django 5.2, SQLite, Django templates. No new packages.

**Spec:** docs/superpowers/specs/2026-12-27-go-online-friends-design.md

## Global Constraints

- The owner is a beginner: explain in plain English, one task at a time, then stop.
- No new libraries, no JavaScript framework, CSRF protection stays on.
- Never commit `db.sqlite3`, `media/`, `.venv/` or `secret_key.txt`.
- Commit only when the owner says "commit".
- The owner types every password and access key.
- Tests: `.venv\Scripts\python.exe manage.py test`, expected `OK`.

## Review Focus

- iPhone playback asks for `bytes=0-1`: answer 206 with 2 bytes (Task 1).
- A broken or impossible `Range` header: 200 or 416, never a crash (Task 1).
- A song whose file is missing from disk: 404, never a crash (Task 1).
- Someone types a `/media/...` address on the live site: 404 (Task 1).
- `DJANGO_DEBUG=0` must really turn debug off, not count as "set, so on" (Task 3).

---

### Task 1: Protected song files

**Files:** Modify `songs/views.py`, `songs/urls.py`, `songs/admin.py`,
`config/urls.py`, `templates/home.html`, `songs/tests.py`

**Interfaces:** Produces `serve_song(request, pk: int) -> HttpResponse`, URL name
`song_audio`, path `songs/<int:pk>/audio/`.

- [ ] **Step 1: Write failing tests** (`SongFileTests`, audio bytes `b'ID3 test audio'`)
  - approved song, visitor: 200, `Content-Type: audio/mpeg`, `Accept-Ranges: bytes`, body equals the file
  - pending and rejected, visitor and other user: 404
  - pending, uploader and staff: 200
  - `Range: bytes=0-1`: 206, body `b'ID'`, `Content-Range: bytes 0-1/14`
  - `bytes=4-`: 206, body `b'test audio'`; `bytes=-5`: 206, body `b'audio'`
  - `bytes=100-`: 416, `Content-Range: bytes */14`; `bytes=abc`: 200
  - file deleted from disk: 404
  - `GET /media/<song.audio.name>`: 404
  - home page and admin list contain the `song_audio` URL, not `audio.url`
- [ ] **Step 2:** Run tests, expect failures (`song_audio` not found).
- [ ] **Step 3: Implement** `serve_song`. 404 unless approved, uploader or staff.
  Set `Cache-Control: private`. Remove `static(settings.MEDIA_URL, ...)` from
  `config/urls.py`. Point both players at `song_audio`. In the admin, use a plain
  `forms.FileInput` for `audio` so it shows no dead file link.
- [ ] **Step 4:** Update old tests that expect `audio.url`; run all tests, expect `OK`.
- [ ] **Step 5:** Owner checks an approved song plays; a pending one opens only when logged in.

### Task 2: Ownership tick box and report link

**Files:** Modify `songs/forms.py`, `templates/base.html`, `static/style.css`, `songs/tests.py`

**Interfaces:** Produces form field `owns_rights` (required `BooleanField`, not saved).

- [ ] **Step 1: Write failing tests**
  - upload without `owns_rights`: no `Song` created, page shows "This field is required."
  - upload page shows "I own this song or have permission to share it"
  - home page contains "Report a stolen song" and `mailto:ahmedmartins2001@gmail.com`
- [ ] **Step 2:** Run, expect failures.
- [ ] **Step 3: Implement** the field, and a footer link with subject `Report a stolen song`.
- [ ] **Step 4:** Add `owns_rights='on'` to older upload tests; run all, expect `OK`.
- [ ] **Step 5:** Owner tries an upload with the box unticked, then ticked.

### Task 3: Live-server settings

**Files:** Modify `config/settings.py`, `.gitignore`; Create `config/tests.py`

**Interfaces:** Produces environment variables `DJANGO_DEBUG` (`0` = off, default
on), `DJANGO_ALLOWED_HOSTS` (comma separated, default empty),
`DJANGO_SECRET_KEY` (default: `secret_key.txt`); `STATIC_ROOT = BASE_DIR / 'staticfiles'`.

- [ ] **Step 1: Write failing tests** that load settings in a subprocess
  - no variables: `DEBUG` is True
  - `DJANGO_DEBUG=0`: `DEBUG` False, `SESSION_COOKIE_SECURE` and `CSRF_COOKIE_SECURE` True
  - `DJANGO_ALLOWED_HOSTS="a.example, b.example"`: `['a.example', 'b.example']`
  - `DJANGO_SECRET_KEY=abc`: `SECRET_KEY == 'abc'`
- [ ] **Step 2:** Run, expect failures.
- [ ] **Step 3: Implement**; add `staticfiles/` to `.gitignore`.
- [ ] **Step 4:** Run all tests, expect `OK`; `manage.py collectstatic --noinput` succeeds.

### Task 4: Put it on PythonAnywhere

**Files:** Create `DEPLOY.md`

- [ ] **Step 1:** Check PythonAnywhere's current help pages (Python versions, Django
  setup, private GitHub cloning, static files) and write `DEPLOY.md` from them.
- [ ] **Step 2:** Owner commits and pushes.
- [ ] **Step 3:** Owner creates the account, clones the repository, installs
  requirements, sets the variables in the WSGI file, runs `migrate`,
  `createsuperuser`, `collectstatic`. Map `/static/` only, **never `/media/`**.
- [ ] **Step 4:** On a phone: sign up, upload, approve, search, play. A wrong
  address shows a plain "Not Found" page, not a debug page.
