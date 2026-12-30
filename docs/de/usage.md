# Im Alltag

[English](../usage.md) · [Zurück zur README](../../README.de.md)

## Weboberfläche und App

Alles, was du am Drucker machst, läuft über die **Weboberfläche** (`http://<docker-host>:7913`) oder
die **Android-App**. Beide zeigen dieselben Daten der Bridge; die App kann zusätzlich NFC-Tags lesen
und schreiben. Spoolmans eigene Oberfläche brauchst du nur noch für Dinge, die die Bridge nicht
abdeckt (z.B. einen Hersteller umbenennen).

| Bildschirmbreite | Aufbau |
|---|---|
| Handy | Leiste unten: *Übersicht*, *Filament*, *Drucke*, *Mehr* |
| Desktop | Seitenleiste links: *Übersicht*, *Filament* (Spulen und Sorten), *Drucke*, *ACE*, *Terminal*, *Logs*, Geräte, Einstellungen |
| Ultrawide (ab 3000 px, z.B. 5120×1440) | die Übersicht passt auf einen Bildschirm: Drucker mit großer Kamera, Slots mit Trockner und ACE, Meldungen und Status |

Die **Übersicht** ist der Druckermonitor: Kamera (das Modell nur während eines Drucks), Druckstatus,
Druckerdaten, **Meldungen** und die vier Slots mit Trockner und ACE-Einstellungen. Spulen, Sorten
und die Druckhistorie verwaltest du auf eigenen Seiten.

**Meldungen** zeigt, nach Wichtigkeit, was Aufmerksamkeit braucht: Druck pausiert oder Fehler, Slot
ohne Material am Drucker, eine Spule, die **für den laufenden Druck nicht reicht** (die Bridge liest
die Druckdatei: was jedes Werkzeug noch druckt plus das Spülen der noch kommenden Farbwechsel, 5 %
Reserve), Spule fast leer (< 100 g), Buchungen noch nicht in Spoolman, Spoolman nicht erreichbar,
hohe Feuchte bei ausgeschalteter Automatik, ein gerade beendeter Druck. Darunter **Status**: Drucker,
Spoolman, Kamera (Bildrate, Zuschauer), gekoppelte App und Orca-Plugin (zuletzt gesehen) und die Bridge.

Tastatur (Desktop): `/` suchen, `n` neue Spule, `↑` `↓` Spule wählen, `Esc` schließen.
Rechtsklick auf eine Spule → in einen Slot legen, ins Regal, archivieren.

Die Weboberfläche fragt einmal pro Browser nach dem Koppeln ([Installation](installation.md#4-das-erste-gerät-koppeln)).
*Nur ansehen* überspringt das – alles ist sichtbar, Knöpfe, die etwas ändern, führen zum Koppeln.

## Ein neues Filament kommt

In der Weboberfläche unter **Filamente → Neu** anlegen, in der App über **Neu → Nicht dabei? Neues Filament**
oder direkt in Spoolman.

| Feld | Eintrag |
|---|---|
| Hersteller, Name | z.B. *Sunlu*, *PETG 2.0 Lavendel* – die Farbe gehört in den Namen |
| Material | `PLA`, `PETG`, `PLA Silk` … (der Grundtyp bestimmt den Orca-Filamenttyp) |
| Farbe | Hex-Farbe; bei Anycubic-Spulen die Farbe nehmen, die die ACE meldet, damit der Slot-Abgleich passt |
| Dichte, Durchmesser, Gewicht, Preis | vom Etikett / aus dem Shop |
| **Vorlage** *oder* **Orca-Basisprofil** | siehe unten |
| Alles andere | nur, was du abweichend willst – leere Felder zeigen den geerbten Wert grau als Platzhalter |

**Vorlage oder Basisprofil?**

- **Vorlage** (`Vorlage PETG`, …): allgemeine Startwerte, gepflegt in Spoolman. Passt für die meisten
  Fremd-Filamente. Leer lassen → die Vorlage wird nach Material gewählt.
- **Orca-Basisprofil**: der genaue Name eines Orca-Systemprofils, z.B.
  `Anycubic PLA Silk @Anycubic Kobra S1 0.4 nozzle`. Der Editor bietet die Namen an, die das
  Orca-Plugin gemeldet hat. Nimm es, wenn Orca schon ein abgestimmtes Profil mitbringt – die Vorlage
  wird dann komplett ignoriert.

Reihenfolge (später gewinnt): *Orca-Basisprofil* ← *Vorlage* ← *Filament-Felder* ← *Orca-Overrides*.
Nennen weder Filament noch Vorlage ein Basisprofil, gilt `Generic <Material> @System` (z.B.
`Generic PLA @System` für PLA+). Der Name wird ohne Groß/klein und mit optionalem `@System` gesucht
(`eSun PLA+` findet `eSUN PLA+ @System`).
Feldübersicht: [spoolman-fields.md](../spoolman-fields.md) (englisch).

**Gleiches Produkt, andere Farbe:** Filament öffnen und **Neue Farbe** drücken – alle Werte werden
übernommen, du gibst nur Name und Farbe ein.

Das Orca-Plugin legt beim nächsten Orca-Start das Profil `Hersteller Name (SM0000xx)` an. Läuft Orca
schon? Im Panel **Profile aktualisieren** drücken, dann Orca neu starten. Orcas Filament-**Sync**-Knopf
setzt die Profile danach in die Filament-Felder (siehe unten).

<p align="center"><img src="../images/web-filament.png" width="760" alt="Filament-Editor"></p>

## Eine neue Spule

**Neue Spule** (oben rechts oder `n`): Filament wählen, Gewichte prüfen (Vorgaben kommen vom
Filament), wahlweise **Gleich einlegen** in einen Slot. In der App kannst du vorher einen NFC-Tag
scannen – die neue Spule wird damit verknüpft, oder die App schreibt ihr einen ACE-tauglichen Tag
([android-app.md](../android-app.md), englisch). Spulen, die nur ein **Spoolman-Etikett** haben (z. B. eingelagerte
Refills): im Scan-Fenster der App *Stattdessen QR-Code scannen* öffnet die Spule über ihren Spoolman-QR-Code – von
dort in einen Slot legen und die Tags schreiben; der Tag eines alten Spulenkörpers wandert mit, und die App bietet an,
die alte Spule zu archivieren.

**Per Label-Foto** (App ≥ 1.24.0, Bridge ≥ 4.8.0): *Neue Spule → Label fotografieren*. Das Formular prüfen – die
Texterkennung kann sich irren, und viele Labels nennen weder den genauen Farbton noch immer den Hersteller –, dann
*Spule anlegen*; der Tag wird wie gewohnt geschrieben. Gibt es das Filament schon, kommt nur eine Spule dazu. Eine neue
Farbe einer vorhandenen Sorte übernimmt deren Temperaturen, Dichte und Preis. Der Strichcode wird als Artikelnummer am
Filament gespeichert, die nächste Rolle wird damit sofort erkannt.

**Sticker wiederverwenden:** die Karte der Spule öffnen, zu der er gehören soll, und *Tags schreiben* / *Tags neu
schreiben* drücken – der alte Inhalt wird überschrieben. Ein beschriebener Sticker ohne Spule bietet beim Scannen
*Für eine Spule überschreiben* an. Original-Tags von Anycubic sind schreibgeschützt.

## Spule in die ACE einlegen

Auf der Slot-Karte **Spule wechseln** (bei leerem Slot **Spule zuordnen**) drücken und die Spule
wählen. Spulen, die zu dem passen, was die ACE vom Tag liest, stehen oben und sind mit *passt* markiert.

**Spulen ohne Tag:** Die ACE kennt ihr Material nicht. Ordnest du so eine Spule zu, gibt die Bridge
Material, Farbe und Temperatur aus Spoolman an den ACE-Treiber (`ACE_SET_SLOT`; vor dem Einlegen zugeordnet:
sobald die Spule drin ist; während eines Drucks: danach). Nur die Zuordnung macht das; zum erneuten Senden
die Spule nochmal zuordnen. ACEPRO braucht die Werte für die Endlosspule und die Ladetemperatur.

Spule herausnehmen: Meldet die ACE einen Slot eine Weile als leer, kommt die Spule automatisch ins
Regal (während eines Drucks erst danach). Oder auf der Slot-Karte **Leeren** drücken.

**Slot auswerfen** (Klipper + ACEPRO): zieht das Filament ganz aus der ACE, damit die Spule herauskann – auf der
Slot-Karte der Weboberfläche, mit *Aus der ACE auswerfen* auf der Spulenkarte der App oder am Display unter
*Steuerung → Filament*. Es fragt vorher und geht nicht im Druck; Filament im Druckkopf wird vorher über dem
Abfallkanal erhitzt und abgeschnitten. *Entladen* holt es nur aus dem Druckkopf.
Sind Drucker oder ACE ausgeschaltet, sehen alle Slots auf einmal leer aus – dann wird nichts verschoben: Die Spulen
bleiben in ihren Slots, und die Slot-Karten zeigen sie blass mit *Offline – letzter Stand*, bis die ACE wieder meldet.

**Spulen mit unseren Tags werden automatisch zugeordnet.** Liest die ACE einen unserer Sticker
(`AHPEBK-<nummer>`, Nummer ab 1000) in einem Slot, ordnet die Bridge die Spule mit dieser Tag-Nummer
zu – die bisherige kommt ins Regal, auch während eines Drucks (der Verbrauch läuft dann auf der neuen
Spule weiter). Auch eine Spule, die beim Start der Bridge schon steckt, wird erkannt. Die Slot-Karte
zeigt dann *RFID*. Eine unbekannte Nummer erscheint unter *Meldungen*; einmal von Hand zuordnen, und
die Bridge merkt sich die Nummer an der Spule (wenn sie noch keine hat). Original-Anycubic-Tags (102,
107, …) stehen für eine Sorte, nicht für eine Spule: Die Bridge ordnet die Spule im Regal mit gleichem
Material, gleicher Farbe und gleichem Hersteller zu – aber nur, wenn genau eine passt; bei mehreren fragt
sie unter *Meldungen* (Schalter: *Einstellungen → Slots und RFID*, `AUTO_ASSIGN_BY_KIND`). Eine
Handzuordnung wird erst überschrieben, wenn sich der Tag im Slot ändert.

## Spulen und Sorten

**Filament** hat zwei Ansichten, oben umschaltbar: **Spulen** und **Sorten**. Eine Sorte zeigt ihre
Spulen; Tippen öffnet die Spule unter *Spulen*.

**Spulen** zeigt alle aktiven Spulen mit Restgewicht, Ort und Tag-Nummer; filtern nach Material,
*im ACE* oder *fast leer* (< 200 g), oder suchen. Spule wählen, um sie zu bearbeiten:

- **Spule**: Restgewicht (nach dem Wiegen), Leerspule, Netto neu, Preis, Charge, Notiz und – bei
  Spulen im Regal – der Lagerort.
- **Filament**: der Filament-Editor, direkt dort.
- **Verbrauch**: erste und letzte Benutzung und jeder aufgezeichnete Druck mit dieser Spule.

<p align="center"><img src="../images/web-shelf.png" width="760" alt="Regal mit Spulendetails"></p>

## Trocknen (ACE-Trockner)

Die Trockner-Karte zeigt Feuchte und aktuelle Temperatur der ACE; beim Trocknen dazu das Soll, das
Filament, das die Grenze setzt, und die Restzeit. **Trocknen** / **Stoppen**
geht von Hand; **Regeln** stellt die Automatik ein: Start, wenn die Feuchte über eine Schwelle steigt
(Standard 20 %) – und *Warten* Minuten am Stück darüber bleibt (Standard 15), damit ein kurz geöffneter
Deckel nichts startet –, Stopp unter einer zweiten (Standard 10 %) oder nach einer Höchstdauer, danach eine
Pause; wahlweise auch während eines Drucks. Ein Durchgang **von Hand, geplant oder nach dem Einlegen einer
Spule** läuft immer die volle Zeit, egal wie trocken die ACE meldet; hört die ACE vorher auf, startet die
Bridge sie mit der Restzeit neu. Nur die Automatik stoppt bei niedriger Feuchte.

**Deckel offen, Heizungsfehler.** Geschlossen hat die ACE 2 Pro nach 18 Minuten ~52 °C; mit offenem Deckel
bleibt sie weit darunter (bei unserem Test 44 statt 60 °C). Liegt die ACE 30 Minuten nach dem Start noch mehr als
10 °C unter dem Soll, zeigen Web und App *Deckel offen?* (die App als Benachrichtigung), und die Trocknung merkt sich
die Minuten, in denen sie zu kalt war. Meldet die ACE einen **Trocknerfehler** (z. B. `PTC_err`, Heizung), hört die
Bridge auf: kein Neustart, keine Automatik, kein geplanter Start – eine rote Meldung bittet, nach der ACE zu sehen;
von Hand starten geht weiter. Schalter: *Einstellungen → Feuchte der Spulen* (`DRYER_LID_CHECK`).

Die Temperatur liegt **nie über dem, was das empfindlichste eingelegte Filament verträgt** – Feld
*Trocknen max.* am Filament, sonst an der Vorlage, sonst ein vorsichtiger Wert pro Material
(PLA 55 °C, PETG 60 °C, TPU 55 °C, …) – und nie über dem, was die ACE kann (ACE 2 Pro 65 °C, ACE Pro 55 °C)
oder ACEPRO erlaubt (`max_dryer_temperature` in `[ace]`, Standard 60 °C – für eine ACE 2 Pro 65 eintragen).
Wird beim Trocknen eine empfindlichere Spule eingelegt, senkt die Bridge die Temperatur sofort und
behält die Restzeit. Die Seite **ACE** listet die Grenze jedes Slots.

**Feuchte-Verlauf** (Seite ACE, in der App im Trockner-Fenster) zeigt die Feuchte der ACE über 6 h bis
30 Tage, die ACE-Temperatur, beim Trocknen das Soll, die Schwellen der Automatik gestrichelt und jeden
Druck und jede Trocknung als Fläche. Darunter jede Trocknung: wer sie gestartet hat (Automatik, von Hand,
geplant, Spule eingelegt, Display/Mainsail) und warum, ihre Temperaturen und die Feuchte vorher und nachher.
Eine Trocknung, die nicht wirklich getrocknet hat (Deckel offen, Fehler), lässt sich dort **verwerfen**: Ihre
Spulen gehen auf die Feuchte-Schätzung von davor zurück, auch in Spoolman.

<p align="center"><img src="../images/web-humidity.png" width="760" alt="Feuchte-Verlauf mit Trocknungen"></p>

## Feuchte der Spulen

Wie feucht eine Spule wirklich ist, kann niemand messen – aber die Bridge weiß, wo sie war. Jede Spule
bekommt eine **Feuchte-Schätzung**: Sie steigt mit der Luftfeuchte um die Spule (ACE-Sensor, solange sie
eingelegt ist, sonst der Lagerraum) und sinkt beim Trocknen – Richtung der Feuchte, die die ACE beim Trocknen misst;
eine Trocknung mit offenem Deckel (ACE bei 40 %) zählt so kaum (Schalter `MOISTURE_ACE_RH`). 100 % heißt
*trocknen empfohlen*. Wie schnell
ein Material Wasser zieht und wie lange es trocknen muss, kommt vom Material (offen bei 50 % rF: PLA ~14 Tage,
PETG ~5, ABS/ASA ~21, TPU ~2, PA/PVA weniger) und lässt sich pro Filament einstellen (*Offen bis Trocknen*,
*Trocknen Dauer*).

- **Eine Spule, die getrocknet werden sollte, wird eingelegt** – auch eine neue ohne Verlauf: Der
  ACE-Trockner startet von selbst, Temperatur nach der empfindlichsten eingelegten Spule, Dauer nach der
  feuchtesten.
- **Prüfung beim Druckstart:** Beim Start vergleicht die Bridge jedes Werkzeug der Datei mit seinem Slot –
  leerer Slot, anderes Material, deutlich andere Farbe, keine Spule zugeordnet oder Spule zu feucht – und
  zeigt es unter *Meldungen*. Standard ist nur warnen; *Druckstart mit feuchter Spule → Druck sofort
  pausieren* hält den Druck stattdessen einmal an.
- Die Spulenkarte hat den Reiter **Feuchte** mit Schätzung, Ort, letzter Trocknung und Verlauf;
  **Außerhalb getrocknet …** trägt eine Trocknung im eigenen Trockner ein. Die Spulenliste filtert auf
  *trocknen*.
- Für den Lagerraum rechnet die Bridge mit 50 % Luftfeuchte, bis ein **Raumsensor** über MQTT angebunden
  ist (siehe [Konfiguration](../configuration.md#home-assistant-mqtt)); Trockenboxen bekommen pro
  Spoolman-Lagerort einen eigenen Wert (`Trockenbox=15`).

<p align="center"><img src="../images/web-spool-moisture.png" width="760" alt="Reiter Feuchte einer Spule"></p>

## Einen Druck in 3D ansehen

Während eines Drucks zeigt **Modell** die Druckdatei in 3D wie OrcaSlicers Vorschau – grauer Hintergrund, die
Kobra-S1-Platte mit 10-mm-Raster, jede Bahn als beleuchteter Strang in echter Breite und Schichthöhe in den
Farben der eingelegten Spulen: Gedrucktes kräftig, der Rest wie unter *Rest* gewählt – *Durchsichtig*, *Voll*
(das ganze Modell in vollen Farben wie in Orca) oder *Aus* – und die Düsenposition live. Unter dem Bild zeigt
*Benutzt* die Slots, die die Datei braucht, mit Gesamtmenge und dem, was noch kommt (Spülen eingerechnet). Ziehen dreht, zwei Finger oder rechte Maustaste
verschieben, Mausrad oder Spreizen zoomt; *3D*, *Oben*, *Vorne* springen in eine Ansicht. Der
Schicht-Regler zeigt jede beliebige Schicht (*nur Schicht* nur diese, *Live* zurück zur laufenden). Wie
gezeichnet wird, hängt vom Gerät ab (*Einstellungen → Dieses Gerät → 3D-Modell*, in der App
*Einstellungen → 3D-Modell*): *Volumen* (schattierte Stränge), *Linien* (schont die Grafik), *Bild der
Bridge* (für schwache Geräte) oder *Automatisch*, das nach den Fähigkeiten des Geräts wählt.

<p align="center"><img src="../images/web-3d.png" width="760" alt="3D-Ansicht des laufenden Drucks"></p>

## Einen Druck beobachten

Statt nur *Druckt* sagen Druckerkarte, App, Display und Home Assistant, **was der Drucker gerade macht**:
*Heizt Bett 63/100 °C*, *Vorheizen 5/15 min*, *Wischt Düse*, *Kühlt Düse zum Tasten*, *Tastet Z*, *Misst Bettnetz*,
*Heizt Düse*, *Wechsel auf Slot 2 · lädt* (heizt, entlädt, lädt, spült), *Spült*, *Misst Pressure Advance*,
*Reinigungslinie*, danach *Druckt · Schicht 34/120*. Die Schritte des Druckstarts kommen vom Klipper-Modul
`kobra_phase` des Druckers (dort abschaltbar); ohne es – und unter Rinkhals – zeigt die Karte weiterhin Wechsel und
Schicht.

Die Druckerkarte zeigt **Modell** – die Druckdatei, von der Bridge gezeichnet in den Farben deiner
eingelegten Spulen, Gedrucktes kräftig, der Rest als Schatten, mit aktueller Schicht – und **Kamera**,
die Druckerkamera live (nur auf gekoppelten Geräten), mit der Bildrate in der Ecke. Unter dem Bild:
Düse und Bett (ist/soll), Bauteil-, Gehäuse- und Luftfilterlüfter, Tempo und Fluss, Schicht –
geheizte Werte und veränderte Faktoren sind hervorgehoben. Bild antippen für Vollbild. Unter dem
Fortschrittsbalken: wie lange der Druck schon läuft, wie lange er noch ungefähr braucht und wann er
etwa fertig ist (*~17:35*, *morgen ~02:10*), geschätzt aus dem bisherigen Fortschritt.

Die Bridge **verteilt die Kamera weiter** (Restream): Egal wie viele Browser und Handys zuschauen, sie
holt die Bilder nur einmal vom Drucker – und nur solange jemand zuschaut. Die Bildrate (bis 10 fps)
richtet sich nach der Drucker-CPU; *gedrosselt* in der Ecke heißt, die Bridge hält sich zurück, damit
der Druck Vorrang hat. Die Druckerkarte (und das Display unter *System → Info*) zeigt ständig die CPU des
Druckers selbst – unter Rinkhals und mit Klipper auf einem Pi daneben (gelesen vom Moonraker, den Rinkhals auf dem
Drucker weiterlaufen lässt) –, und dort öffnet die Bridge nie den Dauerstream der Kamera (er lastete die Drucker-CPU
voll aus, auch mit USB-Tunnel). Die Einstellung *Dauerstream* gilt nur, wo die Drucker-CPU unbekannt ist (Kamera am
Klipper-Rechner), und wirkt sofort. Damit Mainsail keinen zweiten
Stream öffnet, trag dort auch die Bridge ein: **Geräte → Kamera-Link** zeigt eine Stream- und eine
Einzelbild-Adresse. In Mainsail *Einstellungen → Webcams*, die Webcam bearbeiten, Dienst
*MJPEG-Streamer* wählen und die beiden Adressen einfügen. Der Link zeigt nur die Kamera; *Neu erzeugen*
ersetzt ihn (der alte funktioniert dann nicht mehr).

## Fortsetzen nach Stromausfall

*Nur Klipper – braucht ein Klipper-Modul am Drucker (nicht Teil dieses Repos); unter Rinkhals nicht verfügbar.*

Mit dem Klipper-Modul `kobra_resume` (nicht Teil dieses Repos) sichert der Drucker laufend die Stelle, die er wirklich
gedruckt hat. Nach einem Stromausfall zeigt die Übersicht **Druck unterbrochen** mit Live-Bild (die App meldet einen
Alarm): prüfen, ob das Teil noch fest auf dem Bett ist, dann **Fortsetzen** – der Drucker heizt das Bett, fährt X/Y nach
Hause, tastet die Höhe mit der Wiegezelle auf der zuletzt gedruckten Linie an (statt Z aufs Teil zu homen), spült und
druckt an der Stelle weiter, die erste Minute langsamer. Passt die getastete Höhe nicht, bricht er ab statt zu raten.
**Verwerfen** löscht die Sicherung. Ohne deine Bestätigung passiert nichts. Schalter: ACE-Seite → *Fortsetzen nach Stromausfall*.

## Verstopfung erkennen

*Nur Klipper – braucht ein Klipper-Modul am Drucker (nicht Teil dieses Repos); unter Rinkhals nicht verfügbar.*

Mit dem Klipper-Modul `kobra_clog` (nicht Teil dieses Repos) vergleicht der Drucker im Druck, wie viel Filament der
Extruder gefördert hat, mit dem, was der Encoder am Filament-Eingang gesehen hat. Sieht der Encoder zweimal hintereinander
viel zu wenig, zeigen Übersicht und App **Verstopfung?** mit den Zahlen – Düse und Filamentweg prüfen. ACE-Seite →
*Verstopfung erkennen* schaltet es aus und legt die Reaktion fest: *Nur protokollieren* (nur ins Protokoll des Druckers,
Standard des Moduls), *Nur warnen* oder *Pausieren*. Werkzeugwechsel werden nicht geprüft (dort bewegt die ACE das
Filament selbst), der Direkteinzug auch nicht.

## Verbindungswächter

*Nur Klipper – geht mit jedem Klipper, ohne Zusatzmodul; unter Rinkhals nicht verfügbar.*

Klipper zählt je Platine (Hauptplatine `mcu`, Druckkopf `nozzle_mcu`), wie viel es neu senden musste und wie viel kaputt
ankam. Bei einer gesunden Leitung bewegen sich diese Zähler kaum. Ein lockeres Kopfkabel oder ein Stecker zeigt sich zuerst
als Neu-Senden – Minuten später hält Klipper mit *Lost communication with MCU* an. Die Bridge liest die Zähler alle 10 s
und zeigt eine gelbe Meldung **Verbindung zum Druckkopf wackelt** (Weboberfläche, App, Home Assistant), wenn sie in drei
oder mehr Abfragen innerhalb von 10 Minuten gestiegen sind, oder sobald kaputte Daten ankommen. Sie warnt nur, sie
pausiert keinen Druck.

Hat Klipper angehalten, sagt die rote Meldung statt *Klipper ist nicht bereit* verständlich, was passiert ist – z. B.
*Verbindung zum Druckkopf verloren – Kopfkabel und seine Stecker prüfen, dann die Firmware neu starten* – und wie oft
davor neu gesendet wurde. Schalter: *Funktionen* oder *Einstellungen → Meldungen* (`MCU_WATCH`).

## Direkteinzug (Filament direkt in den Druckkopf)

*Nur Klipper – braucht das Klipper-Modul `kobra_direct` am Drucker (nicht Teil dieses Repos).*

Filament, das nicht durch die ACE soll – zum Beispiel TPU –, legst du von Hand direkt in den Druckkopf ein.
**ACE-Seite → Direkteinzug → Einschalten …** (App: ACE-Blatt, auch am Display des Druckers) fragt, welche Spule du
einlegst und ob das ACE-Filament, das noch im Kopf steckt, vorher entladen werden soll (der Kopf heizt dafür über dem
Abfallkanal auf). Danach das Filament in den Druckkopf einlegen.

Solange er an ist:

- eine **rote Leiste** auf jeder Seite (Web, Startseite der App, Display des Druckers, Mainsail) – er bleibt an, bis du
  ihn ausschaltest, auch über einen Neustart;
- der Druckstart lädt nichts aus der ACE, fördert kurz nach und startet nicht ohne Filament am Kopf-Sensor; geht das
  Filament aus, pausiert der Kopf-Sensor;
- der Verbrauch wird auf die gewählte Spule gebucht (kein offener Posten), Auto-PA und Z-Versatz kommen von ihrem Filament;
- die ACE bleibt an: Trocknen, Feuchte und Slots wie immer;
- eine Datei mit mehr als einem Filament wird sofort mit Meldung pausiert – mehrfarbig geht nur über die ACE.

In Orca ändert sich nichts: das Profil des eingelegten Filaments in irgendeinem Slot wählen. **Ausschalten** (rote
Leiste, ACE-Seite oder Display) druckt wieder über die ACE; während eines Drucks nicht möglich.

## Wechsel-Hotends

*Nur Klipper – braucht das Klipper-Modul `kobra_nozzle` am Drucker (nicht Teil dieses Repos).*

Für Drucker mit mehreren Hotends – z. B. die Keramik-Hotends 0,2/0,4/0,6 für den Kobra S1 neben dem Original. Klipper
hat für die Düse einen PID-Satz; ein anderes Hotend (andere Heizung) braucht seinen eigenen. Die Karte **Hotend** auf der
ACE-Seite (App: ACE-Blatt, Display des Druckers: *Steuerung → Hotend*) zeigt die Hotends; nach dem Wechsel tippst du das
eingesetzte an – Klipper übernimmt PID, Düsengröße und Z-Korrektur sofort, ohne Neustart (nicht während eines Drucks).

- **PID messen** – einmal je Hotend: Der Drucker homt bei Bedarf, fährt über den Abfallkanal und heizt die Düse mehrmals
  auf (ein paar Minuten). Die Werte gelten sofort und bleiben bei diesem Hotend. Ein nie gemessenes Hotend heizt mit dem
  PID aus der Klipper-Konfiguration (dem des Originals) und zeigt eine Warnung.
- **Z-Korrektur** des Hotends (Web) – kommt zum Versatz der ersten Schicht dazu, wie der Z-Versatz pro Filament.
- **Düse beim Druckstart prüfen** – eine Datei für eine andere Düse wird gestoppt: mit unseren Orca-Profilen (sie geben
  die Düse an den Start-G-Code) bevor etwas heizt, andere Dateien (Orcas Kommentar `; nozzle_diameter`) werden sofort mit
  Meldung pausiert.
- **Auto-PA** führt seine Werte je Düse (siehe [Pressure Advance](#pressure-advance-auto-pa)).

In Orca ein Druckerprofil mit der passenden Düse nehmen (Drucker- und Prozessprofile für 0,2 und 0,6 kommen mit den
Klipper-Modulen). *Funktionen → Wechsel-Hotends* schaltet alles ab: Klipper heizt wieder nach seiner Konfiguration.

## Z-Versatz pro Filament

*Nur Klipper – braucht ein Klipper-Modul am Drucker (nicht Teil dieses Repos); unter Rinkhals nicht verfügbar.*

Manche Filamente wollen die erste Schicht etwas höher oder tiefer (z. B. PETG). In Spoolman als **Z-Versatz** (mm,
+ = weiter weg vom Bett) am Filament oder an seiner Vorlage eintragen; die Bridge gibt die Werte der eingelegten Slots an
den Drucker, und der Druckstart rechnet den Wert des Startfilaments zur ersten Schicht dazu (in der Konsole als
`Filament T0 +0.020`). Leer = 0. Aus: *Einstellungen → Erste Schicht* oder `use_filament_z: False` in `KOBRA_START`.

## Pressure Advance (Auto-PA)

*Nur Klipper – braucht ein Klipper-Modul am Drucker (nicht Teil dieses Repos); unter Rinkhals nicht verfügbar.*

Mit dem Klipper-Modul `kobra_pa` (nicht Teil dieses Repos) misst der Drucker Pressure Advance mit der Wiegezelle im
Kopf wie Anycubics Original-Firmware, aber nur einmal pro Filament: Hat das Filament eines Slots in Spoolman noch kein
PA, misst der Drucker beim Druckstart bzw. nach dem Farbwechsel (~2 Minuten, etwa 120 mm in den Abfallschacht). Die
Bridge speichert das Ergebnis am Filament – eine Tabelle mit K je Geschwindigkeit (*PA-Tabelle*) und K bei 200 mm/s in
*Pressure Advance*, das auch Orcas Profil übernimmt. Klipper wendet K je Bewegungsgeschwindigkeit an.

Die Karte **Pressure Advance** auf der ACE-Seite (App: ACE-Fenster) zeigt K je Slot und hat zwei Schalter, die im
Drucker gespeichert sind: **Auto-PA** (aus = Klipper nimmt das PA aus Orca) und **Automatisch messen**. *Messen* misst
den geladenen Slot sofort (nicht im Druck), *Neu messen* löscht den Wert, damit der nächste Druck neu misst. Ein von Hand
eingetragener Wert (Spoolman oder Orca) gilt als festes PA und wird nicht gemessen; PA in Orca geändert ersetzt eine
Messtabelle. Eine gescheiterte Messung hält den Druck nie an – es geht mit dem bisherigen PA weiter.
*Einstellungen → Pressure Advance* schaltet die Verbindung zu Spoolman ganz ab.

Mit [Wechsel-Hotends](#wechsel-hotends) gilt das PA **je Düse**: Die Karte zeigt die eingesetzte Düse, nach einem
Hotend-Wechsel wird ein Filament ohne Werte für diese Düse beim nächsten Druck gemessen, und *Neu messen* löscht nur die
Werte der eingesetzten Düse.

## ACE-Einstellungen

Die Seite **ACE** (App: Trockner-Karte antippen) zeigt, was das Druckerdisplay versteckt:

- **Endlosspule** – ist eine Spule leer, lädt die ACE eine passende andere und der Druck läuft weiter. Unter
  Klipper + ACEPRO wählt *Welche Spule passt?* gleiche Farbe und gleiches Material, gleiches Material oder einfach die
  nächste Spule; unter Rinkhals entscheidet die Firmware. Auch während eines Drucks änderbar; gilt beim nächsten
  leeren Slot. Der Verbrauch läuft auf dem neuen Slot weiter. Kein Treffer: siehe
  [Wenn ein Filament leer ist](#wenn-ein-filament-leer-ist).
- **Auslauferkennung** (Rinkhals) – der Drucker pausiert, wenn das Filament ausgeht.
- **Trocknen planen** – ein Start zu einer festen Zeit, z.B. heute um 22:00.
- **Pressure Advance**, **Fortsetzen nach Stromausfall**, **Verstopfung erkennen**, **Direkteinzug**, **Hotend** und
  **USB-Tunnel** (Klipper) – die Schalter und Aktionen der Klipper-Module am Drucker, siehe die Abschnitte oben. Jede Karte erscheint nur, wenn der Drucker das
  Modul hat; jeder Schalter wird im Drucker gespeichert.

**Spülen je Farbwechsel** hängt von der Firmware ab:

- **Klipper + ACEPRO:** stellst du in Orca ein (Spülmengen neben *Filament*); der Filamentwechsel-G-Code des
  Druckerprofils gibt sie an den ACE-Treiber, siehe [Installation](installation.md#orca-druckerprofil).
- **Rinkhals:** Die Anycubic-Firmware spült selbst und übergeht Orcas Matrix. Die Menge richtet sich nach dem
  Farbunterschied (Orcas eigene Farbformel) mal dem **Spül-Multiplikator** der Firmware. Die ACE-Karte zeigt ihn mit den
  Stufen *Minimal 0,1×*, *Normal 1×* und *Maximal 3×* und einem Schieberegler, darunter eine Tabelle mit dem Spülen in
  mm und g für jedes Paar eingelegter Farben – den Regler verschieben, um zu sehen, was ein anderer Multiplikator
  kostet, dann *übernehmen*. Während eines Drucks fragt die Karte vorher; der Drucker nutzt den neuen Wert ab dem
  nächsten Farbwechsel. Das erste Laden eines Drucks ist eine feste Menge (etwa 95 mm). Die Bridge lernt ihr Modell aus
  fertigen Orca-Drucken ([Befunde, englisch](../findings.md)).

<p align="center"><img src="../images/web-ace-rinkhals.png" width="760" alt="ACE-Karte unter Rinkhals mit dem Spülen je Farbpaar"></p>

## Slicen und Drucken

1. In Orca den Filament-**Sync**-Knopf drücken. Die `SM…`-Profile werden für Slot 1–4 automatisch gewählt
   (Orca-Nightlies ab 26.10.2026 und der orca-kobra-Build – ältere Orca-Builds setzen nur Material und Farbe, dann
   die Profile selbst wählen); das Panel zeigt pro Slot *Filament N in Orca: passt* und warnt, wenn ein
   Filament-Feld nicht zum Slot passt.
2. Slicen. Oben im Panel zeigt **Geplanter Verbrauch** eine Zeile pro Slot: *Bedarf / Rest g* und
   ✓ (reicht), ⚠ (*knapp*) oder ✗ (*reicht nicht*). Reicht eine Spule nicht, warnt auch Orca.
   *Details* klappt die Aufschlüsselung auf (unten).
3. Wie gewohnt drucken (Printer Agent *Moonraker*).
4. Während des Drucks zeigen Druckerkarte und Slot-Karten den bisherigen Verbrauch (*dieser Druck*).
   Die Bridge bucht bei jedem Farbwechsel, alle 5 Minuten und am Ende in Spoolman. Fertige Drucke
   stehen unter **Drucke** mit Gramm pro Spule.

Pause, Abbrechen und Nachjustieren gehen auf der Druckerkarte ([unten](#einen-druck-steuern));
Dateien, Makros und Druck starten bleiben in Mainsail/Fluidd (*Mainsail* auf der Druckerkarte).

### So wird die Verbrauchsvorschau berechnet

Die Tabelle unter *Details* ist Orcas eigene Vorschau-Legende (Vorschau → Filament), alle Werte in Gramm.

| Spalte | Quelle |
|---|---|
| *Modell*, *Stützen*, *Gereinigt*, *Turm*, *Gesamt* | Modell, Stützen, Spülen und Reinigungsturm pro Filament, *Gesamt* ist die Summe; leere Spalten fehlen wie in Orca. *Gereinigt* enthält das Laden (85 mm) und Spülen der ACE bei jedem Farbwechsel – das Druckerprofil meldet es Orca (`EXTERNAL_PURGE`). Fehlt es, obwohl der Druck die Farbe wechselt, sagt das Panel Bescheid. |
| *Spülen Firmware* | nur Rinkhals: was die Firmware pro Filament selbst spült – erstes Laden plus jeder Farbwechsel darauf, aus den Slot-Farben und dem Spülmodell der Bridge (dieselben Zahlen wie in der ACE-Karte). Zählt zu *Gesamt* und zum Bedarf je Slot. |
| *Rest* | Restgewicht der dem Slot zugeordneten Spule, aus Spoolman |

Filament N in Orca zählt gegen Slot N – dieselbe Zuordnung, die der Sync-Knopf setzt. Die Vorschau
braucht den orca-kobra-Build (Patch 0003); sie verschwindet, wenn das Slice-Ergebnis nicht mehr gilt
(Modell oder Einstellungen geändert).

Unter Rinkhals warnt das Panel außerdem bei einem eingelegten Slot **ohne Material** am Drucker – die Firmware würde den
Druck abbrechen. Spule zuordnen (die Bridge gibt der ACE dann das Material) oder am Drucker-Display eintragen.

## Offene Posten

Wurde ein Slot ohne zugeordnete Spule benutzt (oder ohne ACE gedruckt, aber ohne
[Direkteinzug](#direkteinzug-filament-direkt-in-den-druckkopf)) oder seine Spule gelöscht, bleibt der Verbrauch als
**offener Posten** stehen (Karte *Offene Buchungen*, Zahl bei *Drucke*). **Buchen** drücken und die
Spule wählen, oder **Verwerfen**. War Spoolman nicht erreichbar, holt die Bridge die Buchung selbst nach.

## Ein Profil in Orca ändern

Ein `SM…`-Profil ändern und speichern. Das Plugin fragt *Nach Spoolman übernehmen?*:

- **Ja** – bekannte Werte landen in ihren Spoolman-Feldern, alles andere in *Orca-Overrides*.
- **Nein** – der nächste Sync setzt das Profil auf die Spoolman-Werte zurück (Spoolman bleibt die Quelle).

Dafür muss das Plugin gekoppelt sein; sonst sagt es Bescheid. Um für einen einzelnen Wert zur Vorlage
zurückzukehren, das Feld im Filament-Editor leeren (oder `POST /api/orca/reset`, siehe [api.md](../api.md)).

## Wenn ein Filament leer ist

**Keine passende Spule geladen** (Klipper + ACEPRO mit dem Drucker-Modul `kobra_spare`, Endlosspule an): statt nur zu
pausieren wartet der Druck über dem Abfallkanal und fragt, mit welcher geladenen Spule es weitergeht – eine Karte in der
Übersicht (Weboberfläche und App, mit Spoolman-Spule, Farbe und Restgewicht), das Druckerdisplay, ein Mainsail-Popup
und eine rote Meldung (Alarm auf dem Handy). Ein Tipp wechselt auf diesen Slot und der Druck läuft weiter; ruft die
Datei das leere Werkzeug später wieder auf (mehrfarbig), nimmt sie bis zum Druckende denselben Ersatz. Ein anderes
Material fragt vorher nach: Die Düse wechselt auf die Temperatur der neuen Spule, Bett und Lüfter bleiben, wie die Datei
sie setzt, und Paare, die meist schlecht halten (z. B. PLA auf PETG), sind rot markiert. *Slot n nachgefüllt – laden
und weiter* nimmt denselben Slot, sobald eine neue Spule drin ist. *Funktionen*: **Nach anderer Spule fragen** an/aus und
**Ohne Antwort** – weiter warten (Standard) oder nach 5/15/30 Minuten die ähnlichste Spule nehmen. Ohne das Modul
pausiert ACEPRO nur wie bisher.

**Archivieren** an der Spule (Regal, App oder Spoolman). Filamente ohne aktive Spule verlieren beim
nächsten Sync ihr Orca-Profil; Profile, die das Plugin nicht selbst angelegt hat, bleiben unangetastet.

## Einen Druck steuern

Unter dem Druckstatus (Weboberfläche und App, nur gekoppelt): **Pause** / **Weiter**, **Abbrechen**
(fragt nach, ein abgebrochener Druck lässt sich nicht fortsetzen), **Nachjustieren** – Tempo, Fluss,
die drei Lüfter und die Solltemperatur von Düse und Bett, auch ohne Druck (z. B. zum Vorheizen) – und
**Not-Aus**: zwei Sekunden gedrückt halten, dann bestätigen. Nach einem Not-Aus (oder einem Klipper-Fehler)
zeigt die Leiste **Klipper neu laden** (`FIRMWARE_RESTART`, fragt nach); danach die Achsen neu referenzieren.

**Im Startablauf** (Klipper + ACEPRO mit dem Drucker-Modul `kobra_seq`) gehen Pause und Abbrechen auch: Der Startablauf
hält an der nächsten sicheren Stelle – vor seinem nächsten Schritt oder während er auf eine Temperatur oder das
Vorheizen wartet – und hebt die Düse an; der Status zeigt *Startablauf pausiert*, **Weiter** macht dort weiter.
Abbrechen schaltet die Heizungen sofort aus und beendet den Druck als abgebrochen. Schritte ohne Wartestelle
(Filamentwechsel, PA-Messung, Bettnetz) laufen zu Ende – die Karte zeigt *pausiert nach diesem Schritt*. Nach 30 Minuten
Pause bricht er selbst ab. Das geht aus Weboberfläche, App, Display und für die automatischen Pausen (KI, feuchte Spule,
Verstopfung); Mainsail und KlipperScreen warten weiter, bis der Start durch ist. Ohne das Modul oder mit Rinkhals bleibt
alles wie bisher (im Startablauf hilft dann nur der Not-Aus).

## Das Display des Druckers

`http://<docker-host>:7913/display` ist eine Ansicht für den Touchscreen des Kobra S1 (800×480, Finger): ein
Kiosk-Browser auf dem Klipper-Pi zeigt sie auf dem Original-Display (Einrichtung außerhalb dieses Repos; nur Klipper –
unter Rinkhals behält der Drucker Anycubics eigenen Bildschirm). Leiste
links: *Start*, *Druck*, *Dateien*, *Steuerung*, *Schalter*, *System*; der Licht-Knopf sitzt oben rechts neben der Uhr.
Die Ecke oben links bleibt absichtlich frei: dort verschluckt die Viewer-App am Drucker jede Berührung (5 s halten
beendet den Viewer).

- **Start** – Düse, Bett, ACE-Feuchte, die vier Slots mit Spulenfarbe und Gewicht, der Trockner.
- **Druck** – kommt bei Druckstart von selbst: Vorschaubild der Datei, Fortschritt, Schicht, Zeiten (läuft, Rest,
  fertig um), Temperaturen, Tempo und Fluss, die benutzten Slots; Pause/Weiter, *Nachjustieren* (Tempo, Fluss),
  Abbrechen (mit Rückfrage).
- **Schalter** – alle Schalter der Klipper-Module am Drucker in Reitern (*Drucken*, *Überwachung*, *Licht & Töne*,
  *System*) und die KI. Gespeichert im Drucker, Weboberfläche, App und Mainsail zeigen denselben Stand. Unter *System*:
  *Diagnose-Protokoll* und die drei Schalter des USB-Wächters (siehe unten).
- **Steuerung** – Temperaturen (Schnellwahl aus den eingelegten Spulen oder Ziffernfeld), Bewegen (homen, joggen mit
  0,1–50 mm, Motoren aus), Filament (Slot über die ACE laden, entladen, extrudieren, wenn heiß, Slot *auswerfen* = Filament aus der ACE
  ziehen, damit die Spule raus kann – auch auf der Slot-Karte im Web und der Spulenkarte der App), Lüfter,
  *Bettnetze messen*, Klipper neu laden und Not-Aus (1,5 s gedrückt halten). Bewegen und Laden sind im Druck gesperrt.
- **Dateien** – die Druckdateien am Drucker mit Vorschau, Zeit und Farben; antippen zeigt die Werkzeuge neben den
  Slots und startet den Druck. Nach dem Druck: *Erneut drucken …*.
- **Nachjustieren** (im Druck) – Tempo und Fluss, Höhe der ersten Schicht (±0,01–0,05 mm, *Für … übernehmen* addiert
  sie zum *Z-Versatz* des Filaments in Spoolman) und *Objekte*, um ein misslungenes Teil zu überspringen.
- **System** – alle Meldungen, IP und Versionen, Zustand des USB-Tunnels mit dem letzten Ereignis, Klipper neu laden,
  Pi neu starten/herunterfahren. Rückfragen von Makros (z. B. Filament leer) und ein Klipper-Fehler erscheinen über
  allem; die Klipper-Fehlermeldung sagt auch, was der USB-Tunnel gerade macht.

**USB-Wächter.** Drucker und Klipper-Rechner sprechen über ein USB-Kabel; nach Drucker aus/an kommt die Verbindung
manchmal nicht zustande. Ein Wächter-Dienst am Klipper-Rechner (Einrichtung außerhalb dieses Repos) steckt dann selbst
neu an und lädt Klipper neu. Die Bridge zeigt seinen Zustand (Statuszeile *USB-Tunnel*: verbunden, Drucker aus,
verbindet … Versuch n, nach Aufgeben eine Fehlermeldung) und seine Schalter: *USB selbst neu anstecken*, *Klipper
danach neu laden*, *USB langsam, robust* (12 Mbit/s, nur wenn die Verbindung trotzdem oft scheitert) – am Display unter
*Schalter → System*, im Web als Karte *USB-Tunnel* auf der Seite *ACE*, in der App im ACE-Fenster.
- Pause ohne Rückfrage; *Abbrechen* erscheint erst in der Pause und fragt nach; Not-Aus fragt immer nach.
- Nach einem Stromausfall fragt der ganze Bildschirm, ob fortgesetzt werden soll ([siehe oben](#fortsetzen-nach-stromausfall)).

Lesen geht ohne Schlüssel; zum Schalten wird das Display einmal gekoppelt wie jedes Gerät: unter
*Geräte → Gerät hinzufügen* einen Code erzeugen und am Ziffernfeld des Displays eintippen.

## Benachrichtigungen aufs Handy

<p align="center"><img src="../images/app-notification.png" width="420" alt="Druck-Benachrichtigung"></p>

Die App überwacht den Drucker im Hintergrund und ersetzt den OctoApp-Companion (der am Kobra S1 etwa zwei
Drittel der Drucker-CPU brauchte). Sie fragt nur die Bridge, der Drucker merkt davon nichts.

- **Während eines Drucks** ist der Druck ein *Live-Update* (ab Android 16): immer ganz oben, auf dem
  Sperrbildschirm und als *48 %* in der Statusleiste, mit Fortschritt, Restzeit, Fertig-Uhrzeit und Schicht.
  Ein Bild erlaubt Android dort nicht; auf älteren Handys oder wenn du Live-Updates für die App abschaltest,
  ist es eine normale Benachrichtigung mit Kamerabild.
- **Eigene Töne**, damit du sie von anderen Apps unterscheidest: Druck gestartet, erste Schicht fertig,
  Druck fertig, Alarm, Hinweis.
- **Alarm** (mit Kamerabild): Druckerfehler, Pause oder Abbruch, die nicht von dir kamen (eine Pause aus
  Weboberfläche oder App ist kein Alarm), hängender Farbwechsel, fallende Düsentemperatur, Drucker oder
  Bridge weg im Druck, Spule reicht nicht, leere Spule wartet auf deine Wahl einer anderen, unterbrochener Druck nach
  Stromausfall, Verdacht auf Verstopfung.
- **Hinweis**: nur, was du tun kannst – unbekannter Tag im Slot, Slot ohne Material, Spoolman länger als
  5 Minuten weg, Bridge weg, während du unterwegs bist (siehe unten). Drucker-CPU, *fast leer*, offene Buchungen und Feuchte bleiben unter *Meldungen* in der App.

*Einstellungen → Töne* spielt jeden Ton ab und schickt pro Art eine Probe-Benachrichtigung (prüft Lautstärke
und *Nicht stören*). Abschalten unter *Einstellungen*; jede Art ist ein eigener Kanal in den
Android-Einstellungen der App.

**Widget:** *Einstellungen → Widget auf den Startbildschirm* legt den Druck auf den Startbildschirm –
Kamerabild, Fortschritt, Rest- und Fertig-Zeit; Antippen öffnet die App.

## Unterwegs (Fernzugriff)

Die Bridge hat keine eigene Anmeldung fürs Internet und sollte nicht dorthin geöffnet werden. Die App erreicht sie
unterwegs auf zwei Wegen, beide freiwillig, beide unter *Einstellungen → Fernzugriff* (App ≥ 1.23.0). Sie versucht
immer zuerst die Heimadresse, dann die zweite Adresse, dann Home Assistant; auf einem Weg von außen schaut sie jede
Minute, ob sie wieder zu Hause ist. *Verbunden über* zeigt den Weg, *Test* prüft jeden einzeln.

- **VPN** (NetBird, Tailscale, WireGuard …): Routet das VPN das ganze Heimnetz, ist nichts nötig – die Heimadresse geht
  so, wie sie ist. Sonst die Adresse der Bridge im VPN als *zweite Adresse* eintragen. Tipp: das VPN in Android als
  *Durchgehend aktives VPN* einstellen (*Einstellungen → Netzwerk → VPN → ⚙*); diese VPNs leiten nur ihre eigenen Netze,
  der übrige Verkehr des Handys geht direkt. Keine App darf das VPN einer anderen einschalten – die App kann nur
  anbieten, es zu öffnen.
- **Über Home Assistant** – nur mit der Bridge als [Home-Assistant-Add-on](installation.md#variante-b--home-assistant-add-on)
  und HA von außen erreichbar (z. B. Home Assistant Cloud). Die App meldet sich mit einem langlebigen Token bei HA an
  (HA: *Profil → Sicherheit*; der Benutzer braucht Zugriff auf das Add-on – meist ein Administrator, denn Add-ons sind
  nur für Admins offen, wenn sie nicht `panel_admin: false` setzen; der Token darf, was sein Benutzer darf, er liegt
  verschlüsselt auf dem Handy) und geht durch den Ingress des Add-ons wie die HA-Seitenleiste.
  Den *Ingress-Pfad* (`/api/hassio_ingress/<langer Code>`) trägt die Bridge ein: Als Add-on fragt sie beim Start den
  Supervisor, und sie merkt ihn sich beim ersten Aufruf über die HA-Seitenleiste. Die Kamera kommt dann als Einzelbilder.

**Unterwegs: Hinweis statt Alarm** (standardmäßig an): Ist die Bridge im Druck weg, während das Handy außerhalb des
Heimnetzes ist (sein Netz hat keine Route zur Adresse der Bridge), schickt die Überwachung statt des Alarms einen leisen
Hinweis *Nicht zu Hause* – mit einem Knopf, der die VPN-App öffnet (die einzige installierte oder die dort gewählte). Zu
Hause bleibt es ein Alarm. Gilt für eine Bridge-Adresse als IP.

## Funktionen

*Funktionen* (Weboberfläche, unten in der Seitenleiste) zeigt alles, was das System kann, gruppiert in *Kern*,
*Bedienung*, *Komfort*, *Anbindungen* und *Drucker-Module*: was jede Funktion tut, was sie braucht, ob sie an ist, und
einen Link zur Erklärung hier. Ein Schalter pro Funktion, egal wo sie lebt – Einstellung der Bridge oder Modul im
Drucker (Klipper-Weg). Was die Installation festlegt (Umgebungsvariablen des Containers, Optionen des
Home-Assistant-Add-ons), steht als *von der Installation festgelegt* da und wird dort geändert, nie auf dieser Seite.
Geräte (App, Display, Orca-Plugin) zeigen, wie viele gekoppelt sind; eingerichtet werden sie am Gerät selbst.
*Einrichtung starten* lässt die Einrichtungsseite erneut laufen (siehe Installation). Ein ausgeschaltetes Drucker-Modul
verschwindet auch von der ACE-Seite. Die App hat dieselbe Seite unter *Mehr → Funktionen*; eine frisch gekoppelte App
öffnet gleich nach dem Koppeln die Einrichtung (mit NFC und Benachrichtigungen des Handys), eine schon vorher gekoppelte
zeigt nur einmal einen Hinweis.

## Einstellungen

*Einstellungen* in der Weboberfläche ändert die Bridge im laufenden Betrieb – Kamera, Druckvorschau, Slots
und RFID, Feuchte der Spulen, Meldungen, Verbrauch, Daten – ohne Neustart und ohne Portainer. Die Umgebung
des Stacks gibt nur die Startwerte; *zurücksetzen* stellt sie wieder her. Siehe
[Konfiguration](../configuration.md#changing-settings-at-runtime). Unten listet *Neu in der Bridge* die Änderungen
der letzten zehn Versionen (alle: [Changelog](../../CHANGELOG.md), englisch).

*Allgemein → Druckername* legt den Namen in Weboberfläche, App, Display und Home Assistant fest. Bleibt er leer, nimmt
die Bridge das Druckermodell aus der letzten Druckdatei (Orca schreibt es ans Ende, z. B. *Kobra 3*); das ACE-Modell
(*ACE 2 Pro*, *ACE Pro*) kommt von selbst vom Drucker.

<p align="center"><img src="../images/web-settings.png" width="760" alt="Einstellungen der Bridge"></p>

## Home Assistant

Home Assistant kann auf drei Arten mit der Bridge zusammenarbeiten, jede freiwillig (Einrichtung:
[Installation, Schritt 7c](installation.md#7c-home-assistant-optional)):

- **Gerät über MQTT** – mit `MQTT_HOST` schickt die Bridge Drucker, ACE, Slots, Meldungen und KI an deinen Broker, und
  Home Assistant legt das Gerät *<Druckername> (ace-lane-bridge)* (z. B. *Kobra S1 (ace-lane-bridge)*) von selbst an:
  Druckerzustand, Druckphase, Fortschritt, Restzeit und Fertig-Zeit, Datei, Schicht, Düse und Bett, ACE-Feuchte und
  -Temperatur, Trocknen, je Slot die Spule, ihr Restgewicht und ihre Feuchte-Schätzung, die Zahl der Meldungen und
  die wichtigste, die KI-Stufe – und als Diagnose die CPU des Druckers und des Klipper-Rechners. Der Drucker bekommt
  keinen weiteren Client. Alle Entitäten: [Konfiguration](../configuration.md#home-assistant-mqtt).
- **Weboberfläche in der Seitenleiste** – mit der Bridge als [Home-Assistant-Add-on](installation.md#variante-b--home-assistant-add-on)
  öffnet sich die ganze Weboberfläche in der HA-Seitenleiste (Ingress).
- **Die App unterwegs** – mit dem Add-on erreicht die App die Bridge über Home Assistant
  ([Fernzugriff](#unterwegs-fernzugriff)).

Ein **Raumsensor** im Lager (z. B. ein Zigbee-Feuchtesensor über Zigbee2MQTT) macht die Feuchte-Schätzung der Spulen
im Regal genau (`ROOM_SENSOR_TOPIC`). Ideen für Automationen: Nachricht, wenn *Meldungen* über 0 steigt, eine
Steckdose abschalten, wenn *Druckerstatus* auf *complete* geht, oder den Raumentfeuchter starten, wenn die ACE-Feuchte
steigt.

## KI-Fehldruck-Erkennung

Läuft [kobra-vision](../vision.md) (englisch), schickt die Bridge im Druck alle 10 s ein Kamerabild an die
KI und verfolgt den Wert über den Druck. Wird ein Druck zu Spaghetti, kommt die rote Meldung
**KI: wahrscheinlich Fehldruck (Spaghetti)** – in der Weboberfläche mit **Fehlalarm** / **Stimmt**, am Handy als Alarm
mit Kamerabild und **Pausieren** / **Stimmt** / **Fehlalarm**. Im Kamerabild stehen die Fundstellen als Rahmen.
*Fehlalarm* schaltet die KI für den Rest des Drucks still. Die ersten ~5 Minuten eines Drucks melden nie.
Standardmäßig warnt die KI nur; selbst pausieren kann sie, sobald du ihr traust (`VISION_ACTION=pause`).
Die Bilder werden gesammelt (bis 5 GB), damit die nächsten Stufen lernen können: Platte prüfen und
umgefallene Teile.

Gesteuert wird alles im Tab **KI**: Empfindlichkeit, melden oder pausieren, Ruhezeiten, ignorierte
Bereiche (z. B. die Spülrutsche), die Grundlinie, alle Ereignisse und die Bildersammlung zum
Kennzeichnen, Löschen oder Herunterladen – Details in [vision.md](../vision.md#the-ki-tab) (englisch).
In der App: *Mehr → KI*.

<p align="center"><img src="../images/app-ai-alarm.png" width="360" alt="KI-Alarm am Handy"></p>

## Terminal und Logs

**Terminal** zeigt, was der Drucker antwortet, und jeden Befehl, der über die Bridge ging – mit
Absender (ein Browser, der Trockner, die ACE-Karte, eine Slot-Zuordnung). Gib G-Code oder ein Makro
ein: `Tab` ergänzt aus der Befehlsliste des Druckers, `↑` `↓` blättern im Verlauf. Riskantes –
Not-Aus, `SAVE_CONFIG`, Neustarts, Düse über 260 °C, Bewegungen während eines Drucks – fragt vorher
nach. Senden geht nur auf gekoppelten Geräten.

**Logs**: *Bridge* ist das Log der Bridge (Filter nach Stufe, Suche, Download – kein Umweg über
Portainer); *Drucker* zeigt das Ende der Logdateien des Druckers (`moonraker.log`, …; nur die letzten
200 KB, auf Wunsch mehr); *Druck-Aufzeichnungen* sind die Aufzeichnungen jedes Drucks: *Protokoll* zeigt ein
lesbares Druckprotokoll (Konsolenmeldungen wie Start-Ablauf, Filamentwechsel und Auto-PA, dazu Zustandswechsel:
Druckstatus, Werkzeug, Soll-Temperaturen, Schicht, Auto-PA, Verstopfung, Fortsetzen), der Download-Knopf die Rohdaten.
Es bleiben die letzten 30 Drucke (*Einstellungen → Daten*). Das ausführliche Log unserer Klipper-Module am Drucker ist
der Schalter *Diagnose-Protokoll* (*Schalter → System*).

<p align="center"><img src="../images/web-terminal.png" width="760" alt="Terminal"></p>

## Geräte

**Geräte** listet jeden gekoppelten Browser, jedes Handy und Orca-Plugin mit dem Zeitpunkt der letzten
Nutzung. **Gerät hinzufügen** zeigt Code und QR-Code für ein neues Gerät; **Entfernen** sperrt einen
Schlüssel sofort (z.B. bei einem verlorenen Handy). *Entkoppeln* beim eigenen Browser vergisst dessen Schlüssel.
