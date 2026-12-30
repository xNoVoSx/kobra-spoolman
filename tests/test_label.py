"""Filament label photo -> proposal for Spoolman (label.py). The text lines are what a phone reads from real labels."""

from __future__ import annotations

from acebridge import label

SUNLU_BLACK = ["PETG2.0 Black Ø1.75mm", "07460927E 1kg", "Print Temp:230-240℃ 50-100mm/s Bed temp:70-90℃",
               "Print Temp:240-270℃ 100-200mm/s", "Spool Temperature Resistance : <70℃"]
VENDORS = [{"id": 2, "name": "Sunlu"}, {"id": 3, "name": "Anycubic"}]


def filament(fid, name, vendor, material="PETG", **more):
    return {"id": fid, "name": name, "material": material, "vendor": next(v for v in VENDORS if v["id"] == vendor),
            "density": 1.22, "diameter": 1.75, "weight": 1000.0, "price": 11.99, "settings_extruder_temp": 250,
            "settings_bed_temp": 75, "extra": {"vorlage": "\"Template PETG\"", "pa_table": "\"{}\"",
                                              "pressure_advance": "0.04"}, **more}


LAVENDER = filament(8, "PETG 2.0 Lavendelviolett", 2)
ANYCUBIC = filament(12, "PETG Schwarz", 3)


def test_read_label():
    r = label.read_label(SUNLU_BLACK)
    assert (r["material"], r["line"], r["colour"], r["color_hex"]) == ("PETG", "PETG 2.0", "black", "000000")
    assert (r["diameter"], r["weight"], r["brand"]) == (1.75, 1000.0, None)
    assert r["nozzle"] == [[230, 240], [240, 270]] and r["bed"] == [70, 90]


def test_materials_and_weights():
    assert label.read_label(["eSUN PLA+ 1.75mm 1000g"])["line"] == "PLA+"
    assert label.read_label(["PETG-CF Black 0.75 kg"])["material"] == "PETG-CF"
    assert label.read_label(["PETG-CF Black 0.75 kg"])["weight"] == 750.0
    assert label.read_label(["High Speed PLA Matte Sky Blue"])["line"] == "PLA High Speed Matte"
    assert label.read_label(["High Speed PLA Matte Sky Blue"])["colour"] == "sky blue"
    assert label.read_label(["Capacity 200-300g/m2", "Plastic"])["material"] is None


def test_new_colour_of_a_known_line_takes_the_siblings_values_but_not_its_pa():
    p = label.propose(SUNLU_BLACK, ["07460927E"], [LAVENDER, ANYCUBIC], VENDORS, colour_name=lambda t: "Schwarz")
    assert p["match"] is None and p["barcode"] == "07460927E"
    assert (p["vendor_id"], p["vendor"], p["name"], p["color_hex"]) == (2, "Sunlu", "PETG 2.0 Schwarz", "000000")
    assert p["copied_from"] == "Sunlu PETG 2.0 Lavendelviolett"
    f = p["filament"]
    assert (f["material"], f["density"], f["settings_extruder_temp"], f["price"]) == ("PETG", 1.22, 250, 11.99)
    assert f["extra"] == {"vorlage": "Template PETG"}


def test_existing_filament_by_name_and_by_barcode():
    black = filament(15, "PETG 2.0 Schwarz", 2)
    p = label.propose(SUNLU_BLACK, [], [LAVENDER, black], VENDORS, colour_name=lambda t: "Schwarz")
    assert p["match"] == 15 and p["filament"] == {}
    coded = filament(16, "anything", 2, article_number="07460927E")
    p = label.propose(["unreadable"], ["https://shop.example/x", "07460927E"], [black, coded], VENDORS)
    assert p["match"] == 16 and p["barcode"] == "07460927E"


def test_unknown_brand_and_line_takes_the_temperatures_from_the_label():
    p = label.propose(SUNLU_BLACK, [], [], VENDORS)
    assert p["vendor_id"] is None and p["vendor"] is None and p["name"] == "PETG 2.0 Black"
    assert p["filament"] == {"material": "PETG", "settings_extruder_temp": 255, "settings_bed_temp": 80,
                             "diameter": 1.75, "weight": 1000.0}


def test_a_line_two_vendors_have_is_not_guessed():
    other = filament(20, "PETG 2.0 Red", 3)
    assert label.propose(SUNLU_BLACK, [], [LAVENDER, other], VENDORS)["vendor_id"] is None
