"""ace-lane-bridge v3 - Kobra S1 / ACE 2 Pro <-> Spoolman <-> OrcaSlicer."""

from .i18n import tr

__version__ = "4.8.1"
__app_name__ = "ace-lane-bridge"
__description__ = "Kobra S1 with ACE 2 Pro ↔ Spoolman ↔ OrcaSlicer"

# Newest version first, shown in the web UI under "Settings" (the last 10 versions; the full history is in
# CHANGELOG.md). Texts in English, German in locale/de.json.
CHANGELOG = [
    ("4.8.1", "2027-01-01", [
        tr("App 1.24.1: reading a label photo failed on the phone with an error message"),
    ]),
    ("4.8.0", "2026-12-31", [
        tr("Label photo (app 1.24.0): photograph the label of a new roll, check what was read, and the app creates vendor, filament and spool in Spoolman and writes the tag"),
        tr("App 1.24.0: a sticker that was written before and belongs to no spool can be overwritten right after scanning it"),
    ]),
    ("4.7.0", "2026-12-22", [
        tr("Connection watch: a yellow message when Klipper keeps resending data to the print head or the main board – usually a loose cable or plug, before the print stops with a lost connection"),
        tr("When Klipper has stopped, the message says why in plain words and what to check, instead of only “Klipper is not ready”"),
    ]),
    ("4.6.2", "2026-10-28", [
        tr("Dryer: the bridge reads ACEPRO's highest drying temperature (max_dryer_temperature, default 60 °C) and stays below it – before, ASA/ABS at 65 °C were refused and the bridge retried quietly every hour. If the driver still refuses a start, the dryer card and the messages say why"),
    ]),
    ("4.6.1", "2026-10-26", [
        tr("App 1.23.1: through Home Assistant the add-on needs an administrator – the app now says so instead of “HTTP 403”; documentation updated, with a Home Assistant guide"),
    ]),
    ("4.6.0", "2026-10-26", [
        tr("App 1.23.0 away from home: through a second address (VPN such as NetBird) or – with the bridge as a Home Assistant add-on – through Home Assistant; the bridge tells the app its ingress path. Away from home a bridge gone during a print is a quiet hint with a button for the VPN app instead of the alarm"),
    ]),
    ("4.5.0", "2026-10-21", [
        tr("Eject a slot: pulls the filament out of the ACE so the spool can come off – on the display (Control → Filament), in the web UI (slot card) and in the app (spool card); Klipper with ACEPRO, not while printing"),
    ]),
    ("4.4.0", "2026-10-20", [
        tr("Empty spool without a matching one: instead of only pausing, the print waits over the waste chute and asks which loaded spool to continue with – in the web UI, the app (alarm), on the display and in Mainsail; one tap changes and resumes"),
        tr("App 1.21.0: scan Spoolman QR codes next to NFC – a refill with only the Spoolman sticker opens its spool card; archived spools come back from there, and a tag taken from an old spool body offers to archive that spool"),
        tr("Endless spool: the mode “Same colour” is now called “Same colour and material” – that is what it always matched"),
    ]),
    ("4.3.0", "2026-10-20", [
        tr("Swappable hotends (e.g. 0.2/0.4/0.6): choose the hotend in use on the ACE page, in the app or on the display – Klipper takes its PID, nozzle size and Z correction at once; measure the PID once per hotend"),
        tr("Auto PA per nozzle: Spoolman keeps a PA table per nozzle – after a hotend change a filament without values for that nozzle is measured at the next print"),
        tr("Print start check: a file sliced for another nozzle than the hotend in use is stopped (with our Orca profiles before anything heats up, otherwise paused at once)"),
    ]),
    ("4.2.0", "2026-10-19", [
        tr("Printer CPU also with Klipper on a Pi: the bridge reads it from the Moonraker Rinkhals keeps running on the printer and shows it on the printer card, the display and in Home Assistant"),
        tr("Camera with Klipper on a Pi: no continuous stream any more where the camera hangs on the printer (it took the printer CPU to 100 %) – snapshots follow the printer CPU as under Rinkhals"),
    ]),
    ("4.1.0", "2026-10-19", [
        tr("Direct feed: filament by hand straight in the toolhead (e.g. TPU) while the ACE stays on – switched on the ACE page, in the app or on the display with the spool you inserted; red bar while it is on, consumption, PA and Z offset from that spool"),
        tr("Clog detection: “Log only” as a third reaction"),
        tr("ACE humidity and firmware showed “–” after a Klipper restart when Mainsail was open – the bridge now notices and fetches them again within a minute"),
    ]),
    ("4.0.2", "2026-10-14", [
        tr("Web UI on a phone: a slot card with a long spool name no longer runs over the right edge"),
    ]),
    ("4.0.1", "2026-10-14", [
        tr("Slot cards: “ACE reports the slot as empty” only for a slot taken out by hand – no longer on every slot while the ACE is switched off"),
    ]),
    ("4.0.0", "2026-10-14", [
        tr("First release for everyone: documentation for newcomers with the supported printers (Kobra S1, Kobra 3), the Home Assistant add-on and a check list – an update from 3.x changes nothing"),
        tr("Report a bug: the diagnostics name the printer and the ACE model"),
    ]),
    ("3.19.0", "2026-10-14", [
        tr("Printer or ACE switched off: the slot cards keep their spools and show them dimmed with “Offline – last known” (web, app, display)"),
        tr("The printer's name comes from the print file (e.g. Kobra 3) or the setting “Printer name”, the ACE's from the driver – no fixed “Kobra S1” and “ACE 2 Pro” any more"),
    ]),
    ("3.18.2", "2026-10-13", [
        tr("Purge log: every colour change says where its purge comes from – set by Orca, the firmware's own purge on Rinkhals (now with its length), or nothing set (print start, endless spool, by hand)"),
    ]),
    ("3.18.1", "2026-10-13", [
        tr("Pause, resume and cancel answer at once even when the printer takes a minute (Rinkhals heats up again first); web and app show “Resuming …” instead of the buttons"),
        tr("ACE switched off: the slots no longer count as emptied – the spools stay in their slots"),
    ]),
    ("3.18.0", "2026-10-13", [
        tr("Dryer: “lid open?” when the ACE stays more than 10 °C below its target (web, app notification); a drying run can be discarded – its spools go back to the moisture from before"),
        tr("Moisture estimate: drying approaches the humidity the ACE measures – a run with the lid open hardly counts"),
        tr("Dryer fault of the ACE (e.g. PTC_err): no automatic restart any more, red message"),
        tr("Print card: “x of y still to print” and what is left on the spool, instead of “~y, x left”"),
        tr("Rinkhals: no negative interim booking when a slot is unloaded (retract and cut)"),
    ]),
    ("3.17.0", "2026-10-13", [
        tr("Original Anycubic tags: the one fitting spool on the shelf (material, colour, vendor) is assigned automatically; with several a message asks"),
        tr("Rinkhals: the loaded slot comes from the hub (current_filament) – slots that are only busy no longer count as loaded"),
        tr("Rinkhals: never a continuous camera stream (it took the whole printer CPU), the printer CPU is shown on the printer card; switching the stream setting takes effect at once"),
    ]),
    ("3.16.1", "2026-10-13", [
        tr("AI print-failure detection marked as experimental on the Features page and in the docs (what is tested and what is not)"),
    ]),
    ("3.16.0", "2026-10-13", [
        tr("Features page: everything the system can do in one place – what it does, what it needs, on/off, one switch per feature (bridge or printer), link to the docs"),
        tr("New installations start with the core and a setup page (found, choose, what is left to do); existing ones keep every switch and get a hint"),
    ]),
    ("3.15.0", "2026-10-13", [
        tr("Pause and cancel during the print start (Klipper + ACEPRO with kobra_seq): holds at the next safe point, lifts the nozzle, resume continues there; cancel ends the print as cancelled"),
    ]),
    ("3.14.0", "2026-10-13", [
        tr("Report a bug: Logs → Report a bug copies the diagnostics (versions, setup, slots, settings, log – without addresses and keys) and opens the GitHub form"),
    ]),
    ("3.13.0", "2026-10-12", [
        tr("Home Assistant: the web UI works in the HA sidebar (ingress) without patches – relative paths, the camera as single images, camera links and app pairing point at the bridge's direct address"),
        tr("HA_INGRESS_TRUST (off by default): the HA sidebar counts as a paired device – only requests from HA's ingress proxy"),
        tr("Slot card: the spool name opens the spool under Filament → Spools (idea from MineTech13's add-on)"),
    ]),
    ("3.12.0", "2026-10-12", [
        tr("Rinkhals is back: the bridge works with the stock firmware (Rinkhals) and with Klipper + ACEPRO and detects which one runs – no setting"),
        tr("Rinkhals: ACE card with endless spool, runout detection and the firmware's purge multiplier – presets, slider and the purge in mm and g for every pair of loaded colours; changes during a print only after confirming"),
        tr("Rinkhals: consumption, dryer, slot data for spools without a tag, print check and camera (frame rate follows the printer's CPU, “throttled” in the corner) as in bridge 2.x"),
        tr("English is the main language now; German can be chosen per browser, app and Orca panel – UI_LANGUAGE sets the default"),
        tr("Spoolman names: new installs get “Shelf” and “Template”, existing German names (“Regal”, “Vorlage”) are kept"),
        tr("Plugin 0.7.0: English/German, the usage preview adds the firmware purge on Rinkhals and warns about a slot without material"),
        tr("App 1.15.0: English/German (also Android's per-app language), ACE card for Rinkhals"),
    ]),
    ("3.11.2", "2026-10-12", [
        tr("Orca profiles: if neither the filament nor its template names an Orca base profile, “Generic <material> "
           "@System” applies (before, the plugin reported “–” not found)"),
        tr("Plugin 0.6.1: base profile names ignoring case and with an optional “@System”, a clear message without a "
           "base profile, profiles are no longer rewritten at every Orca start (values per nozzle variant)"),
    ]),
    ("3.11.1", "2026-10-12", [
        tr("Fixed: the bridge hung at times (web UI frozen, buttons without effect, “discard” did not work) – it "
           "waited for its own answers to Klipper and processed nothing meanwhile"),
        tr("Fixed: during the print start the bridge resent the PA values every 15 s; dozens of commands piled up in "
           "Klipper (a pause waited behind them). Now at most one request stays open"),
        tr("Fixed: app 1.14.0 showed “answer of the bridge unreadable” after a failed PA measurement"),
        tr("App 1.14.1: also survives missing values in an answer of the bridge in the future"),
    ]),
    ("3.11.0", "2026-10-11", [
        tr("USB tunnel now also in the web UI (ACE page) and the app (ACE window): state, last event and the three "
           "switches"),
        tr("ACE page: dryer, resume, clog and USB tunnel on the left, ACE and pressure advance on the right"),
        tr("Internal cleanup: the interface split into areas, all state files are written equally safely"),
        tr("App 1.14.0: section USB tunnel in the ACE window"),
    ]),
    ("3.10.0", "2026-10-11", [
        tr("USB tunnel between printer and Klipper computer: status line (connected, printer off, connecting … "
           "attempt n), a message when the watchdog gives up, a tile under display → System, a hint in the Klipper "
           "error message"),
        tr("Display: new switch tab “System” with the three switches of the USB watchdog and the diagnostic log – "
           "“Monitoring” fits without scrolling again"),
        tr("Purge log: every colour change with the purge length from Orca, per colour pair across all prints (basis "
           "for learning purge lengths)"),
        tr("Cleanup: leftovers of the purge multiplier from the GoKlipper days removed, the unneeded subscription of "
           "the filament encoder (changed constantly while printing) dropped"),
    ]),
    ("3.9.0", "2026-10-11", [
        tr("Print phase instead of just “Printing”: web, app, display and Home Assistant show what the printer is "
           "doing – “Heating bed 63/100 °C”, “Heat soak 5/15 min”, “Wiping nozzle”, “Probing Z”, “Measuring bed "
           "mesh”, “Change to slot 2 · loading”, “Purging”, “Measuring pressure advance”, “Printing · layer 34/120”"),
        tr("Needs kobra-klipper with the module kobra_phase (new print start); without it, change, PA and layer remain"),
        tr("App 1.13.0: print phase on the home page, in the live notification and in the widget"),
        tr("Display: the top left corner stays free – the viewer app on the printer swallows every touch there (hold "
           "5 s = exit), so the home button was hard to press; light button now top right next to the clock"),
    ]),
    ("3.8.0", "2026-10-10", [
        tr("Print log: Logs → print recordings → “Log” shows every print readably – start sequence, filament "
           "changes, auto PA, console messages, temperatures, layer, clog, resume"),
        tr("The recordings now also contain the printer console (without temperature reports)"),
        tr("Switch “Diagnostic log” (monitoring): detailed Klipper log of our modules, on during development"),
    ]),
    ("3.7.0", "2026-10-10", [
        tr("Display: files on the printer with thumbnails, start a print with a look at the slots, “Print again” "
           "after the print"),
        tr("Display: fine-tune the first layer while printing (Z ±0.01–0.05 mm) and save it for the filament in "
           "Spoolman; skip single objects"),
        tr("Display: macro prompts (e.g. filament runout), Klipper errors large with “Reload Klipper”, all messages, "
           "IP and versions, reboot/shut down the Pi"),
        tr("Display: no mouse cursor, off button per heater, cancel only while paused, emergency stop everywhere "
           "with confirmation"),
    ]),
    ("3.6.1", "2026-10-10", [
        tr("ACE humidity and firmware were missing after a printer restart when the ACE connected later than Klipper"),
    ]),
    ("3.6.0", "2026-10-10", [
        tr("Display: new area Control – temperatures (quick choice from the loaded spools, number pad), moving "
           "(home, jog 0.1–50 mm, motors off), filament (load, unload a slot, extrude), fans, measure bed meshes, "
           "reload Klipper, emergency stop (press and hold)"),
        tr("Moving, loading and macros are blocked while printing; the bridge sends only fixed commands with limits"),
    ]),
]
