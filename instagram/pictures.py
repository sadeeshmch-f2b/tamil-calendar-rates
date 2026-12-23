"""Which picture and greeting go on a day's post, and where the pictures come from.

The pictures are in pictures/, cropped to 1080x830. All are from Wikimedia Commons and free to use.
Those under a CC BY licence must be credited: CREDITS goes into the caption.

Public domain or CC0:
  vinayagar     File:Ganapati1.jpg (Raja Ravi Varma)
  murugan       File:Murugan, print c. 1930.jpg (Rajaram Coy., Madura)
  meenakshi     File:Madurai Meenakshi Amman Golden Statue.jpg (கவிஸ்ரீ, CC0)
  shiva         File:A version from the Ravi Varma press- "Shankar," c.1910's.jpg
  nataraja      File:Shiva as the Lord of Dance LACMA edit.jpg
  krishna       File:Yashoda with Krishna, Raja Ravi Varma.jpg
  rama          File:Rama conquers Varuna, the sea god.jpg (Raja Ravi Varma)
  saraswati     File:Saraswati by Raja Ravi Varma.jpg
  diwali        File:Diwali candle lights.jpg (Inks Techs Hub Studio)
  newyear       File:Bratislava New Year Fireworks.jpg (Ondrejk)
  christmas     File:1599 Joseph Heintz d. Ä. Anbetung der Hirten Kloster Strahov Prag anagoria.jpg
  goodfriday    File:Aaron Burden 2017-04-05 (Unsplash).jpg (CC0)
  gandhi        File:Mahatma-Gandhi, studio, 1931.jpg (Elliott & Fry)
Credit needed:
  ayyappan      File:Ayyapan(1).jpg
  mosque        File:A view of Delhi Jama Masjid - panoramio.jpg
  jain          File:24th Tirthankara Mahavira Bhagwan Vardhamana Nigantha Jainism.jpg
  pongal        File:Pongal or Pongali being cooked in Salem, Tamil Nadu, India.jpg
  karthigai     File:Kaarthigai Deepam.jpg
  india         File:INDIA GATE 2025 night view.jpg
  tamilnewyear  File:Puthandu Vaisakhi Tamil Hindu New Year.jpg
"""
from __future__ import annotations

from calendar_day import Day

CREDITS = {
    "ayyappan": "Poongundran M, CC BY-SA 4.0",
    "mosque": "Ali Rizvi, CC BY-SA 3.0",
    "jain": "Ms Sarah Welch, CC BY-SA 4.0",
    "pongal": "Matthew T Rader, CC BY-SA 4.0",
    "karthigai": "Barkave Balusamy, CC BY-SA 4.0",
    "india": "Biswas321, CC BY 4.0",
    "tamilnewyear": "Amila Tennakoon, CC BY 2.0",
}
MORNING = "இனிய காலை வணக்கம்"
# Part of the day's festival or holiday name, picture, greeting. The first match wins.
# Good Friday and Muharram are days of mourning: no "happy" greeting on them.
OCCASIONS = [
    ("கிறிஸ்துமஸ்", "christmas", "இனிய கிறிஸ்துமஸ் நல்வாழ்த்துகள்"),
    ("புனித வெள்ளி", "goodfriday", MORNING),
    ("குடியரசு தினம்", "india", "குடியரசு தின நல்வாழ்த்துகள்"),
    ("சுதந்திர தினம்", "india", "சுதந்திர தின நல்வாழ்த்துகள்"),
    ("காந்தி ஜெயந்தி", "gandhi", MORNING),
    ("ரம்ஜான்", "mosque", "இனிய ரம்ஜான் நல்வாழ்த்துகள்"),
    ("பக்ரீத்", "mosque", "இனிய பக்ரீத் நல்வாழ்த்துகள்"),
    ("மிலாது நபி", "mosque", "மிலாது நபி நல்வாழ்த்துகள்"),
    ("மொகரம்", "mosque", MORNING),
    ("மகாவீர் ஜெயந்தி", "jain", "மகாவீர் ஜெயந்தி நல்வாழ்த்துகள்"),
    ("ஆங்கிலப் புத்தாண்டு", "newyear", "இனிய புத்தாண்டு நல்வாழ்த்துகள்"),
    ("தமிழ்ப் புத்தாண்டு", "tamilnewyear", "தமிழ்ப் புத்தாண்டு நல்வாழ்த்துகள்"),
    ("தைப்பொங்கல்", "pongal", "இனிய பொங்கல் நல்வாழ்த்துகள்"),
    ("மாட்டுப் பொங்கல்", "pongal", "மாட்டுப் பொங்கல் நல்வாழ்த்துகள்"),
    ("காணும் பொங்கல்", "pongal", "காணும் பொங்கல் நல்வாழ்த்துகள்"),
    ("தீபாவளி", "diwali", "இனிய தீபாவளி நல்வாழ்த்துகள்"),
    ("கார்த்திகை தீபம்", "karthigai", "கார்த்திகை தீப நல்வாழ்த்துகள்"),
    ("கிருஷ்ண ஜெயந்தி", "krishna", "கிருஷ்ண ஜெயந்தி நல்வாழ்த்துகள்"),
    ("ராம நவமி", "rama", "ஸ்ரீ ராம நவமி நல்வாழ்த்துகள்"),
    ("விநாயகர் சதுர்த்தி", "vinayagar", "விநாயகர் சதுர்த்தி நல்வாழ்த்துகள்"),
    ("சரஸ்வதி பூஜை", "saraswati", "சரஸ்வதி பூஜை நல்வாழ்த்துகள்"),
    ("விஜயதசமி", "meenakshi", "விஜயதசமி நல்வாழ்த்துகள்"),
    ("நவராத்திரி", "meenakshi", MORNING),
    ("மகா சிவராத்திரி", "shiva", MORNING),
    ("ஆருத்ரா தரிசனம்", "nataraja", MORNING),
    ("தைப்பூசம்", "murugan", "தைப்பூச நல்வாழ்த்துகள்"),
    ("பங்குனி உத்திரம்", "murugan", MORNING),
    ("வைகாசி விசாகம்", "murugan", MORNING),
    ("சஷ்டி", "murugan", MORNING),
    ("கிருத்திகை", "murugan", MORNING),
    ("சதுர்த்தி", "vinayagar", MORNING),
]
WEEKDAY = ["vinayagar", "murugan", "ayyappan", "vinayagar", "meenakshi", "ayyappan", "meenakshi"]  # Monday first


def picture_for(d: Day) -> tuple[str, str]:
    """The picture's name and the greeting above it."""
    names = " ".join(d.special)
    for part, picture, greeting in OCCASIONS:
        if part in names:
            return picture, greeting
    return WEEKDAY[d.date.weekday()], MORNING


def credit_for(d: Day) -> str | None:
    who = CREDITS.get(picture_for(d)[0])
    return f"படம்: {who} (cropped), Wikimedia Commons" if who else None
