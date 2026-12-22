"""Connection watch for Klipper's MCUs (main board, print head): an early warning before a lost connection stops a print.

Klipper counts per MCU what it had to send again (bytes_retransmit) and what arrived broken (bytes_invalid). On a
healthy line both barely move - over a 3.6 h print the Kobra S1's print head had none, the main board two
retransmissions. A loose toolhead plug shows up as retransmissions first, a few minutes later Klipper shuts down with
"Lost communication with MCU 'nozzle_mcu'" (2026-12-22). The bridge reads the counters every POLL_S seconds (one small
query, not subscribed - they change every second) and counts the polls in which they rose:

- WARN_EVENTS or more of them within WINDOW_S, or any broken bytes -> a yellow message "connection unstable, check the
  cable and plug" (web, app, Home Assistant). It only reports, it never pauses.
- Klipper shut down -> the bridge reads Klipper's own reason (/printer/info) and says in plain words what happened and
  what to check, plus the retransmissions just before it.

Setting "mcu_watch" (Features page, MCU_WATCH) switches both off.
"""

from __future__ import annotations

import collections
import logging
import re
import time
from typing import TYPE_CHECKING, Any, Deque, Dict, List, Optional, Tuple

from .i18n import Text, tr

if TYPE_CHECKING:
    from .config import Config
    from .moonraker import Moonraker

log = logging.getLogger("mcuwatch")

POLL_S = 10.0
WINDOW_S = 600.0            # retransmissions are counted over the last 10 minutes
WARN_EVENTS = 3             # polls with new retransmissions within WINDOW_S before it warns
HEAD, MAIN = "nozzle_mcu", "mcu"

LOST = re.compile(r"Lost communication with MCU '([^']+)'")
MCU_FAULT = re.compile(r"MCU '([^']+)' shutdown: (.+)")
TIMER = re.compile(r"Timer too close")


def _short(obj: str) -> str:
    """Klipper object name -> MCU name ("mcu" -> "mcu", "mcu nozzle_mcu" -> "nozzle_mcu")."""
    return obj[4:] if obj.startswith("mcu ") else obj


def explain(state: Optional[str], message: Optional[str]) -> Optional[Dict[str, Any]]:
    """Klipper's shutdown reason in plain words: {"mcu", "kind", "text"} or None (Klipper fine or just starting)."""
    if state not in ("shutdown", "error") or not message:
        return None
    first = next((ln.strip() for ln in message.splitlines() if ln.strip()), "")
    m = LOST.search(message)
    if m:
        mcu = m.group(1)
        if mcu == HEAD:
            text = tr("Klipper stopped: connection to the print head ({mcu}) lost – check the toolhead cable and its "
                      "plugs, then restart the firmware", mcu=mcu)
        elif mcu == MAIN:
            text = tr("Klipper stopped: connection to the main board ({mcu}) lost – check the USB connection to the "
                      "printer, then restart the firmware", mcu=mcu)
        else:
            text = tr("Klipper stopped: connection to {mcu} lost – check its cable, then restart the firmware", mcu=mcu)
        return {"mcu": mcu, "kind": "lost", "text": text}
    m = MCU_FAULT.search(message)
    if m:
        return {"mcu": m.group(1), "kind": "fault",
                "text": tr("Klipper stopped: {mcu} reported a fault: {reason}", mcu=m.group(1),
                           reason=m.group(2).strip())}
    if TIMER.search(message):
        return {"mcu": None, "kind": "timer",
                "text": tr("Klipper stopped: “Timer too close” – the Klipper computer fell behind (load, USB); restart "
                           "the firmware")}
    return {"mcu": None, "kind": "other", "text": tr("Klipper stopped: {why}", why=first)}


class McuWatch:
    def __init__(self, cfg: "Config", moon: "Moonraker", clock=time.monotonic):
        self.cfg, self.moon, self.clock = cfg, moon, clock
        self.names: Optional[List[str]] = None              # Klipper objects "mcu", "mcu nozzle_mcu", ...
        self.last: Dict[str, Tuple[int, int]] = {}          # MCU -> (bytes_retransmit, bytes_invalid) at the last poll
        self.events: Dict[str, Deque[Tuple[float, int, int]]] = {}   # MCU -> (time, +retransmit, +invalid)
        self.stopped: Optional[Dict[str, Any]] = None       # explain() of the current shutdown
        self._next = 0.0

    @property
    def enabled(self) -> bool:
        return bool(getattr(self.cfg, "mcu_watch", True))

    # ------------------------------------------------------------ polling
    async def tick(self) -> None:
        now = self.clock()
        if now < self._next:
            return
        self._next = now + POLL_S
        if not self.enabled:
            self.events.clear()
            self.stopped = None
            return
        try:
            if self.moon.klippy_ready:
                self.stopped = None
                await self._poll(now)
            else:
                self.names, self.last = None, {}            # counters start again with Klipper
                if self.moon.connected:
                    await self._read_state()
        except Exception as e:  # noqa: BLE001 - a failed poll only means no value this time
            log.debug("MCU poll failed: %s", e)
        self._prune(now)

    async def _poll(self, now: float) -> None:
        if self.names is None:
            listed = ((await self.moon.get_json("/printer/objects/list")) or {}).get("objects") or []
            self.names = [o for o in listed if o == MAIN or o.startswith("mcu ")]
        if not self.names:
            return
        status = await self.moon.query({n: ["last_stats"] for n in self.names})
        for obj in self.names:
            stats = (status.get(obj) or {}).get("last_stats") or {}
            if "bytes_retransmit" not in stats:
                continue
            mcu = _short(obj)
            cur = (int(stats.get("bytes_retransmit") or 0), int(stats.get("bytes_invalid") or 0))
            prev, self.last[mcu] = self.last.get(mcu), cur
            if prev is None or cur[0] < prev[0] or cur[1] < prev[1]:
                continue                                    # first value or Klipper restarted: new baseline
            if cur != prev:
                self.events.setdefault(mcu, collections.deque()).append((now, cur[0] - prev[0], cur[1] - prev[1]))
                log.info("MCU %s: +%d bytes retransmitted, +%d invalid", mcu, cur[0] - prev[0], cur[1] - prev[1])

    async def _read_state(self) -> None:
        info = (await self.moon.get_json("/printer/info")) or {}
        stopped = explain(info.get("state"), info.get("state_message"))
        if stopped and (self.stopped or {}).get("text") != stopped["text"]:
            log.warning("Klipper stopped (%s): %s", stopped["kind"], (info.get("state_message") or "").strip()[:200])
        self.stopped = stopped

    def _prune(self, now: float) -> None:
        for dq in self.events.values():
            while dq and now - dq[0][0] > WINDOW_S:
                dq.popleft()

    # ------------------------------------------------------------ views
    def counts(self) -> Dict[str, Dict[str, int]]:
        """Per MCU within WINDOW_S: polls with retransmissions, retransmitted and invalid bytes."""
        return {mcu: {"events": sum(1 for e in dq if e[1]), "retransmit": sum(e[1] for e in dq),
                      "invalid": sum(e[2] for e in dq)} for mcu, dq in self.events.items() if dq}

    def view(self) -> Dict[str, Any]:
        return {"enabled": self.enabled, "mcus": [_short(n) for n in self.names or []], "window_s": WINDOW_S,
                "warn_events": WARN_EVENTS, "counts": self.counts(), "totals": {m: {"retransmit": r, "invalid": i}
                                                                                 for m, (r, i) in self.last.items()},
                "stopped": {k: str(v) if isinstance(v, Text) else v for k, v in self.stopped.items()}
                if self.stopped else None}

    def shutdown_message(self) -> Optional[Text]:
        return self.stopped["text"] if self.enabled and self.stopped else None

    def _unstable(self, mcu: str, c: Dict[str, int]) -> Text:
        args = {"mcu": mcu, "n": c["events"], "min": round(WINDOW_S / 60)}
        if mcu == HEAD:
            return tr("Connection to the print head ({mcu}) unstable: {n} retransmissions in the last {min} min – "
                      "check the toolhead cable and its plugs", **args)
        if mcu == MAIN:
            return tr("Connection to the main board ({mcu}) unstable: {n} retransmissions in the last {min} min – "
                      "check the USB connection to the printer", **args)
        return tr("Connection to {mcu} unstable: {n} retransmissions in the last {min} min – check its cable", **args)

    def warnings(self) -> List[Tuple[str, Text]]:
        """(key, text) for the message list: unstable connections, and after a shutdown what came before it."""
        if not self.enabled:
            return []
        counts = self.counts()
        if self.stopped:
            mcu = self.stopped.get("mcu")
            c = counts.get(mcu) if mcu else None
            if c and c["events"]:
                return [(f"mcu_{mcu}", tr("Before that: {n} retransmissions on {mcu} in {min} min", n=c["events"],
                                          mcu=mcu, min=round(WINDOW_S / 60)))]
            return []
        return [(f"mcu_{mcu}", self._unstable(mcu, c)) for mcu, c in sorted(counts.items())
                if c["events"] >= WARN_EVENTS or c["invalid"] > 0]
