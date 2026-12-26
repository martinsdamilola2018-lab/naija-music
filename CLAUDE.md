# Music streaming site for upcoming Nigerian artists

A website where upcoming Nigerian artists upload their songs, an admin approves
them, and anyone can search for and play them.

## Who I'm working with

The owner is a beginner at app building.

- Explain what you are about to do, and why, in plain English. Define new terms.
- Work on one step of `PLAN.md` at a time, then stop so the owner can try it.
- Give the exact commands to run (Windows) and what they should see.
- Prefer the simplest thing Django already provides over a new library.

## Stack

- Python 3.13
- Django 5.2 (long-term support release)
- SQLite (for now)
- Django templates with plain HTML and CSS. No JavaScript framework.
- The browser's built-in `<audio>` player

## Version 1 scope

1. **Sign up** (plus log in and log out).
2. **Upload a song**: logged-in users only.
3. **Admin approval**: every new song starts as pending. The admin approves or
   rejects it in Django's built-in admin.
4. **Search**: by song title or artist name.
5. **Play**: in the browser.

**Not in Version 1:** payments, subscriptions, downloads, playlists, likes,
comments, follower counts, artist profile pages, social login, email
verification, password reset, mobile app. If asked for one of these, say it is
outside Version 1 and confirm before building it.

## Rules

- Visitors can search and play without an account. Uploading requires one.
- Only **approved** songs appear in search results and listings.
- Uploads are MP3 only, 10 MB maximum. Check both on the server.
- Each song has: title, artist name, audio file, uploader, status
  (pending / approved / rejected), upload date.
- Uploaders can see the status of their own songs.
- Use a custom user model from the very first migration. Changing it later is hard.

## Safety

- Never commit `db.sqlite3`, the `media/` folder (uploaded songs), `.venv/` or
  secret keys.
- Keep Django's CSRF protection on for every form.

## Before going live (not yet)

- Turn `DEBUG` off and read the secret key from an environment variable.
- Uploaded files need proper storage and serving. In development, anyone who
  knows a file's web address can open it, even if the song is not approved.
- Consider moving from SQLite to PostgreSQL.
- Add upload terms (the artist confirms they own the song) and a way to report
  stolen music.

## Commands

Run from the project folder, with the virtual environment active.

```
.venv\Scripts\activate
python manage.py runserver
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py test
```
