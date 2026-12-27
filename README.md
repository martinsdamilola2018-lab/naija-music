# Naija Music

A website where upcoming Nigerian artists upload songs, an admin approves them,
and anyone can search for and play them. Built with Django 5.2 and SQLite.

## What you need

- Windows
- Python 3.13
- Git, if you are copying the project from a repository

## First-time setup

Open PowerShell in the project folder and run these one at a time.

```
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
```

The last command creates your admin account. The password does not show while
you type it.

## Run the site

```
.\.venv\Scripts\python.exe manage.py runserver
```

- Site: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

Press Ctrl + C to stop.

## How it works

1. An artist signs up and uploads an MP3 (10 MB maximum).
2. The song is **pending**. The artist can see its status under **My songs**.
3. The admin opens **Songs** in the admin, listens, selects songs, then chooses
   **Approve selected songs** or **Reject selected songs** and clicks **Go**.
4. Approved songs appear on the home page, where anyone can search and play.

## Run the tests

```
.\.venv\Scripts\python.exe manage.py test
```

The last lines should include `OK`.

## Not ready to go online yet

This setup is for your own computer. Before putting it on the internet:

- Turn `DEBUG` off and read the secret key from an environment variable.
- Set up proper file storage. For now, anyone who knows a file's web address can
  open it, even if the song is not approved.
- Consider moving from SQLite to PostgreSQL.
- Add upload terms (the artist confirms they own the song) and a way to report
  stolen music.

`db.sqlite3`, `media/` (uploaded songs) and `secret_key.txt` are not saved in
Git. Back them up separately.
