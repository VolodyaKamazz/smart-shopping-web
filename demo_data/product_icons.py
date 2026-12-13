import re
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

IMAGES_DIR = Path(__file__).resolve().parent.parent / "static" / "demo_images"
IMAGES_BASE_URL = "http://127.0.0.1:8000/static/demo_images"

COLORS = {
    "smartphones": ("#2563eb", "#eff4ff"), "laptops": ("#7c3aed", "#f4f0ff"),
    "tablets": ("#0891b2", "#ecfaff"), "headphones": ("#db2777", "#fff0f7"),
    "smartwatches": ("#ea580c", "#fff4ec"), "tvs": ("#4f46e5", "#f0f0ff"),
    "consoles": ("#dc2626", "#fff0f0"), "gpus": ("#16a34a", "#effaf2"),
    "ssd": ("#ca8a04", "#fffae8"), "routers": ("#0d9488", "#ecfdfa"),
    "monitors": ("#9333ea", "#f7f0ff"), "washers": ("#0284c7", "#ecf7ff"),
    "fridges": ("#475569", "#f1f5f9"),
    "tshirts": ("#e11d48", "#fff1f3"), "hoodies": ("#7c3aed", "#f5f0ff"),
    "jeans": ("#1d4ed8", "#eef3ff"), "jackets": ("#b45309", "#fff6e8"),
    "sneakers": ("#059669", "#ecfdf5"),
}

_TRANSLIT = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
                     ["a", "b", "v", "g", "d", "e", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s",
                      "t", "u", "f", "h", "c", "ch", "sh", "sch", "", "y", "", "e", "yu", "ya"]))


def slug(text):
    text = "".join(_TRANSLIT.get(ch, ch) for ch in text.lower().replace("+", "-plus-"))
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def icon_name(prod):
    return "-".join(part for part in (prod["cat"], slug(prod["vendor"]), slug(prod["model"])) if part)[:120]


def picture_url(prod, base=IMAGES_BASE_URL):
    return f"{base}/{icon_name(prod)}.svg"


def _icon(cat):
    s = 'fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
    shapes = {
        "smartphones": '<rect x="48" y="8" width="64" height="144" rx="12"/><path d="M72 22h16"/><circle cx="80" cy="134" r="4"/>',
        "laptops": '<rect x="26" y="26" width="108" height="70" rx="7"/><path d="M8 120h144l-12-24H20z"/><path d="M68 108h24"/>',
        "tablets": '<rect x="14" y="30" width="132" height="100" rx="12"/><circle cx="132" cy="80" r="4"/>',
        "headphones": '<path d="M28 100V84a52 52 0 0 1 104 0v16"/><rect x="18" y="96" width="26" height="46" rx="10"/><rect x="116" y="96" width="26" height="46" rx="10"/>',
        "smartwatches": '<path d="M58 8h44l6 26H52zM52 126h56l-6 26H58z"/><rect x="38" y="34" width="84" height="92" rx="20"/><path d="M80 56v26l16 10"/>',
        "tvs": '<rect x="10" y="22" width="140" height="94" rx="8"/><path d="M52 140h56M80 116v24"/>',
        "consoles": '<path d="M38 52h84c16 0 24 14 28 40l4 28c2 12-12 20-22 10l-14-16H42l-14 16c-10 10-24 2-22-10l4-28c4-26 12-40 28-40z"/><path d="M48 76v20M38 86h20"/><circle cx="108" cy="80" r="4"/><circle cx="122" cy="92" r="4"/>',
        "gpus": '<rect x="8" y="40" width="144" height="72" rx="8"/><circle cx="54" cy="76" r="22"/><circle cx="106" cy="76" r="22"/><path d="M54 62v28M40 76h28M106 62v28M92 76h28M24 112v14h40v-14"/>',
        "ssd": '<rect x="18" y="26" width="124" height="108" rx="12"/><rect x="40" y="48" width="38" height="26" rx="4"/><rect x="88" y="48" width="32" height="26" rx="4"/><path d="M40 100h80M40 116h50"/>',
        "routers": '<rect x="14" y="88" width="132" height="50" rx="10"/><path d="M34 88L22 30M126 88l12-58"/><circle cx="46" cy="113" r="3"/><circle cx="62" cy="113" r="3"/><circle cx="78" cy="113" r="3"/><path d="M60 62a28 28 0 0 1 40 0M70 74a14 14 0 0 1 20 0"/>',
        "monitors": '<rect x="10" y="16" width="140" height="94" rx="8"/><path d="M80 110v28M50 144h60"/>',
        "washers": '<rect x="28" y="8" width="104" height="144" rx="12"/><circle cx="80" cy="92" r="34"/><path d="M62 94a20 20 0 0 1 36 0"/><path d="M28 36h104"/><circle cx="46" cy="22" r="3"/><circle cx="60" cy="22" r="3"/>',
        "tshirts": '<path d="M56 12L14 36l16 34 16-8v86h68V62l16 8 16-34-42-24c-4 14-14 22-24 22S60 26 56 12z"/>',
        "hoodies": '<path d="M52 14c4 12 14 20 28 20s24-8 28-20l40 22-12 38-18-6v78H42V68l-18 6L12 36z"/><path d="M62 40v22M98 40v22M54 112h52v22H54z"/>',
        "jeans": '<path d="M38 8h84l10 144h-40L80 62l-12 90H28z"/><path d="M38 24h84M80 24v38"/><path d="M50 40h16"/>',
        "jackets": '<path d="M54 8h52l38 26-8 56-16-6v68H40V84l-16 6-8-56z"/><path d="M80 8v144M54 8l26 32 26-32"/><path d="M60 100h12M88 100h12"/>',
        "sneakers": '<path d="M10 104V54c18 2 28-8 34-24l22 18c8 6 18 8 30 10l46 22c8 4 8 16 8 24z"/><path d="M10 120h148v14H10z"/><path d="M52 64l-8 12M70 72l-8 12M88 80l-8 12"/>',
        "fridges": '<rect x="38" y="6" width="84" height="148" rx="10"/><path d="M38 62h84M52 24v22M52 78v34"/>',
    }
    return f'<g {s}>{shapes[cat]}</g>'


def _lines(text, width, limit):
    lines = textwrap.wrap(text, width=width, break_long_words=True) or [""]
    if len(lines) > limit:
        lines = lines[:limit]
        lines[-1] = lines[-1][:width - 1].rstrip() + "…"
    return lines


def render(prod):
    color, background = COLORS[prod["cat"]]
    model = prod["model"]
    size = 22 if len(model) <= 36 else 19
    lines = _lines(model, 26 if size == 22 else 30, 3)
    title = escape(f'{prod["vendor"]} {prod["model"]}', {'"': "&quot;"})
    text = "".join(f'<text x="200" y="{318 + i * (size + 6)}" text-anchor="middle" font-size="{size}" fill="#1f2937">{escape(line)}</text>'
                   for i, line in enumerate(lines))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400" role="img" '
        f'aria-label="{title}"><title>{title}</title>'
        f'<rect width="400" height="400" rx="28" fill="{background}"/>'
        f'<rect x="8" y="8" width="384" height="384" rx="22" fill="none" stroke="{color}" stroke-opacity=".25" stroke-width="2"/>'
        f'<g transform="translate(120 52)" color="{color}">{_icon(prod["cat"])}</g>'
        f'<g font-family="Segoe UI, Roboto, Arial, sans-serif">'
        f'<text x="200" y="272" text-anchor="middle" font-size="24" font-weight="700" letter-spacing="1.5" fill="{color}">{escape(prod["vendor"].upper())}</text>'
        f'{text}</g></svg>\n'
    )


def write_icons(products, directory=IMAGES_DIR):
    directory.mkdir(parents=True, exist_ok=True)
    names = set()
    for prod in products:
        name = icon_name(prod)
        assert name not in names, f"повторяется имя иконки: {name}"
        names.add(name)
        (directory / f"{name}.svg").write_text(render(prod), encoding="utf-8")
    for old in directory.glob("*.svg"):
        if old.stem not in names:
            old.unlink()
    return len(names)
