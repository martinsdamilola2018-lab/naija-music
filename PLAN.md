# Version 1 plan

Do one step at a time. A step is finished when its "Check" works.

## 1. Set up the project
Create a virtual environment (a private box for this project's packages),
install Django 5.2, create the project and a `songs` app, add a custom user
model, start Git, add `.gitignore` and `requirements.txt`.
**Check:** `python manage.py runserver` shows Django's welcome page.

## 2. Sign up, log in, log out
Build the sign-up form and login pages with Django's built-in accounts system,
plus a simple base page with a menu.
**Check:** you can create an account, log out and log back in.

## 3. The Song model
Describe a song in code (title, artist name, file, uploader, status, date) and
create its database table.
**Check:** you can add a song by hand in the admin site.

## 4. Upload a song
An upload form for logged-in users, with the MP3 and 10 MB checks, and a
"My songs" page showing each song's status.
**Check:** an MP3 uploads as "pending". A photo or a huge file is refused.
A logged-out visitor is sent to the login page.

## 5. Admin approval
Set up the admin list: filter by status, listen to the song, approve or reject
several at once.
**Check:** you approve a song and "My songs" shows "approved".

## 6. Search and play
A home page listing approved songs, a search box for title or artist, and an
audio player on each result.
**Check:** an approved song is found and plays. Pending and rejected songs never
show up.

## 7. Test and tidy
Automated tests for the important rules (who can upload, what files are
accepted, what appears in search), basic styling that works on a phone screen,
and a README explaining how to run the site.
**Check:** `python manage.py test` passes, and the whole journey works: sign up,
upload, approve, search, play.

Putting the site online comes after Version 1.
