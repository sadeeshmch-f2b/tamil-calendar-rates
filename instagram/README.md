# Daily Instagram post for @aaracalendar

Each morning about 6:00 a GitHub Actions job (`.github/workflows/instagram.yml`) draws the day's
panchangam for Chennai and posts it with a caption.

- `calendar_day.py` — the day's data and times, same rules as the app
- `make_image.py` — the picture: `python3 make_image.py 2027-01-15 7 out` makes a week of samples
- `pictures.py` — which picture and greeting go on which day, and the pictures' sources and licences
- `post.py` — caption and Meta's API: `python3 post.py caption 2027-01-15`

## Settings (repository → Settings → Secrets and variables → Actions)

- Secret `INSTAGRAM_TOKEN`: the access token from Meta's page for the app "Aara Calendar Poster".
  Never put it in a file here: this repository is public.
- Variable `INSTAGRAM_LIVE`: `yes` turns the daily post on; anything else turns it off.

## By hand

Actions → instagram → **Run workflow**: `check` tests the token and makes the image without posting;
`post` posts today's image now, unless it is already there.

## Yearly

Needs the year's file in `../panchangam/`, the same one the app downloads.

If a run fails, GitHub emails the repository's owner. "Token is no longer valid" means: make a new
token on Meta's page and replace the secret.

Fonts: Noto Sans Tamil and Roboto Flex, both under the SIL Open Font License 1.1 (https://openfontlicense.org).
