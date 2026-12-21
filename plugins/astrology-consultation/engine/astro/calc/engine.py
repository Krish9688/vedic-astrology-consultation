"""Local Vedic chart calculation on the Swiss Ephemeris (pyswisseph). Calculation only — it never interprets.

Conventions (recorded in every result's ``meta``): Lahiri ayanamsa (``using()`` selects one of ``AYANAMSAS`` to
reproduce a chart made with another); mean nodes (true optional); whole-sign houses
from the sidereal ascendant for the rasi chart, Sripati bhava cusps as a separate table; Parashari vargas
(``VARGA_METHODS``); Vimshottari with 365.256363-day years (365.25 / 360 optional).
Ephemeris: the Swiss Ephemeris files (sepl_18/semo_18) when found, otherwise the built-in Moshier fallback —
``ephemeris_info()`` says which, and differences are ≈1″ for planets, ≈3″ for the Moon, 0 for mean nodes, ≈1′ for
true nodes (benchmark in docs/CALCULATION-ENGINES.md).
"""
from __future__ import annotations

import contextlib
import contextvars
import datetime as dt
import functools
import hashlib
import json
import os
import threading

import swisseph as swe

SIGNS = "Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
NAKS = ("Ashwini Bharani Krittika Rohini Mrigashira Ardra Punarvasu Pushya Ashlesha Magha PurvaPhalguni UttaraPhalguni "
        "Hasta Chitra Swati Vishakha Anuradha Jyeshtha Mula PurvaAshadha UttaraAshadha Shravana Dhanishtha Shatabhisha "
        "PurvaBhadrapada UttaraBhadrapada Revati").split()
DASA = [("Ke", 7), ("Ve", 20), ("Su", 6), ("Mo", 10), ("Ma", 7), ("Ra", 18), ("Ju", 16), ("Sa", 19), ("Me", 17)]
PL = [("Su", swe.SUN), ("Mo", swe.MOON), ("Ma", swe.MARS), ("Me", swe.MERCURY), ("Ju", swe.JUPITER),
      ("Ve", swe.VENUS), ("Sa", swe.SATURN)]
YEAR = {"sidereal": 365.256363, "365.25": 365.25, "360": 360.0}
VARGAS = [1, 2, 3, 4, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60]
EPS = 1e-9  # in units of a division (≈1e-8°): absorbs float error at exact boundaries
ENGINE_VERSION = "3.14.0"

# Parashari varga rules as implemented (BPHS ch. 6–7). Other engines' variants are recorded in compare.py notes.
VARGA_METHODS = {
    "D1": "rasi", "D2": "Parashari hora: odd signs 0–15° Leo, 15–30° Cancer; even signs reversed",
    "D3": "drekkana: 1st, 5th, 9th from the sign by 10° thirds",
    "D4": "chaturthamsha: 1st, 4th, 7th, 10th from the sign by 7°30′",
    "D7": "saptamsha: odd signs from the sign, even signs from the 7th, 4°17′ parts",
    "D9": "navamsha: movable from the sign, fixed from the 9th, dual from the 5th (continuous from Aries)",
    "D10": "dashamsha: odd signs from the sign, even signs from the 9th, 3° parts",
    "D12": "dwadashamsha: from the sign, 2°30′ parts",
    "D16": "shodashamsha: movable from Aries, fixed from Leo, dual from Sagittarius",
    "D20": "vimshamsha: movable from Aries, fixed from Sagittarius, dual from Leo",
    "D24": "chaturvimshamsha: odd signs from Leo, even signs from Cancer, 1°15′ parts",
    "D27": "bhamsha: fire from Aries, earth from Cancer, air from Libra, water from Capricorn (continuous)",
    "D30": "trimshamsha (Parashari): odd 5/5/8/7/5° → Ar/Aq/Sg/Ge/Li; even 5/7/8/5/5° → Ta/Vi/Pi/Cp/Sc",
    "D40": "khavedamsha: odd signs from Aries, even signs from Libra, 45′ parts",
    "D45": "akshavedamsha: movable from Aries, fixed from Leo, dual from Sagittarius, 40′ parts",
    "D60": "shashtyamsha: from the sign, 30′ parts",
}


def _find_ephe():
    """ASTRO_EPHE_PATH, then <project>/ephe, then ~/.local/share/astrology-consultation/ephe; None → Moshier."""
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (os.environ.get("ASTRO_EPHE_PATH"), os.path.join(here, "..", "..", "ephe"),
              os.path.expanduser("~/.local/share/astrology-consultation/ephe")):
        if d and os.path.exists(os.path.join(d, "sepl_18.se1")) and os.path.exists(os.path.join(d, "semo_18.se1")):
            return os.path.abspath(d)
    return None


EPHE_DIR = _find_ephe()
swe.set_ephe_path(EPHE_DIR)          # None → Moshier fallback
AYANAMSA = swe.SIDM_LAHIRI
AYANAMSA_NAME = swe.get_ayanamsa_name(AYANAMSA)
# P8-3c / CALC-X4: a small closed set, Lahiri the default; no free-form or user-defined values. Owner decision
# 2026-11-01 (audit council Q7): Lahiri default; True Chitra, KP and Raman only as named opt-ins; Lahiri ICRC (1.1" from
# Lahiri) and Lahiri 1940 (53") dropped as choices that add confusion, not a different chart.
AYANAMSAS = {"lahiri": swe.SIDM_LAHIRI, "true_chitra": swe.SIDM_TRUE_CITRA, "kp": swe.SIDM_KRISHNAMURTI,
             "raman": swe.SIDM_RAMAN}
_MODE = contextvars.ContextVar("ayanamsa", default=AYANAMSA)
_LOCK = threading.RLock()


def _sid():
    """Re-assert the ayanamsa before every sidereal call: swisseph keeps it as process-global state that any other
    caller in the same process can change (CALC-F1). The mode is the one `using()` set for this context."""
    swe.set_sid_mode(_MODE.get())


def locked(fn):
    """Hold the process lock for the whole call: _sid() and the swisseph calls that follow must not interleave with
    another thread's mode (audit F-04: 26-29/3000 corrupted results without it, 0 with it). RLock: re-entrant."""
    @functools.wraps(fn)
    def run(*a, **k):
        with _LOCK:
            return fn(*a, **k)
    return run


def ayanamsa_values(jd):
    """Ayanamsa of the active mode at jd: mean (the conventional printed value, as PyJHora prints it) and true
    (mean + nutation in longitude, the value FLG_SIDEREAL positions actually use). Audit F-19."""
    _sid()
    return swe.get_ayanamsa_ut(jd), swe.get_ayanamsa_ex_ut(jd, swe.FLG_SWIEPH)[1]


def ayanamsa_name():
    return swe.get_ayanamsa_name(_MODE.get())


_OUTER = contextvars.ContextVar("ayanamsa_outer", default=False)


@contextlib.contextmanager
def using(name=None):
    """Run a calculation under one of AYANAMSAS (None: keep the current mode). The outermost call decides; nested
    calls only take the process lock, so two calls with different modes never interleave on swisseph's global state
    (every service function enters here)."""
    if name is not None and name not in AYANAMSAS:
        raise ValueError(f"ayanamsa must be one of {', '.join(AYANAMSAS)}")
    with _LOCK:   # ponytail: one process-wide lock; per-mode worker processes if parallel throughput ever matters
        outer = not _OUTER.get()
        if not outer and name is not None and AYANAMSAS[name] != _MODE.get():
            # audit F-17: an explicit inner request must not be silently overridden by the outer mode
            raise ValueError(f"ayanamsa {name!r} requested inside a calculation already running under "
                             f"{ayanamsa_name()}: one call, one ayanamsa")
        tokens = (_MODE.set(AYANAMSAS[name]) if outer and name else None, _OUTER.set(True))
        try:
            yield
        finally:
            _OUTER.reset(tokens[1])
            if tokens[0]:
                _MODE.reset(tokens[0])
            _sid()


_sid()


def ephemeris_info(jd=2451545.0):
    """Which ephemeris actually served `jd` (outside the files' 1800–2399 range Swiss Ephemeris drops to Moshier)."""
    flag = swe.calc_ut(jd, swe.SUN, swe.FLG_SWIEPH)[1]
    if EPHE_DIR and flag & swe.FLG_SWIEPH:
        files = {}
        for f in ("sepl_18.se1", "semo_18.se1"):
            with open(os.path.join(EPHE_DIR, f), "rb") as fh:
                files[f] = hashlib.sha256(fh.read()).hexdigest()[:16]
        return {"ephemeris": "Swiss Ephemeris data files", "ephemeris_files": files, "ephemeris_range": "1800–2399 CE"}
    why = "outside the data files' 1800–2399 range" if EPHE_DIR else "no .se1 files"
    return {"ephemeris": f"Moshier analytical fallback ({why})", "ephemeris_files": {},
            "ephemeris_range": "≈3000 BCE–3000 CE"}


def fmt_offset(tz):
    """UTC offset in hours → '+05:30' (seconds only when present: '+05:53:20')."""
    s = round(abs(tz) * 3600)
    h, m, sec = s // 3600, s % 3600 // 60, s % 60
    return f"{'-' if tz < 0 else '+'}{h:02d}:{m:02d}" + (f":{sec:02d}" if sec else "")


def jd_of(t):
    return swe.julday(t.year, t.month, t.day, t.hour + t.minute / 60 + t.second / 3600 + t.microsecond / 3.6e9)


def lon_of(jd, body, flags):
    x, _ = swe.calc_ut(jd, body, flags)
    return x[0] % 360, x[3]


@locked
def positions(jd, node="mean"):
    _sid()
    f = swe.FLG_SIDEREAL | swe.FLG_SWIEPH | swe.FLG_SPEED
    out = {}
    for n, b in PL:
        lon, spd = lon_of(jd, b, f)
        out[n] = {"lon": lon, "speed": spd, "retro": spd < 0}
    lon, spd = lon_of(jd, swe.MEAN_NODE if node == "mean" else swe.TRUE_NODE, f)
    out["Ra"] = {"lon": lon, "speed": spd, "retro": spd < 0}   # mean node: always; true node: usually
    out["Ke"] = {"lon": (lon + 180) % 360, "speed": spd, "retro": spd < 0}   # Ketu moves with Rahu
    return out


def declination(jd, body):
    x, _ = swe.calc_ut(jd, body, swe.FLG_SWIEPH | swe.FLG_EQUATORIAL)
    return x[1]


@locked
def asc(jd, lat, lon):
    _sid()
    _, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)
    return ascmc[0] % 360


@locked
def angles(jd, lat, lon):
    """Sidereal ascendant and midheaven."""
    _sid()
    _, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)
    return ascmc[0] % 360, ascmc[1] % 360


@locked
def bhavas(jd, lat, lon):
    """Sripati bhavas: madhyas (house middles) at the Porphyry cusps — house 1 middle = ascendant, house 10 middle =
    midheaven — and sandhis (boundaries) halfway between consecutive madhyas. Sidereal."""
    _sid()
    cusps, _ = swe.houses_ex(jd, lat, lon, b"O", swe.FLG_SIDEREAL)
    mid = [c % 360 for c in cusps[:12]]
    sandhi = [(mid[i] + ((mid[(i + 1) % 12] - mid[i]) % 360) / 2) % 360 for i in range(12)]
    start = [sandhi[(i - 1) % 12] for i in range(12)]
    return [{"house": i + 1, "start": round(start[i], 4), "middle": round(mid[i], 4), "end": round(sandhi[i], 4)}
            for i in range(12)]


def varga(L, n):
    """Parashari varga sign index (0 = Aries) for sidereal longitude L (rules in VARGA_METHODS)."""
    s, d = int(L // 30), L % 30
    odd = s % 2 == 0                      # Aries (index 0) is an odd sign
    mov, fix = s % 3 == 0, s % 3 == 1     # movable / fixed / dual by index
    part = lambda size: int(d / size + EPS)   # EPS: exact boundaries (e.g. 0° Taurus) must not fall back a division
    if n == 1:
        return s
    if n == 2:
        return (4 if d < 15 else 3) if odd else (3 if d < 15 else 4)       # Leo / Cancer
    if n == 3:
        return (s + 4 * part(10)) % 12
    if n == 4:
        return (s + 3 * part(7.5)) % 12
    if n == 7:
        return ((s if odd else s + 6) + part(30 / 7)) % 12
    if n == 9:
        return ((s if mov else s + 8 if fix else s + 4) + part(30 / 9)) % 12
    if n == 10:
        return ((s if odd else s + 8) + part(3)) % 12
    if n == 12:
        return (s + part(2.5)) % 12
    if n == 16:
        return ((0 if mov else 4 if fix else 8) + part(30 / 16)) % 12
    if n == 20:
        return ((0 if mov else 8 if fix else 4) + part(1.5)) % 12
    if n == 24:
        return ((4 if odd else 3) + part(1.25)) % 12
    if n == 27:
        return ((0, 3, 6, 9)[s % 4] + part(30 / 27)) % 12
    if n == 30:
        spans = [(5, 0), (10, 10), (18, 8), (25, 2), (30, 6)] if odd else [(5, 1), (12, 5), (20, 11), (25, 9), (30, 7)]
        return next(sg for lim, sg in spans if d < lim)
    if n == 40:
        return ((0 if odd else 6) + part(0.75)) % 12
    if n == 45:
        return ((0 if mov else 4 if fix else 8) + part(30 / 45)) % 12
    if n == 60:
        return (s + part(0.5)) % 12
    raise ValueError(n)


def nak(L):
    i = int(L / (40 / 3) + EPS) % 27
    return NAKS[i], int(L / (10 / 3) + EPS) % 4 + 1, i


def vimshottari(moon, birth_ut, ylen, levels=3):
    """Nested periods. Balance at birth = unelapsed fraction of the Moon's nakshatra × the lord's years."""
    q = moon / (40 / 3) + EPS          # same arithmetic as nak(), so index and balance never disagree at a boundary
    lord_i = int(q) % 27 % 9
    frac_left = 1 - (q - int(q))
    start = birth_ut - dt.timedelta(days=DASA[lord_i][1] * (1 - frac_left) * ylen)

    def sub(k0, begin, total_years, depth):
        rows, t = [], begin
        for j in range(9):
            lord, yrs = DASA[(k0 + j) % 9]
            span = total_years * yrs / 120
            end = t + dt.timedelta(days=span * ylen)
            row = {"lord": lord, "start": t, "end": end}
            if depth > 1:
                row["sub"] = sub((k0 + j) % 9, t, span, depth - 1)
            rows.append(row)
            t = end
        return rows

    mds, t = [], start
    for j in range(9):
        lord, yrs = DASA[(lord_i + j) % 9]
        end = t + dt.timedelta(days=yrs * ylen)
        mds.append({"lord": lord, "start": t, "end": end, "sub": sub((lord_i + j) % 9, t, yrs, levels - 1)})
        t = end
    return mds


# Yogini dasha, BPHS ch. 46 sl. 195-200 (p563): eight yoginis with their planets and years 1-8; the opening yogini is
# (birth nakshatra number + 3) mod 8 (remainder 0 = the 8th). The passage gives no sub-period rule, so none is computed.
YOGINI = [("Mangala", "Mo", 1), ("Pingala", "Su", 2), ("Dhanya", "Ju", 3), ("Bhramari", "Ma", 4),
          ("Bhadrika", "Me", 5), ("Ulka", "Sa", 6), ("Siddha", "Ve", 7), ("Sankata", "Ra", 8)]


def yogini(moon, birth_ut, ylen, span_years=120):
    """Yogini mahadashas from the period running at birth until `span_years` after birth (3+ cycles of 36 years)."""
    q = moon / (40 / 3) + EPS          # same arithmetic as nak() and vimshottari()
    i = ((int(q) % 27 + 1 + 3) % 8 - 1) % 8
    frac_left = 1 - (q - int(q))
    t = birth_ut - dt.timedelta(days=YOGINI[i][2] * (1 - frac_left) * ylen)
    rows, end_by = [], birth_ut + dt.timedelta(days=span_years * ylen)
    while t < end_by:
        name, lord, yrs = YOGINI[i % 8]
        end = t + dt.timedelta(days=yrs * ylen)
        rows.append({"yogini": name, "lord": lord, "years": yrs, "start": t, "end": end})
        t, i = end, i + 1
    return rows


def ingresses(t0, months, node, tz=0):
    """Sign changes of Jupiter, Saturn and the nodes between t0 and t0+months (bisection to ~1 minute; date = local
    date of the change, using the birth UTC offset, like the dasha dates)."""
    out = []
    end = t0 + dt.timedelta(days=30.44 * months)
    for n in ("Ju", "Sa", "Ra"):
        def sign(t, n=n):
            return int(positions(jd_of(t), node)[n]["lon"] // 30)
        t, s = t0, sign(t0)
        while t < end:
            t2 = t + dt.timedelta(days=2)   # short step: a sign re-entered near a station is not skipped
            s2 = sign(t2)
            if s2 != s:
                a, bb = t, t2
                while (bb - a) > dt.timedelta(minutes=1):
                    m = a + (bb - a) / 2
                    (a, bb) = (a, m) if sign(m) != s else (m, bb)
                local = a + (bb - a) / 2 + dt.timedelta(hours=tz)
                out.append({"planet": n, "date": local.date().isoformat(), "from": SIGNS[s], "to": SIGNS[s2]})
                s = s2
            t = t2
    return sorted(out, key=lambda r: r["date"])


def sky(t0, t1, node="mean", tz=0):
    """Sky events between UT datetimes t0 and t1, no birth data (council 6, P2-1): sign changes of Sun to Saturn and
    the nodes, and retrograde/direct stations of Mercury to Saturn. 1-day scan, bisection to ~1 minute; dates are local
    dates at UTC offset `tz`."""
    def scan(key, bodies, step):
        found = {}
        for n in bodies:
            f = lambda t, n=n: key(positions(jd_of(t), node)[n])
            t, v = t0, f(t0)
            while t < t1:
                t2 = min(t + step, t1)
                v2 = f(t2)
                if v2 != v:
                    a, b = t, t2
                    while (b - a) > dt.timedelta(minutes=1):
                        m = a + (b - a) / 2
                        (a, b) = (a, m) if f(m) != v else (m, b)
                    found.setdefault(n, []).append(((a + (b - a) / 2 + dt.timedelta(hours=tz)).date().isoformat(), v, v2))
                    v = v2
                t = t2
        return found
    day = dt.timedelta(days=1)
    signs = scan(lambda p: int(p["lon"] // 30), ("Su", "Me", "Ve", "Ma", "Ju", "Sa", "Ra"), day)
    stations = scan(lambda p: p["speed"] < 0, ("Me", "Ve", "Ma", "Ju", "Sa"), day)
    return {"sign_changes": sorted(({"planet": n, "date": d, "from": SIGNS[a], "to": SIGNS[b]}
                                    for n, rows in signs.items() for d, a, b in rows), key=lambda r: r["date"]),
            "stations": sorted(({"planet": n, "date": d, "station": "retrograde" if b else "direct"}
                                for n, rows in stations.items() for d, a, b in rows), key=lambda r: r["date"])}


def sensitivity(ut, lat, lon, moon_lon, window_min=180):
    """Minutes of birth-time change (earlier / later) before each birth-time-sensitive factor changes."""
    def asc_at(m):
        return asc(jd_of(ut + dt.timedelta(minutes=m)), lat, lon)
    base = asc_at(0)
    factors = {"ascendant sign (D1)": lambda L: int(L // 30), "D9 lagna": lambda L: varga(L, 9),
               "D10 lagna": lambda L: varga(L, 10), "D12 lagna": lambda L: varga(L, 12)}
    factors |= {f"D{n} lagna (topic varga)": (lambda L, n=n: varga(L, n)) for n in (2, 3, 4, 7, 24)}   # P3-2
    out = {}
    for name, f in factors.items():
        b = f(base)
        out[name] = {d: next((m for m in range(1, window_min + 1) if f(asc_at(sign * m)) != b), None)
                     for d, sign in (("earlier", -1), ("later", 1))}
    m1 = positions(jd_of(ut + dt.timedelta(hours=1)))["Mo"]["lon"]
    moon_step = ((m1 - moon_lon) % 360) / 60   # the Moon's actual motion, degrees per minute
    L0 = moon_lon % (10 / 3)
    out["Moon pada (dasha balance, D9 Moon)"] = {"earlier": round(L0 / moon_step), "later": round((10 / 3 - L0) / moon_step)}
    out["Moon nakshatra (dasha lord)"] = {"earlier": round((moon_lon % (40 / 3)) / moon_step),
                                          "later": round((40 / 3 - moon_lon % (40 / 3)) / moon_step)}
    return out


CONTACT_ANGLES = {"Ju": (0, 180), "Sa": (0, 180), "Ra": (0,), "Ke": (0,)}   # nodes: the axis already covers 180°


def contacts(t0, months, natal, node="mean", tz=0):
    """Exact conjunctions (and, for Jupiter and Saturn, oppositions) of transiting slow planets with natal points,
    including retrograde repeats, by bisection to ~10 minutes; date = local date (birth UTC offset)."""
    end = t0 + dt.timedelta(days=30.44 * months)
    out = []
    for tp, angles in CONTACT_ANGLES.items():
        for npn, nl0 in natal.items():
            for ang in angles:
                nl = (nl0 + ang) % 360

                def diff(t, tp=tp, nl=nl):
                    return (positions(jd_of(t), node)[tp]["lon"] - nl + 180) % 360 - 180
                t, d = t0, diff(t0)
                while t < end:
                    t2 = t + dt.timedelta(days=2)   # short step: a contact repeated near a station is not skipped
                    d2 = diff(t2)
                    if (d < 0) != (d2 < 0) and abs(d - d2) < 90:
                        a, b = t, t2
                        while (b - a) > dt.timedelta(minutes=10):
                            m = a + (b - a) / 2
                            (a, b) = (a, m) if (diff(m) < 0) != (d < 0) else (m, b)
                        local = a + (b - a) / 2 + dt.timedelta(hours=tz)
                        out.append({"date": local.date().isoformat(), "transit": tp, "natal": npn,
                                    "aspect": "opposition" if ang else "conjunction",
                                    "direction": "direct" if d < d2 else "retrograde"})
                    t, d = t2, d2
    return sorted(out, key=lambda r: r["date"])


TRANSIT_ASPECTS = {"Ju": (5, 7, 9), "Sa": (3, 7, 10)}   # whole-sign graha drishti, counting the occupied sign as 1
TRANSIT_ASPECTS_NOTE = ("Parashari gochara, whole-sign graha drishti: the sign occupied plus Jupiter's 5th/7th/9th and "
                        "Saturn's 3rd/7th/10th, as houses from the lagna and from the Moon (one contact counted from "
                        "both frames is one). Jupiter touches 4 of 12 signs at any time: a trigger inside a period "
                        "already chosen, never a promise. Not for the Lal Kitab note.")


def transit_sign_aspects(t0, months, ingress_rows, T, asc_i, moon_i, tz=0):
    """For transiting Jupiter and Saturn, each stay in a sign between t0 and t0+months (from the ingress list) with the
    houses it occupies and aspects, counted from the lagna and from the Moon."""
    start = (t0 + dt.timedelta(hours=tz)).date().isoformat()
    end = (t0 + dt.timedelta(days=30.44 * months, hours=tz)).date().isoformat()
    out = []
    for p, asp in TRANSIT_ASPECTS.items():
        s, frm = int(T[p]["lon"] // 30), start
        for r in [r for r in ingress_rows if r["planet"] == p] + [{"date": end, "to": None}]:
            signs = [s] + [(s + k - 1) % 12 for k in asp]
            out.append({"planet": p, "from": frm, "to": r["date"], "sign": SIGNS[s],
                        "houses_from_lagna": [(x - asc_i) % 12 + 1 for x in signs],
                        "houses_from_moon": [(x - moon_i) % 12 + 1 for x in signs]})
            if r["to"] is None:
                break
            s, frm = SIGNS.index(r["to"]), r["date"]
    return out


@locked
def compute(date, time, tz, lat, lon, node="mean", year="sidereal", on=None, months=36, extras=True):
    """Everything for one chart as a JSON-ready dict (the calc.json format). ``tz`` = UTC offset in hours."""
    on = on or dt.date.today().isoformat()
    swe.set_ephe_path(EPHE_DIR)          # also process-global: re-assert once per chart
    local = dt.datetime.fromisoformat(f"{date}T{time}")
    ut = local - dt.timedelta(hours=tz)
    jd = jd_of(ut)
    P = positions(jd, node)
    A, MC = angles(jd, lat, lon)
    P = {"Asc": {"lon": A, "speed": None, "retro": False}, **P}
    bodies = {}
    for n, p in P.items():
        L = round(p["lon"], 4) % 360          # round once: sign, degree, nakshatra and vargas all follow from it
        nk, pada, _ = nak(L)
        bodies[n] = {"sign": SIGNS[int(L // 30)], "deg": round(L % 30, 4), "lon": L, "retro": p["retro"],
                     "speed": None if p["speed"] is None else round(p["speed"], 5),
                     "nakshatra": nk, "pada": pada, "vargas": {f"D{v}": SIGNS[varga(L, v)] for v in VARGAS}}
    moon = bodies["Mo"]["lon"]            # the reported (rounded) Moon drives dasha and Moon sign too (QA-F3)
    ylen = YEAR[year]
    fmt = lambda t: (t + dt.timedelta(hours=tz)).strftime("%Y-%m-%d")
    ser = lambda rows: [{"lord": r["lord"], "start": fmt(r["start"]), "end": fmt(r["end"]),
                         **({"sub": ser(r["sub"])} if "sub" in r else {})} for r in rows]
    dasha = vimshottari(moon, ut, ylen, levels=3)
    t_on = dt.datetime.fromisoformat(on + "T12:00") - dt.timedelta(hours=tz)
    T = positions(jd_of(t_on), node)
    asc_i, moon_i = int(A // 30), int(moon // 30)
    transits = {n: {"sign": SIGNS[int(p["lon"] // 30)], "deg": round(p["lon"] % 30, 2), "retro": p["retro"],
                    "house_from_lagna": (int(p["lon"] // 30) - asc_i) % 12 + 1,
                    "house_from_moon": (int(p["lon"] // 30) - moon_i) % 12 + 1} for n, p in T.items()}
    ay_mean, ay_true = ayanamsa_values(jd)
    meta = {"engine": f"astro {ENGINE_VERSION} on Swiss Ephemeris {swe.version} (pyswisseph, local)",
            **ephemeris_info(jd), "ayanamsa": f"{ayanamsa_name()} {ay_mean:.4f}°", "ayanamsa_deg_mean": round(ay_mean, 6),
            "ayanamsa_deg_true": round(ay_true, 6), "ayanamsa_note": "label = mean value; positions use the true value "
            "(mean + nutation)", "nodes": node,
            "dasha_year_days": ylen, "houses": "whole sign from the sidereal ascendant; Sripati bhavas in 'bhavas'",
            "birth_local": f"{date} {time} UTC{fmt_offset(tz)}", "utc_offset": fmt_offset(tz), "lat": lat, "lon": lon, "transit_date": on,
            "transit_time": "12:00 local (birth UTC offset)", "vargas": "Parashari rules, engine.VARGA_METHODS",
            "computed_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "flags": [f for f, on_ in (
                ("polar latitude (|lat| > 66.5°): Sripati bhavas degenerate and the ascendant is unstable", abs(lat) > 66.5),
                ("date before 1582: proleptic Gregorian calendar assumed (convert Julian-calendar records first)",
                 int(date[:4]) < 1582)) if on_]}
    out = {"meta": meta, "bodies": bodies, "mc": round(MC, 4), "bhavas": bhavas(jd, lat, lon),
           "vimshottari": ser(dasha), "transits": transits}
    if extras:
        out["ingresses"] = ingresses(t_on, months, node, tz)
        out["birth_time_sensitivity_minutes"] = sensitivity(ut, lat, lon, moon)
        out["slow_contacts"] = contacts(t_on, months, {n: p["lon"] for n, p in P.items() if n not in ("Ra", "Ke")},
                                        node, tz)
        out["transit_sign_aspects"] = transit_sign_aspects(t_on, months, out["ingresses"], T, asc_i, moon_i, tz)
        meta["transit_aspects"] = TRANSIT_ASPECTS_NOTE
    return out


def render_md(c):
    m = c["meta"]
    L = [f"# Local calculation ({m['engine']})", "", *(f"- {k}: {v}" for k, v in m.items()), "",
         "| Body | Sign | Deg | R | Nakshatra-pada | " + " | ".join(f"D{v}" for v in VARGAS[1:]) + " |",
         "|" + "---|" * (5 + len(VARGAS) - 1)]
    for n, b in c["bodies"].items():
        L.append(f"| {n} | {b['sign']} | {b['deg']:.2f} | {'R' if b['retro'] and n not in ('Ra', 'Ke') else ''} | "
                 f"{b['nakshatra']}-{b['pada']} | " + " | ".join(b["vargas"][f"D{v}"][:3] for v in VARGAS[1:]) + " |")
    on = m["transit_date"]
    birth = m["birth_local"][:10]
    L += ["", "## Vimshottari (MD / AD; PD shown inside the running AD)", ""]
    run, level = [], c["vimshottari"]
    while hit := next((p for p in level if p["start"] <= on < p["end"]), None):
        run.append(hit)
        level = hit.get("sub", [])
    if run:
        L.append(f"- **Running dasha on {on}:** "
                 + ", ".join(f"{k} {p['lord']} (to {p['end']})" for k, p in zip(("MD", "AD", "PD"), run)))
    for md in c["vimshottari"]:
        L.append(f"- **{md['lord']}** {md['start']} → {md['end']}")
        for ad in md["sub"]:
            if ad["end"] >= birth:
                cur = ad["start"] <= on < ad["end"]
                L.append(f"  - {md['lord']}–{ad['lord']} {ad['start']} → {ad['end']}" + (" ← now" if cur else ""))
                if cur:
                    L += [f"    - PD {p['lord']} {p['start']} → {p['end']}" for p in ad["sub"]]
    L += ["", f"## Transits on {on} (houses from lagna / from Moon)", "",
          *(f"- {n}: {t['sign']} {t['deg']}°{' R' if t['retro'] and n not in ('Ra', 'Ke') else ''} — "
            f"H{t['house_from_lagna']} / H{t['house_from_moon']} from Moon" for n, t in c["transits"].items())]
    if "ingresses" in c:
        L += ["", "## Slow-planet sign changes", "",
              *(f"- {r['date']}: {r['planet']} {r['from']} → {r['to']}" for r in c["ingresses"]),
              "", "## Exact contacts of Jupiter, Saturn, Rahu, Ketu with natal points (conjunctions; Ju/Sa oppositions)", "",
              *(f"- {r['date']}: {r['transit']} {'opposite' if r.get('aspect') == 'opposition' else 'over'} natal {r['natal']} ({r['direction']})"
                for r in c["slow_contacts"]),
              "", "## Birth-time sensitivity (minutes earlier / later before each factor changes; — = not within 3 h)", "",
              *(f"- {k}: {'—' if v['earlier'] is None else v['earlier']} earlier / "
                f"{'—' if v['later'] is None else v['later']} later"
                for k, v in c["birth_time_sensitivity_minutes"].items())]
    if "shadbala" in c:
        sb, comp = c["shadbala"], ("sthana", "dig", "kala", "cheshta", "naisargika", "drik")
        L += ["", "## Shadbala (local; virupas, BPHS/Raman — conventions in calc.json)", "",
              "| Planet | " + " | ".join(comp) + " | total (rupas) | required | ratio |", "|---" * (len(comp) + 4) + "|",
              *(f"| {p} | " + " | ".join(f"{v['virupas'][k]:.1f}" for k in comp)
                + f" | {v['total_rupas']:.2f} | {v['required_rupas']} | {v['ratio']:.2f} |" for p, v in sb["planets"].items()),
              "", "Time lords: " + ", ".join(f"{k} {v}" for k, v in sb["time_lords"].items())
              + f"; planetary war: {sb['planetary_war'] or 'none'}"]
    if "ashtakavarga" in c:
        a = c["ashtakavarga"]
        L += ["", "## Ashtakavarga (local; bindus by sign, Aries → Pisces)", "",
              "| | " + " | ".join(s[:3] for s in a["signs"]) + " | total |", "|---" * 14 + "|",
              *(f"| {p} | " + " | ".join(map(str, row)) + f" | {a['totals'][p]} |" for p, row in a["bav"].items()),
              "| **SAV** | " + " | ".join(map(str, a["sav"])) + f" | {a['sav_total']} |",
              "", "SAV by house (1 → 12): " + ", ".join(map(str, a["sav_by_house"]))]
    if "jaimini" in c:
        j = c["jaimini"]
        L += ["", "## Jaimini factors (local)", "",
              "- Chara karakas (7): " + ", ".join(f"{k} {v}" for k, v in j["chara_karakas"]["scheme7"].items()),
              "- Chara karakas (8, Rahu included): " + ", ".join(f"{k} {v}" for k, v in j["chara_karakas"]["scheme8"].items()),
              f"- Karakas within 1′ of each other: {j['chara_karakas']['within_1_arcmin'] or 'none'}",
              f"- Arudha lagna {j['arudha_lagna']}; upapada {j['upapada']}; karakamsa {j['karakamsa']}",
              "- Arudha padas: " + ", ".join(f"{k} {v}" for k, v in j["arudha"].items())]
    if "sensitivity_grid" in c:
        from .sensitivity import render
        L += ["", "## Birth-time sensitivity grid", "", render(c["sensitivity_grid"])]
    return "\n".join(L) + "\n"


def chart_facts_input(c):
    """The input format of the skill's scripts/chart_facts.py."""
    m = c["meta"]
    return {"_note": f"Calculated locally: {m['engine']}, {m['ayanamsa']}, {m['nodes']} nodes; birth {m['birth_local']}",
            "asc": {"sign": c["bodies"]["Asc"]["sign"], "deg": c["bodies"]["Asc"]["deg"]},
            "planets": {n: {"sign": b["sign"], "deg": b["deg"], "retro": b["retro"]}
                        for n, b in c["bodies"].items() if n != "Asc"}}


def input_stamp(c):
    """Engine version + short hash of the inputs, to recognise a stale calc file (older engine or other inputs)."""
    m = c["meta"]
    key = json.dumps([m[k] for k in ("birth_local", "lat", "lon", "nodes", "dasha_year_days", "transit_date")])
    return f"astro {ENGINE_VERSION}; inputs sha256:{hashlib.sha256(key.encode()).hexdigest()[:12]}"


def write_outputs(c, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    stamp = input_stamp(c)
    with open(os.path.join(out_dir, "calc.json"), "w") as f:
        json.dump({"stamp": stamp, **c}, f, indent=1, ensure_ascii=False)
    with open(os.path.join(out_dir, "chart.json"), "w") as f:
        json.dump({"_stamp": stamp, **chart_facts_input(c)}, f, indent=1)
    with open(os.path.join(out_dir, "calc.md"), "w") as f:
        f.write(f"<!-- {stamp} -->\n" + render_md(c))
