# Put the site online for a few friends

Status: approved

## Why

Let a few friends use the site on their own phones before any public launch.

## Goals

- Friends can sign up, upload, search and play from a web address.
- Pending and rejected songs cannot be opened by anyone except their uploader
  and the admin.
- No cost.

Not included: public launch, custom domain, password reset, PostgreSQL,
separate file storage.

## Approaches

- **PythonAnywhere free (chosen):** no cost, keeps SQLite, little to change.
  Small space (512 MB) and limited daily computing time.
- **PythonAnywhere paid ($10/month):** more space and a custom domain. Later.
- **Another host plus separate song storage:** grows further, more setup.

## Changes to the code

1. **Settings for a live server:** `DEBUG`, the allowed web address and the
   secret key are read from environment variables. On this computer the site
   keeps working as it does now. Add `STATIC_ROOT` for the stylesheet.
2. **Protected song files:** songs are sent by a page that checks permission
   (approved: anyone; otherwise: uploader or admin). The server must not expose
   the `media` folder directly. It must support partial downloads ("range
   requests"), which iPhones need to play audio.
3. **Upload confirmation:** a required tick box, "I own this song or have
   permission to share it".
4. **Report link:** "Report a stolen song" at the bottom of each page, using a
   public contact address: ahmedmartins2001@gmail.com.

Each change gets automated tests.

## Putting it on PythonAnywhere

The owner creates the account and types any passwords or access keys. The code
comes from the private GitHub repository. The server starts with an empty
database, so a new admin account is created there.

## Risks

- The free site must be renewed monthly or it switches off.
- Anyone who gets the link can sign up.
- No password reset: the admin resets passwords by hand.
- The server's database and songs need their own backups.
