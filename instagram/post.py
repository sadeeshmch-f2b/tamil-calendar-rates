"""Posts the day's panchangam to @aaracalendar through Meta's Instagram API.

    python3 post.py check                 who the token belongs to; posts nothing
    python3 post.py caption 2027-01-15    print a day's caption
    python3 post.py due                   exit 0 if today's post is still to be made
    python3 post.py publish <image URL>   post today's image, unless it is already there

The token comes from the INSTAGRAM_TOKEN environment variable (a GitHub secret) and is never printed.
Needs only the standard library.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone

from calendar_day import Day, load, span
from pictures import credit_for

USERNAME = "aaracalendar"
VERSION = "v27.0"
TAGS = "#tamilcalendar #தமிழ்காலண்டர் #பஞ்சாங்கம் #நல்லநேரம் #ராகுகாலம் #panchangam #rahukalam #nallaneram #tamil"


def today() -> date:
    return datetime.now(timezone(timedelta(hours=5, minutes=30))).date()


def first_line(d: Day) -> str:
    """Also how an existing post for the day is recognised, so keep it unique per date."""
    return f"📅 {d.long_date} · {d.weekday}"


def caption(d: Day) -> str:
    lines = [first_line(d), f"🗓 {d.tamil_date}"]
    if d.special:
        lines.append(f"🪔 {' • '.join(d.special)}")
    lines += ["",
              f"🌙 திதி: {d.tithi} ({d.until(d.tithi_end)})",
              f"⭐ நட்சத்திரம்: {d.nakshatra} ({d.until(d.nakshatra_end)})",
              "✅ நல்ல நேரம்: " + ", ".join(span(r) for r in (d.morning, d.evening) if r),
              f"⛔ ராகு காலம்: {span(d.rahu)}",
              f"⛔ எமகண்டம்: {span(d.yamagandam)}",
              f"⛔ குளிகை: {span(d.kuligai)}",
              f"⚠️ சந்திராஷ்டமம்: {d.chandrashtamam} ராசி",
              "",
              "(சென்னை நேரம். உங்கள் ஊரின் நேரம், தங்கம் விலை, விரத நாட்கள் ஆப்பில்.)",
              "📲 இலவச ஆப்: Google Play-இல் \"Aara Tamil Calendar 2027\"",
              # Whoever messages gets the app link from the auto-reply set in Meta Business Suite.
              "💬 ஆப் லிங்க் வேண்டுமா? எங்களுக்கு \"APP\" என்று மெசேஜ் அனுப்புங்கள்.",
              "", TAGS]
    credit = credit_for(d)
    if credit:
        lines += ["", credit]
    return "\n".join(lines)


class ApiError(Exception):
    pass


class Instagram:
    def __init__(self, token: str):
        self.token = token
        # Tokens from Instagram's own login start with IG and work on Instagram's host only.
        self.instagram_login = token.startswith("IG")
        self.base = f"https://graph.{'instagram' if self.instagram_login else 'facebook'}.com/{VERSION}/"

    def call(self, method: str, path: str, **params) -> dict:
        data = urllib.parse.urlencode({**params, "access_token": self.token})
        url = self.base + path
        req = urllib.request.Request(url, data=data.encode(), method="POST") if method == "POST" \
            else urllib.request.Request(f"{url}?{data}")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            # Never show the URL: it holds the token.
            try:
                err = json.load(e).get("error", {})
            except ValueError:
                err = {}
            text = f"{path}: HTTP {e.code}, code {err.get('code')}: {err.get('message', '')} {err.get('error_user_msg', '')}"
            if err.get("code") == 190:
                text += "\nThe token is no longer valid. Make a new one on Meta's page and save it as INSTAGRAM_TOKEN."
            raise ApiError(text.replace(self.token, "***")) from None
        except urllib.error.URLError as e:
            raise ApiError(f"{path}: {e.reason}") from None

    def account(self) -> str:
        """The account's id. Stops if the token is for any account other than ours."""
        if self.instagram_login:
            me = self.call("GET", "me", fields="user_id,username")
            found = {me["username"]: str(me["user_id"])}
        else:
            r = self.call("GET", "me/assigned_instagram_accounts", fields="id,username")
            found = {a["username"]: a["id"] for a in r.get("data", [])}
        if USERNAME not in found:
            raise ApiError(f"This token is not for @{USERNAME}. It can use: {', '.join(found) or 'no account'}.")
        return found[USERNAME]

    def existing(self, account: str, d: Day) -> str | None:
        """Link to the day's post if it is already there."""
        r = self.call("GET", f"{account}/media", fields="caption,permalink", limit=15)
        for m in r.get("data", []):
            if (m.get("caption") or "").startswith(first_line(d)):
                return m.get("permalink", "yes")
        return None

    def publish(self, account: str, d: Day, image_url: str):
        box = self.call("POST", f"{account}/media", image_url=image_url, caption=caption(d))["id"]
        for _ in range(30):
            status = self.call("GET", box, fields="status_code,status")
            if status.get("status_code") == "FINISHED":
                break
            if status.get("status_code") in ("ERROR", "EXPIRED"):
                raise ApiError(f"Instagram refused the image: {status.get('status')}")
            time.sleep(5)
        else:
            raise ApiError("Instagram did not finish reading the image in time.")
        self.call("POST", f"{account}/media_publish", creation_id=box)


def check_image(url: str):
    with urllib.request.urlopen(url, timeout=60) as r:
        kind, size = r.headers.get_content_type(), len(r.read())
    if kind != "image/jpeg" or size > 8_000_000:
        raise ApiError(f"The image is {kind}, {size} bytes; Instagram needs a JPEG under 8 MB.")


def main(argv: list[str]) -> int:
    if argv[:1] == ["caption"]:
        print(caption(load(date.fromisoformat(argv[1]))))
        return 0
    token = os.environ.get("INSTAGRAM_TOKEN", "").strip()
    if not token:
        print("INSTAGRAM_TOKEN is not set.")
        return 2
    try:
        ig = Instagram(token)
        account = ig.account()
        if argv == ["check"]:
            print(f"OK: the token works for @{USERNAME}.")
            return 0
        d = load(today())
        link = ig.existing(account, d)
        if link:
            print(f"Already posted for {d.date}: {link}")
            return 3 if argv == ["due"] else 0
        if argv == ["due"]:
            print(f"To post: {d.date}")
            return 0
        if argv[:1] == ["publish"] and len(argv) == 2:
            check_image(argv[1])
            ig.publish(account, d, argv[1])
            print(f"Posted {d.date}: {ig.existing(account, d) or 'not listed yet'}")
            return 0
    except ApiError as e:
        print(f"::error::{e}" if os.environ.get("GITHUB_ACTIONS") else f"Error: {e}")
        return 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
