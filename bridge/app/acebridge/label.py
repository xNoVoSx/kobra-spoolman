"""Read a filament box/spool label: the app sends the recognised text lines and barcodes, this module proposes
what to create in Spoolman.

Nothing is written here. The app shows the proposal as a form and then uses the normal endpoints (vendor, filament,
spool). Labels differ a lot and text recognition makes mistakes, so every value is only a suggestion.

The barcode is remembered in Spoolman itself (filament field article_number): the next spool with the same code is
recognised without reading the text.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from .i18n import tr
from .spoolman import extra_value

# longest first: "PETG-CF" before "PETG", "PLA+" before "PLA"
MATERIALS = ("PETG-CF", "PETG-GF", "PLA-CF", "PA6-CF", "PA12-CF", "PA-CF", "PA-GF", "PPA-CF", "ABS-GF",
             "PLA+", "PETG", "PCTG", "PLA", "ABS", "ASA", "TPU", "PVA", "HIPS", "PA6", "PA12", "PC", "PA")
BRANDS = ("Sunlu", "eSUN", "Anycubic", "Bambu Lab", "Polymaker", "PolyTerra", "Elegoo", "Creality", "Prusament",
          "Overture", "Jayo", "Kingroon", "Geeetech", "Eryone", "Qidi", "Fiberlogy", "Extrudr", "Das Filament",
          "Fillamentum", "colorFabb", "Spectrum", "3DJake", "Azurefilm", "Amolen", "Ziro", "Inland", "Hatchbox")

# colour names on labels -> RRGGBB; two words before one ("sky blue" before "blue")
COLOURS: Tuple[Tuple[str, str, str], ...] = (
    ("lavender purple", "685BC7", tr("Lavender purple")), ("mint green", "7FD6B0", tr("Mint green")),
    ("sky blue", "4FB0E8", tr("Sky blue")), ("navy blue", "1F2A5C", tr("Navy blue")),
    ("olive green", "6B7030", tr("Olive green")), ("grass green", "4CA53A", tr("Grass green")),
    ("light grey", "BDBDBD", tr("Light grey")), ("light gray", "BDBDBD", tr("Light grey")),
    ("dark grey", "505050", tr("Dark grey")), ("dark gray", "505050", tr("Dark grey")),
    ("black", "000000", tr("Black")), ("white", "FFFFFF", tr("White")), ("grey", "8E8E8E", tr("Grey")),
    ("gray", "8E8E8E", tr("Grey")), ("silver", "C0C0C0", tr("Silver")), ("red", "D32F2F", tr("Red")),
    ("orange", "F57C00", tr("Orange")), ("yellow", "F6D32D", tr("Yellow")), ("green", "2E9E48", tr("Green")),
    ("blue", "1E63C8", tr("Blue")), ("purple", "7B3FB5", tr("Purple")), ("violet", "7B3FB5", tr("Purple")),
    ("magenta", "C52E79", tr("Magenta")), ("pink", "EC7FB0", tr("Pink")), ("brown", "7A4E2D", tr("Brown")),
    ("beige", "D9C5A0", tr("Beige")), ("gold", "C9A23A", tr("Gold")), ("cyan", "00B8D4", tr("Cyan")),
    ("transparent", "E8E8E8", tr("Transparent")), ("clear", "E8E8E8", tr("Transparent")),
)

# words that belong to the product line's name, in the order they are written on the label
LINE_WORDS = ("high speed", "high-speed", "rapid", "matte", "silk", "basic", "tough", "meta", "marble", "galaxy",
              "wood", "glow")
# per colour or per spool, never taken over from a sibling filament
OWN_VALUES = {"pa_table", "pressure_advance", "z_offset"}
COPY_NATIVE = ("price", "density", "diameter", "weight", "spool_weight", "settings_extruder_temp",
               "settings_bed_temp")

_RANGE = r"(\d{2,3})\s*(?:°\s*C|℃|°)?\s*[-–—~]\s*(\d{2,3})"
MAX_LINES, MAX_LEN = 80, 200


def clean_lines(lines: Any) -> List[str]:
    return [str(x).strip()[:MAX_LEN] for x in (lines or [])[:MAX_LINES] if str(x).strip()]


def clean_barcodes(codes: Any) -> List[str]:
    """Codes usable as an article number: no web addresses (QR codes to the maker's shop)."""
    out = []
    for c in (codes or [])[:10]:
        c = str(c).strip()
        if 6 <= len(c) <= 64 and "://" not in c and " " not in c:
            out.append(c)
    return out


def _material(text: str) -> Tuple[Optional[str], Optional[str]]:
    """Material and version of the product line ("PETG2.0" -> PETG, 2.0; "PLA+ 2.0" -> PLA+, 2.0)."""
    for m in MATERIALS:
        hit = re.search(rf"(?<![A-Z]){re.escape(m)}(?![A-Z+\-])(?:\s*([1-9]\.0))?", text, re.IGNORECASE)
        if hit:
            return m, hit.group(1)
    return None, None


def _colour(text: str) -> Optional[Tuple[str, str, str]]:
    low = text.lower()
    return next((c for c in COLOURS if re.search(rf"(?<![a-z]){c[0]}(?![a-z])", low)), None)


def _ranges(text: str, words: str, lo: int, hi: int) -> List[List[int]]:
    out = []
    for hit in re.finditer(rf"(?:{words})[^\d\n]{{0,20}}{_RANGE}", text, re.IGNORECASE):
        a, b = int(hit.group(1)), int(hit.group(2))
        if lo <= a <= b <= hi:
            out.append([a, b])
    return out


def _weight(text: str) -> Optional[float]:
    hit = re.search(r"(?<![\d.,])(\d(?:[.,]\d{1,2})?)\s*kg(?![a-z])", text, re.IGNORECASE)
    if hit:
        return float(hit.group(1).replace(",", ".")) * 1000
    hit = re.search(r"(?<![\d.,\-])([1-9]\d{2,3})\s*g(?![a-z/])", text, re.IGNORECASE)
    return float(hit.group(1)) if hit else None


def read_label(lines: List[str]) -> Dict[str, Any]:
    """Only what stands on the label."""
    text = "\n".join(lines)
    material, version = _material(text)
    colour = _colour(text)
    words = [w for w in LINE_WORDS if re.search(rf"(?<![a-z]){w}(?![a-z])", text, re.IGNORECASE)]
    line = None
    if material:
        line = " ".join([material] + ([version] if version else []) + [w.title() for w in words])
    brand = next((b for b in BRANDS
                  if re.search(rf"(?<![a-z]){re.escape(b)}(?![a-z])", text, re.IGNORECASE)), None)
    diameter = re.search(r"(?<!\d)(1[.,]75|2[.,]85)\s*m?m?", text)
    return {
        "material": material, "line": line, "brand": brand,
        "colour": colour[0] if colour else None, "color_hex": colour[1] if colour else None,
        "diameter": float(diameter.group(1).replace(",", ".")) if diameter else None,
        "weight": _weight(text),
        "nozzle": _ranges(text, r"print(?:ing)?\s*temp\w*|nozzle(?:\s*temp\w*)?|extruder", 150, 450),
        "bed": next(iter(_ranges(text, r"bed(?:\s*temp\w*)?|platform(?:\s*temp\w*)?|hot\s*plate", 0, 150)), None),
    }


def _norm(s: Any) -> str:
    return re.sub(r"[^a-z0-9+]", "", str(s or "").lower())


def _vendor_of(f: Dict[str, Any]) -> Dict[str, Any]:
    return f.get("vendor") or {}


def _siblings(filaments: List[Dict[str, Any]], read: Dict[str, Any], vendor_id: Optional[int]) -> List[Dict[str, Any]]:
    """Filaments of the same material, preferring the same product line."""
    same = [f for f in filaments if str(f.get("material") or "").upper() == read["material"]
            and (vendor_id is None or _vendor_of(f).get("id") == vendor_id)]
    line = [f for f in same if _norm(f.get("name")).startswith(_norm(read["line"]))]
    return line or ([] if vendor_id is None else same)


def propose(lines: List[str], barcodes: List[str], filaments: List[Dict[str, Any]],
            vendors: List[Dict[str, Any]], colour_name: Any = None) -> Dict[str, Any]:
    """filaments/vendors: from Spoolman, without the templates. colour_name: translated name for the new filament."""
    read = read_label(lines)
    codes = clean_barcodes(barcodes)
    known = next(((f, c) for c in codes for f in filaments if str(f.get("article_number") or "") == c), None)
    out: Dict[str, Any] = {"read": read, "barcode": codes[0] if codes else None, "match": None,
                           "vendor_id": None, "vendor": read["brand"], "name": None, "color_hex": read["color_hex"],
                           "filament": {}, "copied_from": None}
    if known:
        f, code = known
        out.update(match=f["id"], barcode=code, vendor_id=_vendor_of(f).get("id"),
                   vendor=_vendor_of(f).get("name"), name=f.get("name"), color_hex=f.get("color_hex"))
        return out

    vendor = next((v for v in vendors if read["brand"] and _norm(v.get("name")) == _norm(read["brand"])), None)
    if vendor is None and not read["brand"] and read["material"]:
        # no maker on the label: the product line tells it if only one vendor has it ("PETG 2.0")
        owners = {_vendor_of(f).get("id") for f in _siblings(filaments, read, None)}
        if len(owners) == 1 and read["line"] != read["material"]:
            vendor = next((v for v in vendors if v.get("id") in owners), None)
    if vendor:
        out.update(vendor_id=vendor["id"], vendor=vendor.get("name"))

    english = read["colour"]
    local = None
    if english:
        label = next(c[2] for c in COLOURS if c[0] == english)
        local = colour_name(label) if colour_name else label
    if read["line"]:
        out["name"] = f"{read['line']} {local or ''}".strip()

    siblings = _siblings(filaments, read, out["vendor_id"]) if read["material"] and out["vendor_id"] else []
    if english and siblings:
        wanted = {_norm(f"{read['line']} {n}") for n in (english, local) if n}
        same = [f for f in siblings if _norm(f.get("name")) in wanted]
        if len(same) == 1:
            f = same[0]
            out.update(match=f["id"], name=f.get("name"), color_hex=f.get("color_hex"))
            return out

    body: Dict[str, Any] = {}
    if read["material"]:
        body["material"] = read["material"]
    if siblings:
        src = max(siblings, key=lambda f: f.get("id", 0))
        out["copied_from"] = f"{out['vendor'] or ''} {src.get('name') or ''}".strip()
        body.update({k: src[k] for k in COPY_NATIVE if src.get(k) is not None})
        body["extra"] = {k: extra_value(src, k) for k in (src.get("extra") or {}) if k not in OWN_VALUES}
    else:
        if read["nozzle"]:
            a, b = max(read["nozzle"])            # the fast range: what a Kobra S1 prints at
            body["settings_extruder_temp"] = round((a + b) / 2 / 5) * 5
        if read["bed"]:
            body["settings_bed_temp"] = round(sum(read["bed"]) / 2 / 5) * 5
    for key in ("diameter", "weight"):
        if read[key]:
            body[key] = read[key]
    out["filament"] = body
    return out
