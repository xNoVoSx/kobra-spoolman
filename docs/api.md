# Bridge HTTP API

[Back to README](../README.md)

Base URL: `http://<docker-host>:7913`. All responses are JSON; errors are `{"error": "…"}` with a
4xx/5xx status. CORS is open (`*`), so browser tools and the Orca panel can call it directly.

**Language:** texts in answers (errors, hints, messages, status lines) follow the request — `?lang=de` or the
header `X-Lang: de` (web UI, app and plugin send it), else the browser's `Accept-Language`, else the bridge's default
`UI_LANGUAGE`. Supported: `en`, `de`. Stable codes (states,
sources, keys) never change with the language.

**Print start:** while the printer module `kobra_seq` runs the start sequence, `POST /api/print/pause|resume|cancel`
go to its endpoint (no wait for Klipper's G-code lock); `printer.state` in `/api/app/state` is `paused` while the start
sequence is paused and `printer.start_seq` holds `paused`, `requested` (`pause`/`cancel`), `step`, `index`, `steps`
(`null` outside the start sequence).

**Base path:** the web UI and the API work under any base path (Home Assistant ingress serves them under
`/api/hassio_ingress/<token>/`). With `HA_INGRESS_TRUST=true` a request from HA's ingress proxy counts as the paired
device `ha_ingress` (see [configuration](configuration.md)).

**Keys:** reading is open. Everything that writes (Spoolman, slot assignment, open items) or makes
the printer do something (dryer) needs the key of a [paired device](#pairing-devices) in
`Authorization: Bearer <key>` — marked *(paired)* below. Without one: 401 (unknown key) or 403
(nothing paired yet).

## Status

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | web UI (phone, desktop, ultrawide); files under `/static/` |
| GET | `/api/health` | version, uptime, connections, settings, safety warnings, changelog; `printer_name` (setting or from the last print file, `null` = unknown — say *Printer*) and `ace_model` (`"ACE 2 Pro"`, `"ACE Pro"` or `null`), both also in `/api/app/state` |

```json
{
  "app": "ace-lane-bridge", "version": "2.3.0", "uptime_s": 5231,
  "moonraker": {"url": "http://192.168.1.50:7125", "connected": true, "klippy_ready": true},
  "spoolman": {"url": "http://spoolman:8000", "connected": true, "version": "0.26.1", "spools": 6},
  "print_state": "standby", "booking": true, "open_items": 0, "warnings": []
}
```

## Slots

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/slots` | per slot: what the ACE reports, the assigned spool, hints, `live` (`false` while the printer or the ACE is off — the spool is then Spoolman's last known assignment; also in `/api/app/state`); plus live/last usage and open items |
| POST | `/api/slots/{n}` | *(paired)* `{"spool_id": 5}` assign a spool to slot *n* (the previous one goes to the shelf), `{"spool_id": null}` unload |
| GET | `/api/spools?slot=n` | assignable spools; with `slot` each entry has `match` (`material`, `color`, `full`) against the ACE |

A slot entry:

```json
{
  "slot": 1, "gate": 0,
  "ace": {"present": true, "active": false, "material": "PLA Silk", "color": "52D2BC"},
  "spool": {"spool_id": 3, "display_name": "Anycubic PLA Silk Green", "material": "PLA",
            "remaining_weight": 585.2, "orca_filament_id": "SM000010"},
  "hints": []
}
```

## Consumption

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/usage` | running print per slot (`live`), last print per slot, open items |
| GET | `/api/jobs?limit=20` | print history: per slot mm/g, spools, G-code targets (from the bridge's own parse of the print file), overhead, warnings; `transitions` (from/to slot and colour, `purge_mm` and `purge_source` of that change – see `/api/purge` –, `count`) |
| GET | `/api/purge` | purge log per colour pair across prints (`data/usage/purge.jsonl`, last 2000 changes): `from_color`, `from_material`, `to_color`, `to_material`, `count`, `purge_mm` (last 10 values Orca set — `ACE: Purge settings updated` on the console; `0` with *Purge in prime tower*), `last_at`, `last_file`, `sources` (changes per source: `orca` = set by the change G-code, `firmware` = Rinkhals purges by itself, `purge_mm` from the firmware's formula, `other` = nothing set – print start, endless spool, by hand –, `unknown` = logged before 3.18.2 without a length). Groundwork for learning purge volumes per pair |
| GET | `/api/open` | open items |
| POST | `/api/open/{id}` | *(paired)* `{"spool_id": 5}` book an open item onto a spool |
| DELETE | `/api/open/{id}` | *(paired)* discard an open item |

A history entry:

```json
{
  "file": "Blade_PLA_0.2_56m37s.gcode", "state": "complete",
  "total_mm": 8025.0, "target_mm": 7487.7, "overhead_mm": 537.3, "loads": 2, "changes": 1,
  "slots": [
    {"slot": 1, "mm": 4970.0, "g": 14.82, "target_mm": 4826.9, "overhead_mm": 143.1,
     "spools": [{"id": 3, "label": "#3 Anycubic PLA Silk Green", "mm": 4970.0}]},
    {"slot": 2, "mm": 3055.0, "g": 9.11, "target_mm": 2660.8, "overhead_mm": 394.2,
     "spools": [{"id": 4, "label": "#4 Anycubic PLA White", "mm": 3055.0}]}
  ],
  "warnings": []
}
```

## Orca

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/orca/profiles` | Orca values per filament that has an active spool |
| GET | `/api/orca/state` | everything the Orca panel needs (slots, usage, profile hash) at one fixed URL; also `language` (the bridge's default, for the panel), `driver` (`acepro` or `rinkhals`) and on Rinkhals `purge` (`{"model": …}` — the firmware purge model, the panel adds the purge per colour change to its usage preview) |
| POST | `/api/orca/backsync` | *(paired)* write changed Orca values back to Spoolman |
| POST | `/api/orca/reset` | *(paired)* clear filament fields so the template / base profile applies again |

`GET /api/orca/profiles` (one entry):

```json
{
  "orca_id": "SM000008", "filament_id": 8, "display_name": "Sunlu PETG 2.0 Lavender",
  "base": "Generic PETG @System", "template": "Template PETG",
  "values": {"nozzle_temperature": 250, "fan_min_speed": 20, "default_filament_colour": "#685BC7", "filament_id": "SM000008"},
  "sources": {"nozzle_temperature": "filament", "fan_min_speed": "vorlage", "default_filament_colour": "filament"},
  "spools": [{"id": 1, "remaining_weight": 1000.0, "slot": null}],
  "hash": "fc4c4e7cb9f3"
}
```

`sources` tells where each value comes from: `filament`, `vorlage` (template),
`override-filament` / `override-vorlage` (free Orca overrides). The base profile itself is resolved
by the plugin inside Orca, so the values always match the installed Orca version. `base_source` says
where `base` comes from: `filament`, `template`, `fallback` (neither names one: `Generic <material>
@System`, since 3.11.2) or `null` (no material either).

`POST /api/orca/backsync`:

```json
{"orca_id": "SM000009", "changes": {"nozzle_temperature": "235", "slow_down_layer_time": "8"}}
```
→ `{"ok": true, "applied": {"nozzle_temperature": 235, "slow_down_layer_time": "8"}, "ignored": []}`

`POST /api/orca/reset`:

```json
{"orca_id": "SM000009", "keys": ["fan_max_speed", "slow_down_layer_time"]}
```

## Dryer (ACE)

Nothing is written to Spoolman; the commands go to the printer, so they need a paired device.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/dryer` | humidity, ACE temperature, dryer state, `error` (dryer fault the ACE reports, e.g. `PTC_err`, else null — the bridge then never restarts by itself), highest allowed temperature with reasons (`required.ace_max` = what the ACE and its driver allow, `required.driver_max` = ACEPRO's `max_dryer_temperature` or null), `refused` (`{"temp", "at"}` when ACEPRO refused the last start, else null), automation settings, last event |
| POST | `/api/dryer/start` | *(paired)* `{"temp": <°C or null>, "hours": <h or null>}` — null = automatic / automation's max hours; capped by the loaded filaments |
| POST | `/api/dryer/stop` | *(paired)* stop drying |
| POST | `/api/dryer/config` | *(paired)* automation: `enabled`, `start_above`, `stop_below` (%), `max_hours`, `pause_minutes`, `while_printing`, `start_delay_minutes` (humidity must stay above `start_above` this long, default 15) |
| POST | `/api/dryer/schedule` | *(paired)* `{"at": <ISO time or epoch s>, "temp": <°C or null>, "hours": <h or null>}` — one planned start, at most a week ahead; the temperature is capped like a manual start |
| DELETE | `/api/dryer/schedule` | *(paired)* remove the planned start |

The dryer block is also part of `/api/slots` and `/api/app/state`. Data source: ACEPRO's
`ace_instance_0` object in the bridge's Moonraker subscription; commands: `ACE_START_DRYING TEMP= DURATION=`
/ `ACE_STOP_DRYING`. While drying, `run` describes the current run: `source` (`hand`, `plan`, `spule`,
`auto`), `until` (epoch s), `until_iso`, `temp`, `restarts`. Runs started by hand, by plan or on insert
last until `until` regardless of humidity; if the ACE stops early, the bridge restarts it with the
remaining time (at most 3 times). Only the automation stops when the humidity falls below `stop_below`.

## Humidity and spool moisture

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/humidity?hours=24` | ACE history (at most `HUMIDITY_DAYS`): `points` (`[time, humidity, temp, target, drying]`, one per minute, thinned to ≤ 1500), `sessions` (every drying: start/end, target temperatures, `source` (`auto`, `hand`, `plan`, `spule`, `drucker`, `unbekannt`), `reason`, `end_reason`, humidity before/after, loaded spools with their moisture score at the start, `lid_open_now` / `lid_minutes` (the ACE stayed > 10 °C below its target), `discarded`), `prints` (bands from the history), `automation` thresholds |
| POST | `/api/humidity/sessions/{id}/discard` | *(paired)* the drying run did not dry (lid open, fault): its spools go back to the moisture estimate from before it (also in Spoolman); only ended runs (409 while running) |
| GET | `/api/spool/{id}/moisture` | moisture estimate of a spool: `score` (100 = drying recommended), `state` (`ok`, `soon`, `wet`, `unknown`), `needs_drying`, `where`, `last_dried`, `params` (material, `dry_temp`, `dry_hours`, `open_days`), `hours_needed`, `history` (inserted, removed, dried) |
| POST | `/api/spool/{id}/dried` | *(paired)* dried outside the ACE: `{"temp": 55, "minutes": 360}` |

The estimate is a model, not a measurement: a spool takes up water with the humidity around it
(ACE sensor while loaded, room sensor or `ROOM_RH` on the shelf, `DRY_LOCATIONS`) and loses it while
drying, faster the closer the temperature is to the material's maximum. `/api/app/state` carries the
short form per spool as `moisture`. When the Spoolman fields exist, the bridge also writes
*Moisture estimate*, *Zuletzt im ACE* and *Last dried*.

**Print start check.** At the start of a print the bridge compares each tool of the file with its slot
(empty, material, colour, no spool, needs drying) and shows the result as messages
`check<slot><kind>`; with `WET_PRINT_ACTION=pause` a spool that needs drying pauses the print once.

## Settings

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/settings` | `groups` (`name`, `items` with `key`, `label`, `kind` (`bool`, `float`, `int`, `text`, `choice`), `min`/`max`, `unit`, `help`, `options`, `value`, `default`, `changed`) and `readonly` (addresses that need a restart) |
| POST | `/api/settings` | *(paired)* `{"<key>": value, …}` — only the keys sent; on any invalid value nothing is changed (400 with a German message) |
| POST | `/api/settings/reset` | *(paired)* `{"key": "<key>"}` — back to the start value from the environment |

## ACE settings

Settings of the ACE the printer display does not show — per driver (`settings.variant`):

- **`acepro`** (Klipper + ACEPRO): read live from the `ace` object in the bridge's Moonraker subscription; endless spool
  and its mode.
- **`rinkhals`** (stock firmware): GoKlipper's own ACE configuration, read through Moonraker
  (`/printer/filament_hub/get_config`) every 10 minutes and right after a change; endless spool (= `auto_refill`),
  runout detection and the firmware's purge multiplier.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/ace` | `settings` (below) and `purge` — on Rinkhals the purge per colour change between the loaded spools, `null` on ACEPRO. `?multiplier=1.5` computes `purge` for another multiplier ("what if") |
| POST | `/api/ace/options` | *(paired)* change settings, any of the keys in `settings.options`. ACEPRO: `{"endless_spool": bool}`, `{"endless_mode": "exact"\|"material"\|"next"}` — `ACE_ENABLE_ENDLESS_SPOOL` / `ACE_DISABLE_ENDLESS_SPOOL` / `ACE_SET_ENDLESS_SPOOL_MODE`, allowed while printing, the answer waits up to 2 s for the driver. Rinkhals: `{"endless_spool": bool}`, `{"runout_detect": bool}` (GoKlipper `set_config`), `{"flush_multiplier": 0.1–3.0}` (`SET_ACE_FLUSH_MULTIPLIER`); during a print only with `"confirm_printing": true`, else **409** — the firmware uses it from the next colour change |
| POST | `/api/ace/flush_multiplier` | *(paired)* Rinkhals: `{"value": 1.0, "confirm_printing": false}` — the same as `options` with `flush_multiplier` (kept for bridge-2.x clients) |

`settings`:

```json
{"present": true, "variant": "rinkhals", "firmware": null, "model": "Anycubic Color Engine Pro 2.0", "printing": false,
 "options": ["endless_spool", "runout_detect", "flush_multiplier"],
 "endless_spool": true, "endless_mode": null, "endless_modes": {}, "runout_detect": true,
 "flush_multiplier": 1.0, "flush_multiplier_editable": true, "flush_volume_min": 107, "flush_volume_max": 800,
 "limits": {"flush_multiplier": [0.1, 3.0]}, "presets": {"minimal": 0.1, "normal": 1.0, "maximum": 3.0},
 "read_at": "2026-10-12T11:04:49"}
```

On ACEPRO `options` is `["endless_spool", "endless_mode"]`, `endless_mode` is `exact`, `material` or `next` and
`endless_modes` maps each mode to a description; the Rinkhals-only keys are missing.

`purge` (Rinkhals):

```json
{"flush_multiplier": 1.0, "first_load_mm": 95.0,
 "slots": [{"slot": 1, "color": "685BC7", "density": 1.27, "name": "Sunlu PETG 2.0 Lavender"}, …],
 "pairs": [{"from_slot": 1, "to_slot": 2, "from_name": "…", "to_name": "…", "from_color": "685BC7",
            "to_color": "C52E79", "volume_mm3": 265, "mm": 107.2, "g": 0.31}, …]}
```

`volume_mm3` is the firmware's colour volume before the multiplier, `mm` the purge length (1.75 mm filament), `g` its
weight with the target filament's density. On ACEPRO the purge per colour change comes from Orca's flushing volumes
(printer profile, see [installation](installation.md#orca-printer-profile)). `/api/app/state` contains `ace` (the
settings).

## Auto-PA (pressure advance)

For the Klipper module `kobra_pa` (load-cell PA measurement). The bridge subscribes to its status, sends each slot's
PA from Spoolman (`KOBRA_PA_SET`: table, fixed value or "not measured yet") and writes new results to the filament
(`pa_table` as JSON text, `pressure_advance` = K at 200 mm/s). Only values on the filament itself count, not inherited
ones. `/api/app/state` contains `pa`. Since 4.3.0 `pa_table` holds one table per nozzle
(`{"nozzles": {"0.4": {"speeds": [...], "k": [...], "temp", "kind", "date"}, "0.6": {...}}}`, the older single table
reads as the table of its nozzle); the nozzle in use comes from `kobra_nozzle` (without it 0.4).

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/pa` | `present`, `sync` (setting `PA_SYNC`), `enabled`, `auto`, `patched` (Klipper with per-move PA), `measuring`, `calibrating`, `nozzle` (values are for this nozzle), `slots` (`slot`, `filament_id`, `name`, `state` — `table`, `needed`, `failed`, `empty` —, `source` — `table`, `manual` —, `speeds`, `k`, `k_ref`, `date`, `active`, `nozzles` — nozzles with a table), `last` (last result) |
| POST | `/api/pa/switch` | *(paired)* `{"enabled": bool, "auto": bool}` (either) — `KOBRA_PA ENABLE= AUTO=`, stored in the printer |
| POST | `/api/pa/calibrate` | *(paired)* `{"slot": 1}` — measure the loaded slot now (~2 min, not while printing); the result arrives through the status |
| POST | `/api/pa/forget` | *(paired)* `{"filament_id": 5}` — delete the filament's PA for the nozzle in use (other nozzles keep theirs) so the next print measures again |

## Resume after power loss

For the Klipper module `kobra_resume` (saves the last executed file position while printing; resumes by probing the
part's height with the load cell). `/api/app/state` contains `resume`; an interrupted print is also an error message
`resume` (an alarm in the app).

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/resume` | `present`, `enabled`, `pending` (`file`, `pos`, `progress`, `layer`, `layers`, `tool`, `saved_at`), `running`, `error`, `result` |
| POST | `/api/resume` | *(paired)* `{"confirm": true}` required, otherwise **409** — `KOBRA_RESUME CONFIRM=1` in the background (heat, home X/Y, probe Z on the part, purge, continue; several minutes) |
| POST | `/api/resume/discard` | *(paired)* drop the saved print |
| POST | `/api/resume/switch` | *(paired)* `{"enabled": bool}` — `KOBRA_POWERLOSS ENABLE=`, stored in the printer |

## Switches of the Klipper modules

One list for every switch of the printer's Klipper modules (`kobra_pa`, `KOBRA_FILAMENT_Z`, ACEPRO endless spool,
`kobra_resume`, `kobra_clog`, `kobra_io` light and sounds). State from the subscription; a module that is missing has
no entries. The bridge only ever sends the command listed for a key — never free G-code.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/setup` | first start (`setup.py`): `state` (`new` / `done` / `existing`), `open_setup`, `hint`, `found` (`platform`, `printer`, `ace`, `spoolman`, `spoolman_version`, `camera` true/false/null, `printer_modules`), `features` (as `/api/features`); `/api/health` carries `setup` too |
| POST | `/api/setup/done` | *(paired)* the setup page was gone through — it no longer opens by itself |
| GET | `/api/features` | every feature in one list (`features.py`): `groups`, `items`: `key`, `group`, `title`, `text`, `needs`, `doc` (link into usage.md), `available`, `on`, `switchable`, `source` (`core`, `setting`, `printer`, `install`, `client`), `why`, `paired` (clients) |
| POST | `/api/features/<key>` | *(paired)* `{"on": true}` — switches where the switch lives (bridge setting or printer module); `409` for what is not switchable here (set by the installation, a client, the core, not installed) |
| GET | `/api/switches` | `groups` (`print`, `watch`, `io`, `system` — groups without items are left out), `items`: `key`, `group`, `kind` (`switch` with `on`, `choice` with `options` and `current`), `title`, `hint`, `sensitive` |
| POST | `/api/switch` | *(paired)* `{"key": "pa", "value": true}` — 404 unknown or missing key, 409 locked, 503 Klipper not ready (USB watchdog: not running) |
| GET | `/api/usb` | USB tunnel watchdog on the Klipper computer: `available`, `alive`, `state` (`ok`/`warn`/`bad`/`off`), `detail`, `gadget`, `tries`/`max_tries`, `gave_up`, `restarts`, `max_speed`, `switches`, last `events` (`at`, `text`). Read from Moonraker's database (namespace `kobra_usb`, key `state`, written by the watchdog); the switches `usb_watch`, `usb_auto_restart`, `usb_full_speed` (group `system`) go through `/api/switch` into key `switches` |

Keys: `pa`, `pa_auto`, `filament_z`, `endless`, `endless_mode` (`exact`/`material`/`next`), `powerloss`, `clog`,
`clog_action` (`warn`/`pause`), `light`, `light_auto`, `sound`, `sound_done|error|clog|change|prompt`, `debug`
(`KOBRA_DEBUG`, detailed log of the Klipper modules).

`GET /display` serves the view for the printer's touchscreen (800×480).

## Machine control

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/machine` | `ready`, `position` [x, y, z], `homed` (e.g. `xyz`), `move_allowed`, `extrude_allowed`, `steps`, `extrude_steps`, `slots`, `macros` (`key`, `label`, `confirm`), `running`, `error` |
| POST | `/api/machine/{action}` | *(paired)* `home` `{"axes": "all"\|"xy"\|"z"}`, `jog` `{"axis": "x", "dist": -10}` (±0.1/1/10/50, Z ≤ 10, axis must be homed), `motors_off`, `extrude` `{"mm": 10}` (±5/10/50, nozzle ≥ 170 °C), `load` `{"slot": 2}` (`T1`), `unload` (`ACE_SMART_UNLOAD`), `eject` `{"slot": 2}` (`ACE_FULL_UNLOAD TOOL=1`, ACEPRO only), `macro` `{"key": "bed_mesh_all", "confirm": true}` |

Also `zadjust` `{"delta": 0.025}` (±0.01/0.025/0.05, allowed while printing; the sum since the print started is in
`z_session`) and `exclude` `{"name": "PART_1", "confirm": true}` (only while printing). `POST /api/machine-z/save`
adds `z_session` to the loaded filament's `z_offset` in Spoolman (clamped to ±0.5 mm). `GET /api/machine` also has
`z_offset`, `z_steps`, `z_session`, `z_filament`, `objects` (`name`, `excluded`, `current`).

## Print files, prompts, system (display)

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/files` | newest 60 `.gcode` files: `path`, `modified`, `est_s`, `weight_g`, `layer_height`, `thumb`, `tools` (`slot`, `type`, `color`) |
| GET | `/api/files/thumb?path=` | the file's preview picture (≤ 300 px) |
| GET | `/api/files/check?path=` | the file's tools next to the slots with `hints` (no spool, material, colour) and `ok` |
| POST | `/api/files/start` | *(paired)* `{"path": "...", "confirm": true}` — only when idle |
| POST | `/api/prompt` | *(paired)* `{"id": 0}` — sends the G-code the macro gave that button, closes the prompt; `/api/prompt/close` closes it. The open prompt is `prompt` in `/api/app/state` (`title`, `text`, `rows`, `footer`) |
| GET | `/api/system` | `bridge`, `ips`, `host`, `os`, `klipper`, `klippy_state`, `klippy_message` |
| POST | `/api/system/reboot` · `/api/system/shutdown` | *(paired)* the Klipper Pi, `{"confirm": true}`, not while printing |

Refused while printing (409) except `extrude` when paused; 503 when Klipper is not ready. `home`, `load`, `unload`
and `macro` run in the background (`started: true`); a failure shows in `error`. Temperatures and fans:
`POST /api/print/tune`; emergency stop and Klipper restart: `POST /api/print/{action}`.

## Clog detection

For the Klipper module `kobra_clog` (compares, per 20 mm of extrusion, what the extruder fed with what the filament
encoder saw). `/api/app/state` contains `clog`; a suspected clog is an error message `clog` (an alarm in the app) until
the filament moves normally again or the print is paused/ended.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/clog` | `present`, `enabled`, `action` (`log`/`warn`/`pause`), `available` (encoder found), `suspect`, `alarm` (`extruder_mm`, `encoder_mm`, `ratio`, `action`, `time`), `alarms`, `min_ratio`, `last_ratio` |
| POST | `/api/clog/switch` | *(paired)* `{"enabled": bool}` and/or `{"action": "log"\|"warn"\|"pause"}` — `KOBRA_CLOG ENABLE= ACTION=`, stored in the printer |
| GET | `/api/mcu` | Connection watch (any Klipper, no module): `enabled`, `mcus` (e.g. `["mcu", "nozzle_mcu"]`), `window_s` (600), `warn_events` (3), `counts` per MCU within the window (`events` = polls with new retransmissions, `retransmit`, `invalid` bytes), `totals` (Klipper's counters `bytes_retransmit`/`bytes_invalid` at the last poll), `stopped` (after a shutdown: `mcu`, `kind` `lost`/`fault`/`timer`/`other`, `text`). Unstable connections are warn messages `mcu_<name>`; after a shutdown the error message `klippy` carries the reason in plain words |
| GET | `/api/direct` | Direct feed (Klipper module `kobra_direct`): `available`, `active`, `spool_id`, `label`, `material`, `color`, `tool` (tool of the running print), `warning` (text for the red bar while it is on). Also `direct` in `/api/app/state` |
| POST | `/api/direct` | *(paired)* `{"enable": true, "spool_id": 17, "unload": false}` / `{"enable": false}` — `KOBRA_DIRECT ENABLE=1 SPOOL= NAME= [UNLOAD=1]` / `ENABLE=0`. 409 during a print or when Klipper refuses (e.g. ACE filament still in the head without `unload`), 503 without the module |
| GET | `/api/nozzle` | Swappable hotends (Klipper module `kobra_nozzle`): `available`, `enabled`, `check` (print start check), `active`, `name`, `diameter`, `z`, `pid` (`[Kp, Ki, Kd]` in use), `pid_measured`, `measuring`, `hotends` (`id`, `name`, `diameter`, `pid` — measured —, `z`, `default`), `last` (last PID measurement: `hotend`, `ok`, `time`, `pid`, `error`), `error` (failed measurement), `warning` (uncalibrated hotend). Also `nozzle` in `/api/app/state` |
| POST | `/api/nozzle` | *(paired)* any of `{"hotend": "ceramic_06", "check": true, "enabled": true, "z": 0.02}` — `KOBRA_NOZZLE SELECT= CHECK_PRINT= ENABLE= Z=`. Hotend and on/off not during a print or PID measurement (409); 404 unknown hotend, 400 Z outside ±0.5 mm, 503 without the module |
| POST | `/api/app/spool/{id}/unarchive` | *(paired)* back from the archive (to the shelf). `GET /api/app/spool/{id}` also returns archived spools (`archived: true`, e.g. found by a Spoolman QR code); putting an archived spool into a slot (`…/location`) brings it back. `POST /api/app/tag/link` answers `previous` (`spool_id`, `name`, `remaining_weight`, `tags_left`, `slot`) when the tag was taken from another spool |
| GET | `/api/spare` | Empty spool without a matching one (Klipper module `kobra_spare`): `available`, `enabled`, `auto_after` (minutes, 0 = keep waiting), `auto_order`, `waiting` (`tool`, `slot`, `material`, `color`, `spool` — the Spoolman spool: `spool_id`, `name`, `color`, `material`, `remaining_weight` — or `null`), `candidates` (ready slots like `waiting` plus `same_material`, `same_color`, `sticks`), `auto_in` (seconds until it chooses by itself), `busy` (change running), `map` (empty tool → replacement for this print), `last` (`from`, `to`, `auto`, `error`), `error` (failed change). Also `spare` in `/api/app/state`; while it waits a red message `spare` |
| POST | `/api/spare` | *(paired)* `{"tool": 1}` — continue the waiting print with that slot (0-based tool; the empty tool itself = refilled): `KOBRA_SPARE T=1` in the background (unload, load, purge, resume). 409 nothing waiting or already changing, 404 slot not ready, 503 without the module. Settings: switches `spare`, `spare_auto` |
| POST | `/api/nozzle/pid` | *(paired)* `{"temp": 250}` (optional) — measure the PID of the hotend in use (`KOBRA_NOZZLE_PID`, a few minutes, in the background; the result arrives through the status). 409 during a print, while measuring or with hotends off |

## Camera and print preview

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/camera` | camera state: `mode` (`snapshots`, `stream`, `idle`), `source`, `viewers`, `fps` (measured), `target_fps`, `throttled` (always `false` since 3.0), last image time, error |
| GET | `/api/camera/stream.mjpg` | *(paired or camera key)* live MJPEG restream. Optional `?fps=5` caps the rate for this viewer |
| GET | `/api/camera/frame.jpg?after=<n>` | *(paired or camera key)* the next image newer than frame number `n` (answer header `X-Frame`); waits up to 10 s. The live view where an MJPEG stream does not get through (HA ingress): ask again with the last `X-Frame`. Keeps the camera running like a stream viewer |
| GET | `/api/camera/snapshot.jpg` | *(paired or camera key)* the current camera image, taken from the running stream if there is one |
| GET | `/api/camera/link` | *(paired)* `{"key": "…"}` — the camera key for links |
| POST | `/api/camera/link` | *(paired)* create a new camera key; old camera links stop working |

**One source at the printer, adapted to its CPU.** While someone watches (and 20 s after the last
viewer) the bridge fetches single snapshots one after another and hands every frame to all viewers.
Where the printer's own CPU is known, the rate starts at 2 fps and follows it (mean over 10 s) — under Rinkhals
Moonraker pushes it about once a second (`notify_proc_stat_update`, no extra request), beside Klipper on a Pi the
bridge reads the printer's own Moonraker (`/machine/proc_stats` every 3 s, `PRINTER_CPU_URL`): below `CAMERA_CPU_LOW` +1 fps every 5 s up
to `CAMERA_FPS_MAX`, above `CAMERA_CPU_HIGH` −1 fps every 5 s down to `CAMERA_FPS_MIN`. With
`CAMERA_STREAM=true` the bridge holds the printer's MJPEG stream instead (one connection, falls back
to snapshots if the printer has none; switching ends the running reader at once). Wherever the printer CPU is known
the stream setting is ignored (`/api/camera` → `stream_ignored: true`), and `printer_cpu` (also in `/api/app/state` →
`printer.printer_cpu`, MQTT state `printer.printer_cpu`) is the printer's CPU in % (null where unknown).

**Camera key.** Mainsail and an `<img>` tag cannot send an `Authorization` header, so camera URLs
also accept `?key=<camera key>`. The key only shows camera images; it is stored in `camera.json`
in the data folder and can be replaced by any paired device.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/print/info` | preview of the running print: `status` (`loading`, `ready`, `too_big`, `error`, `idle`), `layer`/`layers`, `thumbnail`, `done` (printed segments of the 3D data), `geometry` (key of the current 3D data, `null` = none), `colours` (per tool, lightened for dark backgrounds), `filament_colours` (per tool, unchanged — used by the 3D view), `uses` (slots the file uses: `slot`, `spool_id`, `name`, `material`, `color`, `total_mm`/`total_g` for the whole file and `rest_mm`/`rest_g` still to print, purge included, `spool_g` left on the spool in Spoolman; also in `/api/app/state`) |
| GET | `/api/print/geometry.bin` | toolpaths for the 3D view, binary (gzip): header `KSG1`, version, segment count, layers, step, bed size, max. Z, layer heights, then per segment `x0 y0 x1 y1 z layer` (uint16), the tool (uint8) and — from version 2 — the strand width in 1/100 mm (uint8, from extrusion, length and layer height). Above `GEOMETRY_MAX_SEGMENTS`, connected pieces of a line are merged with the smallest deviation that fits (0.02–0.2 mm); only beyond that are segments left out. The step field is always 1 |
| GET | `/api/print/preview.png` | the print file drawn by the bridge in the ACE colours; printed part solid, the rest as a shadow, nozzle marked; refreshed at most every `RENDER_INTERVAL_S` |
| GET | `/api/print/thumbnail.png` | the thumbnail the slicer embedded in the file |

The bridge downloads the running file once at print start through Moonraker (throttled) and
renders it itself; progress comes from `virtual_sdcard.file_position`. The web UI draws the toolpaths
with WebGL2; `/viewer` is the same 3D view as a page of its own (used by the app's WebView; `?q=auto`, `volume`,
`lines` or `image` fixes the rendering).

## AI print-failure detection

See [vision.md](vision.md). Off when `VISION_URL` is empty.

| Method | Path | Meaning |
|---|---|---|
| GET | `/api/vision` | state: `enabled`, `level` (`ok`, `warn`, `fail`), `score` (0–1), `muted`, `detections` of the last picture (`[label, confidence, [x-centre, y-centre, width, height]]`, relative 0–1) with `size`, open `event`, `error`, `health` of the service, `prediction`, `history` (`[time, p, score]`), last `events` with `verdict`, `dataset` (prints, pictures, MB) |
| POST | `/api/vision/settings` | *(paired)* change settings — only the fields sent: `enabled`, `sensitivity` (0.3–3), `action` (`warn`/`pause`), `heater_off`, `notify` (`warn`/`fail`), `interval_s` (2–60), `safe_s` (0–900), `zones` (`[{x, y, w, h}]` relative, ≤ 10), `quiet` (`{enabled, start, end, mode: fail_only\|pause}`), `dataset_gb` (0–100), `save_every_s` (10–600). 400 with a German message on invalid values |
| POST | `/api/vision/mute` | *(paired)* `{"on": true}` — do not watch the running print (until the next one) |
| POST | `/api/vision/test` | *(paired)* check the current camera picture now, or a JPEG sent as body (`Content-Type: image/jpeg`); does not change the judgement → `detections`, `ignored`, `p`, `verdict` |
| POST | `/api/vision/baseline/reset` | *(paired)* forget the baseline |
| GET | `/api/vision/event/{id}.jpg` | *(paired, like the camera)* picture of an event |
| POST | `/api/vision/feedback` | *(paired)* `{"id": <event>, "verdict": "false_alarm" \| "confirmed" \| null}` — a false alarm silences the AI for the rest of the print; labels the picture (`ok` / `spaghetti`) |
| GET | `/api/vision/jobs` | collected prints (pictures, alarms, labels, MB, cover) and `stats` |
| GET | `/api/vision/jobs/{job}` | pictures of one print: `?filter=all\|event\|suspect\|startend\|labelled\|open&offset=0&limit=120` → `frames` (with `kind`, `p`, boxes, `label`), `total` |
| GET | `/api/vision/jobs/{job}/{frame}` | *(paired or camera key)* one picture |
| POST | `/api/vision/label` | *(paired)* `{"job", "frame", "label": ok\|spaghetti\|detached\|tower\|plate_not_empty\|plate_empty\|null}` |
| DELETE | `/api/vision/jobs/{job}` / `/api/vision/jobs/{job}/{frame}` | *(paired)* delete a print (not the running one) or one picture |
| GET | `/api/vision/export.zip` | *(paired or camera key)* the collection as ZIP, `?job=` for one print (streamed, pictures uncompressed) |

`/api/app/state` carries the short form as `vision` (`enabled`, `configured`, `level`, `score`, `muted`
(boolean), `muted_reason` (`false_alarm`, `manual`), `detections`, `ignored`, `zones`, `size`, `event`). Messages: `ai-warn`, `ai-fail` (red), `ai-down` (service unreachable
during a print, yellow); status line `ai`.

## Print control

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/print/pause` | *(paired)* pause (Moonraker `printer.print.pause` → `PAUSE`) |
| POST | `/api/print/resume` | *(paired)* resume |
| POST | `/api/print/cancel` | *(paired)* `{"confirm": true}` required, otherwise **409** |
| POST | `/api/print/emergency_stop` | *(paired)* `{"confirm": true}` required — afterwards Klipper is in shutdown until `firmware_restart` |
| POST | `/api/print/firmware_restart` | *(paired)* `{"confirm": true}` required — `FIRMWARE_RESTART`, only when no print is running (standby, complete, cancelled, error, shutdown); the UIs offer it when Moonraker is connected but Klipper is not ready. Refused (**409**) on Rinkhals — the stock firmware does not allow it; `printer.can_restart` in `/api/app/state` says whether it is possible |
| POST | `/api/print/tune` | *(paired)* any of `{"speed": 120, "flow": 98, "fans": {"part": 60, "box": 30, "filter": 0}, "nozzle": 240, "bed": 70}` — percent / °C; nozzle above 260 °C needs `confirm: true` |

**Slow firmware:** `pause`, `resume` and `cancel` wait at most 8 s for the printer. Under Rinkhals resuming heats the
nozzle back up from 140 °C first (~50 s) and cancelling unloads (~45 s); then the answer is **202**
`{"ok": true, "pending": true}` — sent, the printer is still carrying it out — and `/api/app/state` →
`printer.pending_action` (`"pause"`, `"resume"`, `"cancel"`) stays set until the printer's state shows it is done (at
most 3 min). Web and app show *Resuming …* instead of the buttons. A fast answer is **200** `{"ok": true,
"pending": false}`.

`tune` sends `M220`, `M221`, `M106` (part fan), `SET_FAN_SPEED FAN=box_fan|air_filter_fan SPEED=0..1`,
`M104`, `M140` — all checked on a Kobra S1. Limits: speed 10–300 %, flow 50–150 %, fans 0–100 %,
nozzle 0–300 °C, bed 0–110 °C. Every action shows in the console with the device that sent it.

## Console and logs

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/console?after=<id>` | console lines newer than `id`: `{id, time, kind (command/response/error), text, source}`, plus `printing` |
| GET | `/api/console/commands` | commands with description (Moonraker `printer/gcode/help`, cached 10 min) for completion |
| POST | `/api/console` | *(paired)* `{"script": "M115", "confirm": false}` — sends G-code; risky commands and moves while printing return **409** `{"error": reason, "confirm": true}` until sent again with `confirm: true` |
| GET | `/api/logs?after=<id>&level=INFO` | last 2000 lines of the bridge log |
| GET | `/api/logs.txt` | the same as a download |
| GET | `/api/diagnostics` | *(paired)* diagnostics for a bug report as Markdown: versions, setup, connections, slots, settings, warnings, last log lines – without host names, IP addresses, e-mail addresses and keys (secrets only as `set`/`not set`) |
| GET | `/api/logs/printer` | log files Moonraker offers (`moonraker.log`, …) |
| GET | `/api/logs/printer/{name}?kb=200` | the **end** of such a file (HTTP range request, 4–1024 KB) — they are many MB |

The console holds the last 500 lines: printer responses (`notify_gcode_response` on the bridge's
existing connection, no extra client), and every command sent through the bridge with its source
(device name, *Dryer*, *ACE card*, *Slot assignment*). On connect it is seeded once from
`server.gcode_store`. Commands sent by other clients (Mainsail) show up only through their responses.

Confirmation is required for: `M112`, `EMERGENCY_STOP`, `FIRMWARE_RESTART`, `RESTART`, `SAVE_CONFIG`,
`CANCEL_PRINT`, `SDCARD_RESET_FILE`, `PID_CALIBRATE`, `SET_KINEMATIC_POSITION`, `FORCE_MOVE`, a nozzle
target above 260 °C, and — while printing — moves and calibrations (`G0`–`G3`, `G28`, `G29`, `G92`,
`M84`, `LEVIQ2…`, `PROBE…`, `BED_MESH_CALIBRATE`, …).

## Pairing devices

The bridge issues the keys itself. Each device (app, browser, Orca plugin) gets its own
key; the bridge stores only its SHA-256 (`devices.json` in the data folder).

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/auth/status` | `setup_required`, number of devices, the calling device (by its key) |
| POST | `/api/auth/pair` | `{"code", "name", "kind": "app"\|"web"\|"plugin"}` → `{"token", "device"}` |
| POST | `/api/auth/code` | *(paired)* new 6-digit pairing code, valid 5 minutes, single use |
| GET | `/api/auth/devices` | *(paired)* paired devices (`me` marks the caller) |
| DELETE | `/api/auth/devices/{id}` | *(paired)* remove a device |

- **First device:** while nothing is paired, the bridge logs a setup code at start
  (`No device paired yet. Setup code: …`) — Portainer → container → Logs.
- A set `APP_TOKEN` keeps working as a key and as a pairing code (transition).
- Wrong codes are throttled (5 attempts, then 60 s).
- QR code content for the app: `kobraspoolman://pair?b=<bridge-url>&c=<code>`.

## App and web UI

For the [Android app](android-app.md) and the web UI. Reading is open like the rest of the API; every writing call
needs `Authorization: Bearer <device key>` from [pairing](#pairing-devices) (401 unknown key,
403 nothing paired yet). Errors: `{"error": "…"}` with 400 (invalid input), 404, 409 (conflict),
429 (too many wrong codes), 502 (Spoolman).

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/app/state` | printer status (with `platform`: `klipper` or `rinkhals`, and `can_restart`), slots (with `tag_nr`, `nfc_uids` — up to two, one per spool side — and `nfc_uid` = the first), shelf spools, dryer, `usage` (`live`, `open`), `can_write`, `notices`, `last_control` (`action`, `source`, `at` in Unix seconds — last pause/resume/cancel/emergency stop sent through the bridge, `null` before the first), `vision` (AI, see above) |
| GET | `/api/app/catalog` | vendors, templates (with their values), filaments, extra-field definitions with Orca keys, Orca base profiles |
| GET | `/api/app/spools?q=` | all active spools, optional text filter |
| GET | `/api/app/spool/{id}` | one spool, its filament, the last prints that used it |
| POST | `/api/app/vendor` | `{"name", "empty_spool_weight"?}` |
| POST | `/api/app/filament` | create a filament: native fields + `extra`; only the fields sent are stored |
| POST | `/api/app/filament/{id}/copy` | new colour of a product line: `{"name", "color_hex", …}` override the copy |
| PATCH | `/api/app/filament/{id}` | change fields; `null` clears one (back to template / Orca base profile) |
| POST | `/api/app/label` | `{"lines": [...], "barcodes": [...]}` read from a label photo → proposal: `match` (existing filament) or `vendor`, `vendor_id`, `name`, `color_hex`, `filament` (body for `POST /api/app/filament`), `barcode`, `copied_from`. Writes nothing |
| POST | `/api/app/spool` | `{"filament_id", "initial_weight"?, "spool_weight"?, "price"?, "lot_nr"?, "comment"?, "slot"?}` |
| PATCH | `/api/app/spool/{id}` | `remaining_weight`, `initial_weight`, `spool_weight`, `price`, `lot_nr`, `comment`, `location` (shelf only — slots go through the assignment) |
| POST | `/api/app/spool/{id}/location` | `{"slot": 1–4}` or `{"slot": null}` (shelf) |
| POST | `/api/app/spool/{id}/archive` | empty spool: out of its slot, archived |
| POST | `/api/app/tag/issue` | `{"spool_id"}` → tag number (reserved at the spool) and the tag content to write |
| POST | `/api/app/tag/link` | `{"spool_id", "uid", "force"?, "reset"?}` → links a tag's UID (also original Anycubic tags). `reset` (default `true`) replaces all IDs; `false` adds a second one (other spool side), at most two |
| GET | `/api/app/tag/{uid}` | spool for a scanned tag |
| POST | `/api/orca/bases` | *(paired)* the Orca plugin reports its filament base profile names |

`GET /api/app/state` → `printer`:

```json
{"state": "printing", "file": "test-A-100.gcode", "progress": 0.42, "print_duration_s": 1260, "eta_s": 1740,
 "message": null, "active_slot": 1, "mmu_action": null, "changing_filament": false,
 "layer": 29, "layers": 65, "phase": "Druckt · Schicht 29/65", "phase_key": "printing",
 "nozzle": {"temp": 239.6, "target": 240, "power": 0.45}, "bed": {"temp": 75, "target": 75, "power": 0.22},
 "fans": [{"key": "part", "name": "Bauteil", "speed": 0.6, "rpm": 5400},
          {"key": "box", "name": "Enclosure", "speed": 0.3}, {"key": "filter", "name": "Air filter", "speed": 0}],
 "speed_factor": 1.0, "flow_factor": 1.0, "speed_mode": null,
 "moonraker_connected": true, "klippy_ready": true}
```

`notices` holds what the overview shows under *Messages*:

```json
{"messages": [{"level": "warn", "key": "reach2",
               "text": "Slot 2 is probably not enough for this print: needs ~38 g more, 21 g on the spool"}],
 "status": [{"key": "printer", "label": "Drucker", "state": "ok", "detail": "Moonraker verbunden"},
            {"key": "app", "label": "Handy-App", "state": "ok", "detail": "Galaxy S26 Ultra", "seen": 1790875147}],
 "reach": [{"slot": 2, "spool_id": 2, "need_mm": 12400, "need_g": 38.0, "have_g": 21.0, "enough": false}]}
```

`level`: `error`, `warn`, `info` (sorted in this order); `state`: `ok`, `warn`, `bad`, `off`. `reach`
compares, per slot of the running print, what is still needed (the print file from the current
position plus the purge of the colour changes still to come) with the spool's remaining weight.

Temperatures, fans, speed and flow come from the bridge's single Moonraker subscription, limited to
the fields shown (`extruder`/`heater_bed`: temperature, target, power; `fan`; `fan_generic box_fan`
and `air_filter_fan`; `gcode_move`: speed and extrude factor, speed mode). Nothing that changes with
every move (position, live velocity) is subscribed. Missing objects are left out (`null` / empty).

`state` is Moonraker's `print_stats.state` (`standby`, `printing`, `paused`, `complete`, `cancelled`,
`error`) or `offline` when Moonraker is not reachable or Klipper is not ready (`moonraker_connected`,
`klippy_ready` tell which). `changing_filament` is true while ACEPRO changes tools (`ace.target_index` set);
`mmu_action` then reads `Wechsel auf Slot N`.

`phase` (since 3.9.0) says what the printer is doing right now, `phase_key` which step it is (`null` = only the state
applies, e.g. paused or finished): `heat_bed`, `soak`, `wipe`, `cool`, `home_z`, `mesh`, `heat_nozzle`, `change`,
`purge`, `pa`, `prime`, `resume`, `printing`. Texts are German (*Heat soak 5/15 min*, *Change to slot 2 · loading*,
*Printing · layer 29/65*). Sources: Klipper module `kobra_phase` (start sequence, heat soak, tool change, resume),
`kobra_pa.measuring`, `ace.target_index`, ACEPRO console messages for the step of a tool change, `print_stats.info`.
Outside a print only `change`, `pa` and `resume` are shown. The MQTT topic `printer` carries `phase` as well.

`usb` (since 3.11.0) is the USB tunnel watchdog as in `GET /api/usb` — `null` when no watchdog reports.

`POST /api/app/filament` (only what the user set; density/diameter default to the template):

```json
{"name": "PETG 2.0 Mint green", "vendor_id": 2, "material": "PETG", "color_hex": "3FA46A",
 "settings_extruder_temp": 250, "weight": 1000, "spool_weight": 160,
 "extra": {"flow_ratio": 0.95, "vorlage": "Vorlage PETG"}}
```

`POST /api/app/tag/issue` → `tag` (the app encodes it in the ACE page layout):

```json
{"tag_nr": 48213, "sku": "AHPEBK-48213", "brand": "Sunlu", "material": "PETG", "color": "685BC7",
 "nozzle_min": 250, "nozzle_max": 255, "bed_min": 75, "bed_max": 80,
 "diameter_mm": 1.75, "weight_g": 1000.0, "length_m": 327.5}
```

Temperatures span the print and first-layer values (filament, else template). The SKU format is
provisional until the tag test shows what the ACE accepts (`TAG_SKU_PREFIX`, `TAG_NR_MIN`/`MAX`).

## App update

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/app/update` | `{"available": true, "version": "1.0.0", "code": 10000, "size": 5380875, "changes": […], "url": "/api/app/update/apk"}` — the app APK built into this image (`{"available": false}` for images without one, e.g. `edge`) |
| GET | `/api/app/update/apk` | the signed APK |
| GET | `/api/app/remote` | *(paired)* `{"ha_ingress": "/api/hassio_ingress/<token>" or null, "addon": true}` — the way through Home Assistant for the app away from home: the add-on's ingress path (asked from the Supervisor at start, or remembered from the first request through the ingress proxy) |

## Telemetry

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/telemetry` | recorded prints (raw data) with a short summary |
| GET | `/api/telemetry/{file}` | raw JSONL of one print (all subscribed changes, plus console lines `type: console` without temperature reports) |
| GET | `/api/telemetry/{file}/log` | readable print log of that recording (text): console messages and state changes |
