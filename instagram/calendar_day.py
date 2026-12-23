"""One day's panchangam for Chennai, with the same rules as the app.

Ported from the app's Kotlin: astro/SunTimes.kt, DayPeriods.kt, Gowri.kt (simple நல்ல நேரம்),
data/Panchangam.kt and data/TamilNames.kt. If one of those changes, change it here too.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from math import acos, asin, cos, floor, pi, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAT, LON = 13.0827, 80.2707  # Chennai, as in the app
IST = timedelta(hours=5, minutes=30)  # all times below are naive IST

MONTHS = ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்",
          "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"]
TAMIL_MONTHS = ["சித்திரை", "வைகாசி", "ஆனி", "ஆடி", "ஆவணி", "புரட்டாசி",
                "ஐப்பசி", "கார்த்திகை", "மார்கழி", "தை", "மாசி", "பங்குனி"]
WEEKDAYS = ["திங்கட்கிழமை", "செவ்வாய்க்கிழமை", "புதன்கிழமை", "வியாழக்கிழமை",
            "வெள்ளிக்கிழமை", "சனிக்கிழமை", "ஞாயிற்றுக்கிழமை"]  # Monday first
NAKSHATRAS = ["அசுவினி", "பரணி", "கார்த்திகை", "ரோகிணி", "மிருகசீரிடம்", "திருவாதிரை", "புனர்பூசம்",
              "பூசம்", "ஆயில்யம்", "மகம்", "பூரம்", "உத்திரம்", "அஸ்தம்", "சித்திரை", "சுவாதி",
              "விசாகம்", "அனுஷம்", "கேட்டை", "மூலம்", "பூராடம்", "உத்திராடம்", "திருவோணம்",
              "அவிட்டம்", "சதயம்", "பூரட்டாதி", "உத்திரட்டாதி", "ரேவதி"]
RAASIS = ["மேஷம்", "ரிஷபம்", "மிதுனம்", "கடகம்", "சிம்மம்", "கன்னி",
          "துலாம்", "விருச்சிகம்", "தனுசு", "மகரம்", "கும்பம்", "மீனம்"]
TITHIS = ["பிரதமை", "துவிதியை", "திருதியை", "சதுர்த்தி", "பஞ்சமி", "சஷ்டி", "சப்தமி",
          "அஷ்டமி", "நவமி", "தசமி", "ஏகாதசி", "துவாதசி", "திரயோதசி", "சதுர்த்தசி"]

# Which eighth of the daytime, Monday first.
RAHU = [2, 7, 5, 6, 4, 3, 8]
YAMAGANDAM = [4, 3, 2, 1, 7, 6, 5]
KULIGAI = [6, 5, 4, 3, 2, 1, 7]
# Daytime Gowri: 1 = good (அமிர்தம், உத்தி, லாபம், தனம், சுகம்), 0 = avoid (சோரம், ரோகம், விஷம்). Monday first.
GOWRI_GOOD = ["10011101", "01110101", "11100110", "11011001", "10101011", "01010111", "11011100"]

SAME = {"மே தினம்": "உழைப்பாளர் தினம்"}  # holiday name -> the festival name for the same day


def tithi(i: int) -> str:
    if i == 15:
        return "பௌர்ணமி"
    if i == 30:
        return "அமாவாசை"
    return f"வளர்பிறை {TITHIS[i - 1]}" if i < 15 else f"தேய்பிறை {TITHIS[i - 16]}"


def clock(t: datetime) -> str:
    h = t.hour
    period = "இரவு" if h <= 3 or h >= 19 else "காலை" if h <= 11 else "மதியம்" if h <= 15 else "மாலை"
    return f"{period} {h % 12 or 12}:{t.minute:02d}"


def span(r) -> str:
    """காலை 7:32 – 8:59: the period word is not repeated when both ends share it."""
    a, b = clock(r[0]), clock(r[1])
    word = a.split(" ")[0] + " "
    return f"{a} – {b[len(word):] if b.startswith(word) else b}"


def sun(d: date) -> tuple[datetime, datetime]:
    """Sunrise and sunset (the sunrise equation, about a minute accurate)."""
    def s(x): return sin(x * pi / 180)
    def c(x): return cos(x * pi / 180)
    noon = float((d - date(2000, 1, 1)).days) - LON / 360
    m = (357.5291 + 0.98560028 * noon) % 360
    center = 1.9148 * s(m) + 0.0200 * s(2 * m) + 0.0003 * s(3 * m)
    lam = (m + center + 180 + 102.9372) % 360
    transit = 2451545.0 + noon + 0.0053 * s(m) - 0.0069 * s(2 * lam)
    dec = asin(s(lam) * s(23.4397)) * 180 / pi
    hour = acos((s(-0.833) - s(LAT) * s(dec)) / (c(LAT) * c(dec))) * 180 / pi

    def local(jd: float) -> datetime:
        return datetime(1970, 1, 1) + timedelta(milliseconds=floor((jd - 2440587.5) * 86_400_000)) + IST
    return local(transit - hour / 360), local(transit + hour / 360)


def subtract(r, cuts):
    parts = [r]
    for a, b in cuts:
        out = []
        for s, e in parts:
            if b <= s or a >= e:
                out.append((s, e))
            else:
                if a > s:
                    out.append((s, a))
                if b < e:
                    out.append((b, e))
        parts = out
    return parts


def good_times(rise: datetime, eighth: timedelta, weekday: int, avoid):
    """One morning and one evening window: good Gowri time minus the times to avoid."""
    ranges = []
    for i, g in enumerate(GOWRI_GOOD[weekday]):
        if g == "1":
            a = rise + eighth * i
            if ranges and ranges[-1][1] == a:
                ranges[-1] = (ranges[-1][0], a + eighth)
            else:
                ranges.append((a, a + eighth))
    pieces = [p for r in ranges for p in subtract(r, avoid) if p[1] - p[0] >= timedelta(minutes=30)]
    noon = rise.replace(hour=12, minute=0, second=0, microsecond=0)

    def pick(before: bool):
        own = [p for p in pieces if (p[0] + (p[1] - p[0]) / 2 < noon) == before]
        return max(own, key=lambda p: ((p[1] - p[0]) // timedelta(minutes=5), p[0]), default=None)
    return pick(True), pick(False)


@dataclass
class Day:
    date: date
    tamil_date: str
    weekday: str
    tithi: str
    tithi_end: datetime
    nakshatra: str
    nakshatra_end: datetime
    chandrashtamam: str
    special: list  # festival and vratham names, then the government holiday
    major: bool    # a big festival, not only a monthly vratham
    sunrise: datetime
    sunset: datetime
    morning: object  # (start, end) or None
    evening: object  # (start, end) or None
    rahu: object
    yamagandam: object
    kuligai: object

    @property
    def long_date(self) -> str:
        return f"{self.date.day} {MONTHS[self.date.month - 1]} {self.date.year}"

    def until(self, t: datetime) -> str:
        """இரவு 10:22 வரை; with the date when it is not this calendar day."""
        prefix = "" if t.date() == self.date else f"{t.day}/{t.month} "
        return f"{prefix}{clock(t)} வரை"


def data_files() -> list[Path]:
    # The yearly files the app downloads first (they carry corrections), then the copy for 2026.
    return sorted((HERE.parent / "panchangam").glob("[0-9]*.json")) + [HERE / "panchangam-2026-2027.json"]


def load(d: date) -> Day:
    for path in data_files():
        root = json.loads(path.read_text(encoding="utf-8"))
        start = date.fromisoformat(root["start"])
        i = (d - start).days
        if root["version"] == 3 and 0 <= i < len(root["days"]):
            break
    else:
        raise SystemExit(f"No panchangam data for {d}. Add the year to panchangam/ (tools/panchangam/generate.py).")
    row = root["days"][i]

    def at(minutes: int) -> datetime:
        return datetime(start.year, start.month, start.day) + timedelta(minutes=minutes) + IST
    names = [root["festivals"][str(n)] for n in row[9]]
    holiday = root["holidays"].get(d.isoformat())
    if holiday:
        # Name the holiday only when the festivals don't already say it.
        new = [h for h in holiday.split(" / ") if not any(SAME.get(h, h) in n for n in names)]
        names.append("அரசு விடுமுறை" + (f": {' / '.join(new)}" if new else ""))
    rise, sunset = sun(d)
    eighth, wd = (sunset - rise) / 8, d.weekday()

    def part(table):
        a = rise + eighth * (table[wd] - 1)
        return a, a + eighth
    rahu, yama, kuli = part(RAHU), part(YAMAGANDAM), part(KULIGAI)
    morning, evening = good_times(rise, eighth, wd, [rahu, yama, kuli])
    return Day(
        date=d, tamil_date=f"{TAMIL_MONTHS[row[5] - 1]} {row[6]}", weekday=WEEKDAYS[wd],
        tithi=tithi(row[0]), tithi_end=at(row[1]),
        nakshatra=NAKSHATRAS[row[2] - 1], nakshatra_end=at(row[3]),
        chandrashtamam=RAASIS[(row[7] + 4) % 12],
        special=names, major=any(n in root["majorIds"] for n in row[9]),
        sunrise=rise, sunset=sunset, morning=morning, evening=evening,
        rahu=rahu, yamagandam=yama, kuligai=kuli,
    )
