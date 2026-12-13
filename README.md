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
4. Add environment variables: SECRET_KEY (a long random string); optional EMAIL_HOST_USER and EMAIL_HOST_PASSWORD (Gmail app password).
5. Deploy (or Redeploy after adding the database). Each deploy runs `python manage.py migrate` automatically.
6. Create your admin account from your PC against the online database (Command Prompt):
       set "DATABASE_URL=<paste the connection string from the database page>"
       python manage.py createsuperuser
7. Open https://<your-project>.vercel.app and log in. Make OSO accounts staff in /admin/ (Users > Staff status).

## Campus map
The map is the official Master Development Plan image at core/static/core/campus-map.png (shown unchanged). The 29 locations come from core/campus.py (MAP_LOCATIONS).

## Things you can change
- campusfind/settings.py: SCHOOL_EMAIL_DOMAIN, DESK_NAME, CAMPUS_NAME, MATCH_THRESHOLD (55), CLAIMED_VISIBLE_HOURS (24)
- core/campus.py: categories, colors and the 29 campus locations
- core/matching.py: the score (category 25, words 35, color 15, location 15, timing 10)

## Real emails
    EMAIL_HOST_USER=yourgmail@gmail.com
    EMAIL_HOST_PASSWORD=<Gmail App Password>
