"""
Retro Fever - Lucky Draw (Streamlit)

Run with:
    pip install -r requirements.txt
    streamlit run app.py

Layout
------
* Stage      - the block at the top (title, marquee, drum, winners). Put this
               part on the projector / stage screen.
* Operator   - everything below the stage (draw controls, participants,
               settings, history). Pressing DRAW scrolls back to the top
               before the drum spins.
"""
from __future__ import annotations

import html
import io
import math
import random
import re
import struct
import time
import wave
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Retro Fever - Lucky Draw",
    page_icon="🎟️",
    layout="wide",
)

NONE_LABEL = "(none)"
SAMPLE = "sample"
SAMPLE_TABLES = 31  # sample names are spread over tables "Meja 1" .. "Meja 31"

# --------------------------------------------------------------------------- #
# Sample data (the 248 names from the original page)
# --------------------------------------------------------------------------- #
SAMPLE_NAMES_RAW = """
Andi Halim, Maya Pratama, Mega Halim, Vina Setiawan, Teguh Santoso, Indah Purnomo,
Fajar Nugroho, Zahra Nasution, Putri Saputra, Zahra Gunawan, Utami Kurniawan, Maya Siregar,
Andi Hidayat, Zahra Purnomo, Andi Nugroho, Nadia Wibowo, Dewi Rahayu, Tari Permata,
Rizky Pratama, Galih Nasution, Siti Santoso, Gita Siregar, Siti Purnomo, Yoga Nasution,
Sari Santoso, Agus Pratama, Tari Nasution, Oki Tanjung, Andi Susanto, Tari Wibowo,
Fitri Wibowo, Siti Hakim, Sari Nasution, Vina Kurniawan, Budi Saputra, Laras Wijaya,
Oki Gunawan, Putri Setiawan, Eka Nugroho, Gita Gunawan, Yudi Lubis, Dewi Hakim,
Yoga Siregar, Yudi Nugroho, Mega Rahayu, Vina Permata, Wahyu Santoso, Tari Gunawan,
Rizky Wijaya, Gita Hakim, Fitri Santoso, Laras Nugroho, Nadia Setiawan, Eka Siregar,
Mega Santoso, Ilham Permata, Andi Pratama, Budi Gunawan, Lestari Nasution, Maya Rahayu,
Yoga Setiawan, Ilham Hidayat, Dian Setiawan, Joko Santoso, Utami Rahayu, Teguh Permata,
Utami Wibowo, Eka Rahayu, Kevin Setiawan, Yudi Kurniawan, Ilham Nugroho, Eka Gunawan,
Putri Hidayat, Vina Lubis, Laras Nasution, Hana Kurniawan, Lestari Kurniawan, Maya Lubis,
Fitri Gunawan, Rina Wibowo, Sari Purnomo, Andi Siregar, Jihan Pratama, Jihan Setiawan,
Laras Hakim, Nadia Kurniawan, Gita Nugroho, Utami Hakim, Ilham Setiawan, Hendra Gunawan,
Agus Hakim, Maya Saputra, Teguh Hakim, Laras Saputra, Mega Setiawan, Oki Hidayat,
Rizky Susanto, Fajar Gunawan, Nanda Rahayu, Laras Pratama, Yudi Tanjung, Kevin Siregar,
Gita Kurniawan, Hana Siregar, Dewi Purnomo, Nanda Wibowo, Hendra Saputra, Vina Siregar,
Yoga Wibowo, Tari Tanjung, Oki Lubis, Teguh Susanto, Fitri Nasution, Fajar Tanjung,
Andi Permata, Yoga Susanto, Siti Siregar, Vina Pratama, Vina Gunawan, Kartika Kurniawan,
Jihan Wijaya, Budi Tanjung, Rina Lubis, Oki Permata, Nadia Santoso, Teguh Halim,
Lestari Hakim, Agus Wijaya, Wahyu Rahayu, Bayu Wijaya, Fajar Wijaya, Eka Nasution,
Fitri Pratama, Vina Nugroho, Agus Lubis, Eka Purnomo, Mega Nasution, Yudi Wijaya,
Rina Hakim, Dian Purnomo, Dian Santoso, Oki Hakim, Agus Gunawan, Putri Siregar,
Dewi Setiawan, Bayu Purnomo, Yudi Siregar, Nanda Setiawan, Siti Wijaya, Fajar Setiawan,
Utami Nasution, Rina Setiawan, Fitri Purnomo, Citra Tanjung, Citra Siregar, Putri Halim,
Dian Pratama, Siti Nugroho, Citra Permata, Wahyu Saputra, Rina Susanto, Mega Susanto,
Oki Siregar, Tari Siregar, Eka Hidayat, Andi Saputra, Siti Susanto, Galih Santoso,
Bayu Pratama, Yoga Kurniawan, Ilham Siregar, Jihan Nasution, Rina Santoso, Citra Santoso,
Nadia Pratama, Teguh Tanjung, Jihan Lubis, Agus Kurniawan, Kevin Saputra, Hana Hakim,
Lestari Nugroho, Joko Tanjung, Joko Nasution, Siti Saputra, Yoga Saputra, Wahyu Halim,
Eka Wijaya, Hana Wibowo, Sari Rahayu, Jihan Siregar, Tari Santoso, Yudi Santoso,
Budi Purnomo, Fajar Hidayat, Dian Nugroho, Bayu Tanjung, Tari Pratama, Rina Permata,
Nanda Wijaya, Putri Permata, Galih Saputra, Mega Siregar, Fitri Nugroho, Siti Kurniawan,
Ilham Susanto, Siti Tanjung, Bayu Hakim, Nadia Permata, Lestari Permata, Kartika Pratama,
Citra Lubis, Zahra Siregar, Rizky Gunawan, Oki Purnomo, Nanda Tanjung, Sari Setiawan,
Kartika Siregar, Tari Setiawan, Maya Halim, Hendra Hidayat, Jihan Saputra, Teguh Gunawan,
Hendra Nasution, Hendra Siregar, Vina Santoso, Oki Halim, Nanda Nasution, Citra Hidayat,
Wahyu Lubis, Mega Purnomo, Utami Purnomo, Fajar Rahayu, Rizky Hidayat, Kartika Tanjung,
Dewi Permata, Agus Nasution, Fitri Hidayat, Kartika Saputra, Dian Gunawan, Laras Permata,
Zahra Permata, Indah Susanto, Lestari Santoso, Dian Hakim, Siti Pratama, Rina Rahayu,
Rizky Rahayu, Kevin Nasution
"""

# Draws that were already recorded in the original page (newest first).
SEED_HISTORY = [
    ("11:01 AM", ["Yoga Wibowo", "Vina Permata", "Kartika Tanjung"]),
    ("10:15 AM", ["Agus Kurniawan", "Fajar Tanjung", "Fitri Wibowo"]),
]

DEFAULT_MARQUEE = "★ Welcome to Retro Fever ★ Good luck, everyone! ★ Keep your table number handy ★"


# --------------------------------------------------------------------------- #
# Styling
# --------------------------------------------------------------------------- #
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bungee&family=Monoton&family=Righteous&display=swap');

.st-key-stage {
    background: linear-gradient(165deg, #2a0845 0%, #4b1163 52%, #7b1e5a 100%);
    border: 4px solid #ffb627;
    border-radius: 24px;
    padding: 0 1.5rem 1.6rem 1.5rem;
    gap: 1rem;
    box-shadow: 0 0 0 6px #2a0845, 0 0 0 11px #ff6b35, 0 20px 45px rgba(42, 8, 69, .45);
    overflow: hidden;
    margin: .4rem 0 1.8rem 0;
}
.st-key-stage [data-testid="stAudio"] {
    position: absolute; width: 1px; height: 1px; opacity: 0; pointer-events: none;
}

.rf-marquee {
    margin: 0 -1.5rem; overflow: hidden; white-space: nowrap;
    background: #ff6b35; color: #2a0845;
    font-family: 'Righteous', 'Arial Black', sans-serif; font-size: 1.05rem;
    padding: .45rem 0; border-bottom: 4px solid #ffb627;
}
.rf-marquee span { display: inline-block; padding-left: 100%; animation: rf-scroll 22s linear infinite; }
@keyframes rf-scroll { to { transform: translateX(-100%); } }

.rf-head { text-align: center; padding-top: .4rem; }
.rf-title {
    font-family: 'Monoton', 'Bungee', Impact, sans-serif;
    font-size: clamp(2.4rem, 7vw, 5rem); line-height: 1.1; letter-spacing: .06em;
    color: #ffb627; margin: 0;
    text-shadow: 0 0 12px rgba(255, 107, 53, .85), 0 0 32px rgba(230, 57, 119, .6);
}
.rf-sub {
    font-family: 'Bungee', Impact, sans-serif; color: #1fb5a8;
    font-size: clamp(1rem, 2.4vw, 1.6rem); letter-spacing: .35em; margin: .2rem 0 .6rem 0;
}
.rf-stripes {
    height: 12px; width: min(420px, 80%); margin: 0 auto; border-radius: 6px;
    background: linear-gradient(90deg, #ff6b35 0 25%, #ffb627 25% 50%, #1fb5a8 50% 75%, #e63977 75% 100%);
}

.rf-reel {
    background: #120320; border: 4px solid #ffb627; border-radius: 18px;
    padding: 1.4rem 1rem; min-height: 11.5rem; text-align: center;
    display: flex; flex-direction: column; justify-content: center; align-items: center; gap: .35rem;
    box-shadow: inset 0 0 28px rgba(255, 107, 53, .35), 0 0 24px rgba(255, 182, 39, .3);
}
.rf-reel-tag { font-family: 'Righteous', sans-serif; letter-spacing: .25em; color: #1fb5a8; font-size: 1rem; }
.rf-reel-name {
    font-family: 'Bungee', Impact, sans-serif; line-height: 1.1; word-break: break-word;
    font-size: clamp(1.8rem, 5.5vw, 4rem); color: #fff1d6;
    text-shadow: 0 0 14px rgba(255, 182, 39, .9);
}
.rf-reel-name.spin { color: #ffb627; filter: blur(.5px); }
.rf-reel-name.win { color: #ffb627; animation: rf-pop .6s ease-out; }
@keyframes rf-pop { 0% { transform: scale(.7); opacity: .2; } 70% { transform: scale(1.08); } 100% { transform: scale(1); opacity: 1; } }
.rf-reel-extra { font-family: 'Righteous', sans-serif; color: #ff9e7a; font-size: clamp(1rem, 2.4vw, 1.6rem); min-height: 1.7rem; }

.rf-wtitle { font-family: 'Bungee', Impact, sans-serif; color: #ffb627; text-align: center; font-size: 1.25rem; letter-spacing: .2em; margin: .2rem 0 .8rem 0; }
.rf-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: .85rem; }
.rf-card {
    background: linear-gradient(160deg, #fff1d6, #ffd9a0); color: #2a0845;
    border-radius: 14px; border-left: 8px solid #ff6b35; padding: .7rem 1rem; text-align: left;
    box-shadow: 0 6px 0 rgba(0, 0, 0, .25);
}
.rf-no { font-family: 'Bungee', Impact, sans-serif; color: #e63977; font-size: .9rem; }
.rf-wname { font-family: 'Righteous', sans-serif; font-size: 1.35rem; line-height: 1.2; word-break: break-word; }
.rf-wextra { font-family: 'Righteous', sans-serif; color: #7b1e5a; }

@media (prefers-reduced-motion: reduce) {
    .rf-marquee span { animation: none; padding-left: 1rem; }
    .rf-reel-name.win { animation: none; }
}
</style>
"""


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def md_escape(text: str) -> str:
    """Escape Markdown / HTML special characters in user supplied text."""
    return re.sub(r"([\\`*_{}\[\]()#+\-.!|~<>$&])", r"\\\1", str(text))


def header_html(event_name: str, marquee: str) -> str:
    parts = []
    if marquee.strip():
        parts.append(f'<div class="rf-marquee"><span>{esc(marquee.strip())}</span></div>')
    parts.append(
        '<div class="rf-head">'
        f'<div class="rf-title">{esc(event_name.strip() or "Retro Fever")}</div>'
        '<div class="rf-sub">Lucky Draw</div>'
        '<div class="rf-stripes"></div></div>'
    )
    return "".join(parts)


def reel_html(tag: str, name: str, extra: str = "", state: str = "idle") -> str:
    extra_html = esc(extra) if extra else "&nbsp;"
    return (
        '<div class="rf-reel">'
        f'<div class="rf-reel-tag">{esc(tag)}</div>'
        f'<div class="rf-reel-name {state}">{esc(name)}</div>'
        f'<div class="rf-reel-extra">{extra_html}</div>'
        "</div>"
    )


def static_reel_html(latest: list[dict]) -> str:
    if not latest:
        return reel_html("Ready when you are", "Press DRAW", "", "idle")
    if len(latest) == 1:
        w = latest[0]
        return reel_html("Winner", w["name"], w["extra"], "win")
    return reel_html(f"{len(latest)} winners", "Congratulations!", "", "win")


def winners_html(latest: list[dict]) -> str:
    cards = "".join(
        '<div class="rf-card">'
        f'<div class="rf-no">#{i}</div>'
        f'<div class="rf-wname">{esc(w["name"])}</div>'
        f'<div class="rf-wextra">{esc(w["extra"]) if w["extra"] else "&nbsp;"}</div>'
        "</div>"
        for i, w in enumerate(latest, 1)
    )
    return f'<div class="rf-wtitle">★ Winners ★</div><div class="rf-grid">{cards}</div>'


# --------------------------------------------------------------------------- #
# Sound effects (synthesised on the fly, no audio files needed)
# --------------------------------------------------------------------------- #
SR = 22050


def tick_schedule(spin_seconds: float) -> list[float]:
    """Times (s) at which the drum changes name. Starts fast, slows down."""
    times, t = [], 0.0
    while t < spin_seconds:
        times.append(t)
        p = t / spin_seconds
        t += 0.05 + 0.30 * p ** 2
    return times


def _to_wav(samples: list[float]) -> bytes:
    ints = [max(-32767, min(32767, int(s * 32767))) for s in samples]
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(struct.pack(f"<{len(ints)}h", *ints))
    return buf.getvalue()


@st.cache_data(show_spinner=False)
def spin_wav(spin_seconds: float) -> bytes:
    n = int((spin_seconds + 0.3) * SR)
    buf = [0.0] * n
    click_len = int(0.03 * SR)
    for t in tick_schedule(spin_seconds):
        p = t / spin_seconds
        freq = 1400 - 700 * p
        start = int(t * SR)
        for k in range(click_len):
            j = start + k
            if j >= n:
                break
            env = math.exp(-k / (0.006 * SR))
            buf[j] += 0.55 * env * math.sin(2 * math.pi * freq * k / SR)
    return _to_wav(buf)


@st.cache_data(show_spinner=False)
def win_wav() -> bytes:
    total = 1.7
    n = int(total * SR)
    buf = [0.0] * n
    notes = [
        (0.00, [523.25]),
        (0.13, [659.25]),
        (0.26, [783.99]),
        (0.39, [1046.50, 783.99, 659.25]),
    ]
    for start_s, freqs in notes:
        start = int(start_s * SR)
        for freq in freqs:
            for k in range(n - start):
                env = math.exp(-k / (0.30 * SR)) * min(1.0, k / (0.004 * SR))
                if env < 0.002:
                    break
                s = math.sin(2 * math.pi * freq * k / SR)
                square = 1.0 if s >= 0 else -1.0  # chiptune flavour
                buf[start + k] += 0.12 * env * (0.6 * square + 0.4 * s)
    return _to_wav(buf)


def play(placeholder, data: bytes) -> None:
    """Autoplay a hidden audio clip (needs a recent Streamlit; fails silently)."""
    try:
        placeholder.audio(data, format="audio/wav", autoplay=True)
    except TypeError:
        pass


def scroll_to_top() -> None:
    """Scroll the page back to the stage. The timestamp makes the iframe unique on every click."""
    script = (
        f"<html><body><script>/* {time.time()} */"
        "const doc = window.parent.document;"
        "const targets = [doc.querySelector('[data-testid=\"stMain\"]'),"
        " doc.querySelector('section.main'), doc.querySelector('.main'), window.parent];"
        "targets.forEach(t => { try { t && t.scrollTo({top: 0, behavior: 'smooth'}); } catch (e) {} });"
        "</script></body></html>"
    )
    if hasattr(st, "iframe"):  # newer Streamlit (st.components.v1.html is being removed)
        st.iframe(script, height=1)
    else:
        components.html(script, height=0)


# --------------------------------------------------------------------------- #
# Data helpers
# --------------------------------------------------------------------------- #
def make_sample_df() -> pd.DataFrame:
    names = [n.strip() for n in SAMPLE_NAMES_RAW.replace("\n", ",").split(",") if n.strip()]
    return pd.DataFrame(
        {"Name": names, "Table": [f"Meja {i % SAMPLE_TABLES + 1}" for i in range(len(names))]}
    )


def clean(value) -> str:
    try:
        if pd.isna(value):
            return ""
    except (TypeError, ValueError):
        pass
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


def normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    seen: dict[str, int] = {}
    cols = []
    for i, c in enumerate(df.columns):
        name = str(c).strip() or f"Column {i + 1}"
        if name in seen:
            seen[name] += 1
            name = f"{name} ({seen[name]})"
        else:
            seen[name] = 1
        cols.append(name)
    out = df.copy()
    out.columns = cols
    return out.reset_index(drop=True)


def read_upload(upload) -> tuple[pd.DataFrame | None, str | None]:
    """Read a CSV or the first sheet of an Excel file."""
    fname = upload.name.lower()
    try:
        if fname.endswith(".csv"):
            raw = upload.getvalue()
            last_err = None
            for enc in ("utf-8-sig", "latin-1"):
                for sep in (None, ","):
                    try:
                        df = pd.read_csv(
                            io.BytesIO(raw),
                            sep=sep,
                            engine="python",
                            encoding=enc,
                            dtype=str,
                        )
                        return normalise_columns(df), None
                    except Exception as exc:  # noqa: BLE001
                        last_err = exc
            return None, f"Could not read the CSV file: {last_err}"
        df = pd.read_excel(upload, sheet_name=0, dtype=str)
        return normalise_columns(df), None
    except Exception as exc:  # noqa: BLE001
        return None, f"Could not read the file: {exc}"


def guess_columns(df: pd.DataFrame) -> tuple[str, str]:
    lower = {c.lower(): c for c in df.columns}
    name_col = next(
        (lower[k] for k in ("name", "nama", "full name", "nama lengkap", "participant", "peserta") if k in lower),
        df.columns[0],
    )
    extra_col = next(
        (
            lower[k]
            for k in ("table", "meja", "info", "extra", "seat", "company", "department", "division")
            if k in lower and lower[k] != name_col
        ),
        NONE_LABEL,
    )
    return name_col, extra_col


def get_people() -> list[dict]:
    ss = st.session_state
    df = ss.df
    names = df[ss.name_col].tolist() if ss.name_col in df.columns else []
    extras = df[ss.extra_col].tolist() if ss.extra_col in df.columns else [""] * len(names)
    people = [{"id": i, "name": clean(n), "extra": clean(e)} for i, (n, e) in enumerate(zip(names, extras))]
    return [p for p in people if p["name"]]


def get_pool(people: list[dict]) -> list[dict]:
    ss = st.session_state
    if ss.remove_drawn:
        return [p for p in people if p["id"] not in ss.drawn]
    return list(people)


def now_label() -> str:
    tz = None
    try:
        tz = ZoneInfo(st.session_state.tz.strip())
    except Exception:  # noqa: BLE001
        pass
    return datetime.now(tz).strftime("%I:%M %p").lstrip("0")


# --------------------------------------------------------------------------- #
# Session state
# --------------------------------------------------------------------------- #
def load_sample_state() -> None:
    ss = st.session_state
    df = make_sample_df()
    ss.df = df
    ss.source = SAMPLE
    ss.name_col, ss.extra_col = "Name", "Table"
    ss.drawn, ss.history, ss.latest = set(), [], []
    lookup = {n: i for i, n in enumerate(df["Name"])}
    for label, names in SEED_HISTORY:
        winners = []
        for n in names:
            i = lookup.get(n)
            if i is not None:
                ss.drawn.add(i)
                winners.append({"name": n, "extra": df.at[i, "Table"]})
        ss.history.append({"time": label, "winners": winners})


def load_uploaded_state(df: pd.DataFrame, signature: str) -> None:
    ss = st.session_state
    ss.df = df
    ss.source = signature
    ss.name_col, ss.extra_col = guess_columns(df)
    ss.drawn, ss.history, ss.latest = set(), [], []


def init_state() -> None:
    ss = st.session_state
    if "initialised" in ss:
        return
    load_sample_state()
    ss.n_winners = 1
    ss.remove_drawn = True
    ss.spin_time = 5
    ss.sound = True
    ss.event_name = "Retro Fever"
    ss.marquee_text = DEFAULT_MARQUEE
    ss.tz = "Asia/Jakarta"
    ss.initialised = True


def reset_draws() -> None:
    ss = st.session_state
    ss.drawn, ss.history, ss.latest = set(), [], []
    ss.confirm_reset = False


# --------------------------------------------------------------------------- #
# Renderers for the operator area (called again after a draw)
# --------------------------------------------------------------------------- #
def render_status(ph, people: list[dict]) -> None:
    ss = st.session_state
    ids = {p["id"] for p in people}
    pool = len(get_pool(people))
    drawn = len(ss.drawn & ids)
    ph.markdown(f"**{pool} of {len(people)} names** are in the pool. {drawn} have already been drawn.")


def render_participants(ph, people: list[dict]) -> None:
    drawn = st.session_state.drawn
    table = pd.DataFrame(
        {
            "#": [p["id"] + 1 for p in people],
            "Name": [p["name"] for p in people],
            "Info": [p["extra"] for p in people],
            "Drawn": ["✓" if p["id"] in drawn else "" for p in people],
        }
    )
    with ph.container():
        st.markdown("**Participant list**")
        st.dataframe(table, hide_index=True, height=320)


def render_history(ph) -> None:
    history = st.session_state.history
    with ph.container():
        if not history:
            st.caption("No draws yet.")
        for entry in history:
            st.markdown(f"**{md_escape(entry['time'])}**, {len(entry['winners'])} drawn")
            st.markdown(", ".join(md_escape(w["name"]) for w in entry["winners"]))


def winners_csv() -> bytes:
    rows = []
    for entry in reversed(st.session_state.history):  # oldest first
        for i, w in enumerate(entry["winners"], 1):
            rows.append({"Time": entry["time"], "Order": i, "Name": w["name"], "Info": w["extra"]})
    df = pd.DataFrame(rows, columns=["Time", "Order", "Name", "Info"])
    return df.to_csv(index=False).encode("utf-8-sig")


# --------------------------------------------------------------------------- #
# Page
# --------------------------------------------------------------------------- #
st.markdown(CSS, unsafe_allow_html=True)
init_state()
ss = st.session_state

people = get_people()
pool = get_pool(people)

# ---- Stage (top of the page) ---------------------------------------------- #
stage = st.container(key="stage")
with stage:
    st.markdown(header_html(ss.event_name, ss.marquee_text), unsafe_allow_html=True)
    reel_ph = st.empty()
    winners_ph = st.empty()
    spin_audio_ph = st.empty()
    win_audio_ph = st.empty()

# ---- Operator controls ------------------------------------------------------ #
st.caption(
    "Operator controls. Show only the section above on the stage screen. "
    "Pressing DRAW scrolls the page back to the top before the drum spins."
)

st.subheader("Draw")
max_k = max(1, len(pool))
if ss.n_winners > max_k:
    ss.n_winners = max_k
col_n, col_remove = st.columns([1, 2])
col_n.number_input("Number of winners", min_value=1, max_value=max_k, step=1, key="n_winners")
col_remove.checkbox("Remove drawn names from the pool", key="remove_drawn")
status_ph = st.empty()
render_status(status_ph, people)

draw_requested = st.button("🎰 DRAW", type="primary", disabled=len(pool) == 0)
selected: list[dict] = []
if draw_requested and pool:
    k = min(int(ss.n_winners), len(pool))
    selected = random.SystemRandom().sample(pool, k)
    scroll_to_top()
if not pool:
    st.warning("Every name has been drawn. Reset the draws below or load a new list.")

# ---- Participants ------------------------------------------------------------ #
st.subheader("Participants")
upload = st.file_uploader(
    "Load a CSV or Excel file",
    type=["csv", "xlsx", "xls"],
    help="Click to choose a file, or drop it here. The first sheet is used.",
)
if upload is not None:
    signature = f"{upload.name}:{upload.size}"
    if ss.source != signature:
        new_df, error = read_upload(upload)
        if error or new_df is None or new_df.empty:
            st.error(error or "The file has no rows.")
        else:
            load_uploaded_state(new_df, signature)
            st.rerun()
elif ss.source != SAMPLE:
    load_sample_state()
    st.rerun()

if ss.source == SAMPLE:
    st.caption(f"This is a sample list of {len(ss.df)} names. Load your own file to replace it.")
else:
    st.caption(f"Loaded {len(ss.df)} rows from {ss.source.rsplit(':', 1)[0]}.")

columns = list(ss.df.columns)
col_a, col_b = st.columns(2)
col_a.selectbox("Name column", columns, key="name_col")
col_b.selectbox(
    "Extra info column",
    [NONE_LABEL] + columns,
    key="extra_col",
    help="The extra info appears under each winner's name, for example a table number.",
)
participants_ph = st.empty()
render_participants(participants_ph, people)

# ---- Settings ----------------------------------------------------------------- #
st.subheader("Settings")
s1, s2 = st.columns(2)
s1.slider("Spin time (seconds)", min_value=1, max_value=15, key="spin_time")
s2.checkbox("Sound effects", key="sound")
s1.text_input("Event name", key="event_name")
s2.text_input("Marquee text", key="marquee_text")
s1.text_input(
    "Timezone for history times",
    key="tz",
    help="IANA name such as Asia/Jakarta, Asia/Makassar or UTC.",
)
try:
    ZoneInfo(ss.tz.strip())
except Exception:  # noqa: BLE001
    s1.warning("Unknown timezone. The server's local time is used instead.")

# ---- History ------------------------------------------------------------------ #
st.subheader("History")
history_ph = st.empty()
render_history(history_ph)
actions_ph = st.empty()

# ---- Fill the stage (runs the drum animation when DRAW was pressed) ----------- #
if selected:
    winners_ph.empty()
    spin_seconds = float(ss.spin_time)
    if ss.sound:
        play(spin_audio_ph, spin_wav(spin_seconds))
    time.sleep(0.4)  # give the browser a moment to scroll to the top

    t0 = time.perf_counter()
    for t in tick_schedule(spin_seconds):
        delay = t0 + t - time.perf_counter()
        if delay > 0:
            time.sleep(delay)
        p = random.choice(people)
        reel_ph.markdown(reel_html("Drawing…", p["name"], p["extra"], "spin"), unsafe_allow_html=True)
    delay = t0 + spin_seconds - time.perf_counter()
    if delay > 0:
        time.sleep(delay)
    spin_audio_ph.empty()

    # Commit the result
    latest = [{"name": w["name"], "extra": w["extra"]} for w in selected]
    ss.drawn |= {w["id"] for w in selected}
    ss.history.insert(0, {"time": now_label(), "winners": latest})
    ss.latest = latest

    reel_ph.markdown(static_reel_html(latest), unsafe_allow_html=True)
    winners_ph.markdown(winners_html(latest), unsafe_allow_html=True)
    if ss.sound:
        play(win_audio_ph, win_wav())
    st.balloons()

    render_status(status_ph, people)
    render_participants(participants_ph, people)
    render_history(history_ph)
else:
    reel_ph.markdown(static_reel_html(ss.latest), unsafe_allow_html=True)
    if ss.latest:
        winners_ph.markdown(winners_html(ss.latest), unsafe_allow_html=True)

# Widgets that depend on the final history are created last, so they never hold stale data.
with actions_ph.container():
    b1, b2 = st.columns(2)
    b1.download_button(
        "Download winners (CSV)",
        data=winners_csv(),
        file_name="retro_fever_winners.csv",
        mime="text/csv",
        disabled=not ss.history,
        key="dl_winners",
    )
    confirm = b2.checkbox("Confirm reset", key="confirm_reset")
    b2.button(
        "Reset all draws",
        on_click=reset_draws,
        disabled=not confirm,
        help="Clears the history and puts every name back in the pool.",
        key="btn_reset",
    )
