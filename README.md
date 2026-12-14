# CampusFind (Vercel edition)

Same site as CampusFind, but built for Vercel: it uses a Postgres database (set through DATABASE_URL)
and keeps the photos inside that database, because Vercel has no permanent disk.
Without DATABASE_URL it falls back to a local SQLite file, so it still runs on your PC.

## Run it on your computer (Windows, Command Prompt, inside this folder; you should see manage.py here)
    python -m venv venv
    venv\Scripts\activate
    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py seed_demo         (optional sample items)
    python manage.py runserver

## Put it on Vercel
1. Put these files in a GitHub repository (manage.py must be at the top level of the repo).
2. vercel.com > Add New > Project > import the repository. Vercel detects Django by itself.
3. Add a Postgres database (Storage tab, or while importing). Vercel then sets DATABASE_URL.
4. Add environment variables: SECRET_KEY (a long random string); EMAIL_HOST_PASSWORD (the App Password of officialcampusfind.bsu@gmail.com; emails are sent from that account).
5. Deploy (or Redeploy after adding the database). Each deploy runs `python manage.py migrate` automatically.
6. Create your admin account from your PC against the online database (Command Prompt):
       set "DATABASE_URL=<paste the connection string from the database page>"
       python manage.py createsuperuser
7. Open https://<your-project>.vercel.app and log in. Make OSO accounts staff in /admin/ (Users > Staff status).

## Campus map
The map is the official Master Development Plan image at core/static/core/campus-map.png (shown unchanged). The 20 locations come from core/campus.py (MAP_LOCATIONS): each has a name and the x, y pixel position of its printed number on the image (1750 x 1999). The Campus map page puts a clickable ring on each printed number. Scroll to zoom, drag to move. Selecting a ring shows the items reported there and links to report a lost or found item at that spot. If you replace the image, update the x, y values (and MAP_W / MAP_H). Locations 21-29 of the old map are kept in LEGACY_LOCATIONS so older reports still display.

## Accounts and Found it
- Password boxes have a show/hide eye. "Forgot your password?" on the login page emails a reset link (valid 1 hour, PASSWORD_RESET_TIMEOUT). It needs the email settings below to send real emails.
- Every item in Browse opens a details page. On a missing-item report, "Found it" emails the person who posted it (with the finder's name and school email as reply-to). One notice per person per item. This adds a table, created by the automatic migrate on deploy.

## Things you can change
- campusfind/settings.py: SCHOOL_EMAIL_DOMAIN, DESK_NAME, CAMPUS_NAME, MATCH_THRESHOLD (55), CLAIMED_VISIBLE_HOURS (24), REPORT_LIMIT (5) and REPORT_WINDOW_MINUTES (10)
- Reports: a photo is optional for missing items and required for found items. A user cannot open a second report of the same kind with the same item name and category while the first is still open, and is limited to REPORT_LIMIT new reports per REPORT_WINDOW_MINUTES.
- The old "private detail" field is no longer used. Its database column is kept so no data is lost.
- core/campus.py: categories, colors and the 29 campus locations
- core/matching.py: the score (category 25, words 35, color 15, location 15, timing 10)

## Real emails
    EMAIL_HOST_USER=officialcampusfind.bsu@gmail.com   (optional, this is the default)
    EMAIL_HOST_PASSWORD=<Gmail App Password>
