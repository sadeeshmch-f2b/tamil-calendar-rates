"""The daily post image: 1080 × 1350 JPEG, drawn by headless Chrome (it shapes Tamil text properly).

    python3 make_image.py 2027-01-15 [days] [folder]

No emoji in the picture: they look different on a Mac and on GitHub's Linux machine.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from html import escape
from pathlib import Path

from PIL import Image, ImageChops

from calendar_day import HERE, MONTHS, Day, load, span
from pictures import picture_for

W, H = 1080, 1350
MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = f"""
@font-face {{ font-family: 'NotoTamil'; src: url('{(HERE / "fonts/NotoSansTamil-VF.ttf").as_uri()}'); font-weight: 100 900; }}
@font-face {{ font-family: 'Roboto'; src: url('{(HERE / "fonts/RobotoFlex-Regular.ttf").as_uri()}'); font-weight: 100 1000; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ width: {W}px; height: {H}px; position: relative; overflow: hidden; background: #6D1212; color: #fff;
       font-family: 'NotoTamil', 'Roboto', sans-serif; text-align: center; -webkit-font-smoothing: antialiased; }}
.photo {{ position: absolute; left: 0; top: 0; width: {W}px; height: 830px; }}
.shade {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(60,5,5,.55) 0, transparent 20%, transparent 38%,
          rgba(74,14,14,.85) 54%, #6D1212 61.4%, #A3260F 100%); }}
.hello {{ position: absolute; top: 34px; left: 0; right: 0; font-size: 46px; font-weight: 800; text-shadow: 0 3px 14px rgba(0,0,0,.9); }}
.text {{ position: absolute; left: 0; right: 0; bottom: 116px; }}
.date {{ font-size: 78px; font-weight: 900; line-height: 1.25; text-shadow: 0 4px 16px rgba(0,0,0,.6); }}
.date b {{ color: #FFD54F; }}
.star {{ font-size: 42px; font-weight: 700; color: #FFE9B8; margin-top: 2px; white-space: nowrap; }}
.star.long {{ font-size: 36px; }}
.special {{ margin: 6px 50px 0; font-size: 42px; font-weight: 800; line-height: 1.4; color: #FFD54F; text-shadow: 0 2px 8px rgba(0,0,0,.4); }}
.special.many {{ font-size: 33px; }}
.special span {{ display: inline-block; }}
.good {{ margin: 20px 110px 0; padding: 12px 20px 16px; border-radius: 40px; background: #FFF8E1; color: #1B5E20;
        font-size: 43px; font-weight: 900; line-height: 1.42; }}
.good small {{ display: block; font-size: 33px; color: #BF360C; }}
.rahu {{ margin-top: 15px; font-size: 37px; font-weight: 800; }}
.foot {{ position: absolute; bottom: 26px; left: 0; right: 0; display: flex; align-items: center; justify-content: center; gap: 18px;
        color: #FFE9B8; font-family: 'Roboto', 'NotoTamil'; font-size: 32px; font-weight: 700; }}
.foot img {{ width: 64px; border-radius: 15px; }}
.foot i {{ font-style: normal; font-size: 26px; opacity: .8; }}
"""


def html(d: Day) -> str:
    picture, greeting = picture_for(d)
    star = f"{d.tamil_date} · {d.nakshatra} · {d.tithi}"
    names = " • ".join(d.special)
    shown = " • ".join(f"<span>{escape(n)}</span>" for n in d.special)  # a name is never split over two lines
    special = f'<div class="special{" many" if len(names) > 42 else ""}">{shown}</div>' if names else ""
    good = "<br>".join(span(r) for r in (d.morning, d.evening) if r)
    return f"""<!doctype html><html lang="ta"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<img class="photo" src="{(HERE / "pictures" / f"{picture}.jpg").as_uri()}"><div class="shade"></div>
<div class="hello">{greeting}</div>
<div class="text"><div class="date"><b>{d.date.day} {MONTHS[d.date.month - 1]} {d.date.year}</b><br>{d.weekday}</div>
<div class="star{" long" if len(star) > 34 else ""}">{escape(star)}</div>{special}
<div class="good"><small>இன்று நல்ல நேரம்</small>{good}</div>
<div class="rahu">ராகு காலம்: {span(d.rahu)}</div></div>
<div class="foot"><img src="{(HERE / "icon.png").as_uri()}">Aara Calendar • @aaracalendar <i>• சென்னை நேரம்</i></div>
</body></html>"""


def chrome() -> str:
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        if shutil.which(name):
            return name
    return MAC_CHROME


def draw(page: Path, folder: Path) -> Image.Image:
    png = folder / "post.png"
    png.unlink(missing_ok=True)
    subprocess.run([
        chrome(), "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=1",
        f"--user-data-dir={folder / 'chrome'}", "--allow-file-access-from-files", "--virtual-time-budget=4000",
        "--run-all-compositor-stages-before-draw",
        f"--window-size={W},{H}", f"--screenshot={png}", page.as_uri(),
    ], check=True, capture_output=True, timeout=120)
    im = Image.open(png).convert("RGB")
    if im.size != (W, H):
        raise SystemExit(f"Chrome made a {im.size} picture, expected {(W, H)}")
    return im


def make(d: Day, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp())
    try:
        page = folder / "post.html"
        page.write_text(html(d), encoding="utf-8")
        # Chrome now and then leaves a square of the picture unpainted. Accept only a picture
        # that comes out exactly the same twice in a row.
        last = draw(page, folder)
        for _ in range(5):
            im = draw(page, folder)
            if ImageChops.difference(im, last).getbbox() is None:
                break
            last = im
        else:
            raise SystemExit("Chrome kept drawing the picture differently.")
        im.save(out, quality=92, subsampling=0)  # Instagram's API takes JPEG only
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    return out


if __name__ == "__main__":
    first = date.fromisoformat(sys.argv[1])
    folder = Path(sys.argv[3] if len(sys.argv) > 3 else "out")
    for i in range(int(sys.argv[2]) if len(sys.argv) > 2 else 1):
        day = first + timedelta(days=i)
        print(make(load(day), folder / f"{day}.jpg"))
