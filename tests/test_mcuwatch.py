"""Connection watch (mcuwatch.py): retransmissions per MCU, plain-word shutdown reason, switch, status messages."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

from conftest import FakeMoonraker

from acebridge.mcuwatch import POLL_S, WINDOW_S, McuWatch, explain
from acebridge.status import messages

LOST_HEAD = ("Lost communication with MCU 'nozzle_mcu'\nOnce the underlying issue is corrected, use the\n"
             "\"FIRMWARE_RESTART\" command to reset the firmware, reload the\nconfig, and restart the host software.")


class Moon(FakeMoonraker):
    def __init__(self):
        super().__init__()
        self.objects = ["toolhead", "mcu", "mcu nozzle_mcu", "extruder"]
        self.stats = {"mcu": [0, 0], "mcu nozzle_mcu": [0, 0]}
        self.info = {"state": "ready", "state_message": "Printer is ready"}
        self.lists = 0

    async def get_json(self, path, timeout=10):
        if path == "/printer/objects/list":
            self.lists += 1
            return {"objects": list(self.objects)}
        if path == "/printer/info":
            return dict(self.info)
        raise AssertionError(path)

    async def query(self, objects, timeout=5):
        assert all(fields == ["last_stats"] for fields in objects.values())
        return {o: {"last_stats": {"bytes_retransmit": self.stats[o][0], "bytes_invalid": self.stats[o][1]}}
                for o in objects if o in self.stats}


class Clock:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def _env(enabled=True):
    moon, clock = Moon(), Clock()
    w = McuWatch(SimpleNamespace(mcu_watch=enabled), moon, clock=clock)
    return w, moon, clock


def _step(w, clock, s=POLL_S):
    asyncio.run(w.tick())
    clock.t += s


def _bridge(moon, w):
    return SimpleNamespace(moon=moon, mcu_watch=w, safety_warnings=lambda: [],
                           slots=SimpleNamespace(warnings=[], slots_view=lambda: [], unknown_tags={}, tag_events=[]),
                           usage=SimpleNamespace(open=[], history=[]), cfg=SimpleNamespace(),
                           sm=SimpleNamespace(connected=True), camera=SimpleNamespace(state=lambda: {}),
                           dryer=SimpleNamespace(state=lambda: {}))


def test_first_value_is_only_the_baseline():
    w, moon, clock = _env()
    moon.stats["mcu nozzle_mcu"] = [5000, 0]        # counters from before the bridge started
    _step(w, clock)
    assert w.view()["mcus"] == ["mcu", "nozzle_mcu"] and w.counts() == {} and w.warnings() == []
    assert w.view()["totals"]["nozzle_mcu"] == {"retransmit": 5000, "invalid": 0}
    _step(w, clock)
    assert moon.lists == 1                          # the object list is read once per Klipper start


def test_three_rises_in_the_window_warn():
    w, moon, clock = _env()
    _step(w, clock)
    for i in range(2):
        moon.stats["mcu nozzle_mcu"][0] += 30
        _step(w, clock)
    assert w.counts()["nozzle_mcu"] == {"events": 2, "retransmit": 60, "invalid": 0} and w.warnings() == []
    _step(w, clock)                                 # no rise: no event
    moon.stats["mcu nozzle_mcu"][0] += 12
    _step(w, clock)
    [(key, text)] = w.warnings()
    assert key == "mcu_nozzle_mcu" and "print head" in text and "3 retransmissions" in text and "10 min" in text
    msgs = [m for m in messages(_bridge(moon, w), [], 0.0) if m["key"] == "mcu_nozzle_mcu"]
    assert msgs and msgs[0]["level"] == "warn"


def test_one_invalid_byte_warns_at_once():
    w, moon, clock = _env()
    _step(w, clock)
    moon.stats["mcu"][1] += 1
    _step(w, clock)
    [(key, text)] = w.warnings()
    assert key == "mcu_mcu" and "main board" in text and "USB" in text


def test_events_leave_the_window():
    w, moon, clock = _env()
    _step(w, clock)
    for _ in range(3):
        moon.stats["mcu nozzle_mcu"][0] += 10
        _step(w, clock)
    assert w.warnings()
    clock.t += WINDOW_S
    _step(w, clock)
    assert w.counts() == {} and w.warnings() == []


def test_counter_reset_is_a_new_baseline():
    w, moon, clock = _env()
    moon.stats["mcu nozzle_mcu"] = [900, 4]
    _step(w, clock)
    moon.stats["mcu nozzle_mcu"] = [0, 0]           # Klipper restarted between two polls
    _step(w, clock)
    moon.stats["mcu nozzle_mcu"] = [0, 0]
    _step(w, clock)
    assert w.counts() == {}


def test_shutdown_reason_and_what_came_before():
    w, moon, clock = _env()
    _step(w, clock)
    for _ in range(2):
        moon.stats["mcu nozzle_mcu"][0] += 40
        _step(w, clock)
    moon.klippy_ready = False
    moon.info = {"state": "shutdown", "state_message": LOST_HEAD}
    _step(w, clock)
    assert "print head (nozzle_mcu) lost" in w.shutdown_message() and "toolhead cable" in w.shutdown_message()
    assert w.view()["stopped"]["kind"] == "lost" and isinstance(w.view()["stopped"]["text"], str)
    [(key, text)] = w.warnings()                    # below the warning threshold, still worth saying now
    assert key == "mcu_nozzle_mcu" and text.startswith("Before that: 2 retransmissions")
    msgs = messages(_bridge(moon, w), [], 0.0)
    klippy = next(m for m in msgs if m["key"] == "klippy")
    assert klippy["level"] == "error" and "print head" in klippy["text"]
    moon.klippy_ready = True                        # firmware restarted
    _step(w, clock)
    assert w.shutdown_message() is None and w.view()["totals"] == {"mcu": {"retransmit": 0, "invalid": 0},
                                                                    "nozzle_mcu": {"retransmit": 80, "invalid": 0}}
    assert moon.lists == 2


def test_explain_kinds():
    assert explain("ready", "Printer is ready") is None
    assert explain("startup", "Starting") is None
    assert explain("shutdown", None) is None
    main = explain("shutdown", "Lost communication with MCU 'mcu'")
    assert main["mcu"] == "mcu" and "main board" in main["text"] and "USB" in main["text"]
    other = explain("error", "Lost communication with MCU 'rpi'")
    assert other["mcu"] == "rpi" and other["kind"] == "lost"
    fault = explain("shutdown", "MCU 'nozzle_mcu' shutdown: ADC out of range\nmore")
    assert fault["kind"] == "fault" and "ADC out of range" in fault["text"]
    timer = explain("shutdown", "MCU 'mcu' shutdown: Timer too close")
    assert timer["kind"] == "fault"                 # the MCU's own reason wins
    assert explain("shutdown", "Timer too close\nThis often indicates ...")["kind"] == "timer"
    gen = explain("error", "\n  Option 'foo' is not valid in section 'bar'\nmore")
    assert gen["kind"] == "other" and gen["text"].endswith("Option 'foo' is not valid in section 'bar'")


def test_switched_off_says_nothing():
    w, moon, clock = _env(enabled=False)
    moon.klippy_ready = False
    moon.info = {"state": "shutdown", "state_message": LOST_HEAD}
    _step(w, clock)
    assert w.shutdown_message() is None and w.warnings() == []
    klippy = next(m for m in messages(_bridge(moon, w), [], 0.0) if m["key"] == "klippy")
    assert klippy["text"] == "Klipper is not ready"


def test_failed_poll_is_quiet(monkeypatch):
    w, moon, clock = _env()

    async def boom(objects, timeout=5):
        raise ConnectionError("Moonraker not ready")

    monkeypatch.setattr(moon, "query", boom)
    _step(w, clock)
    assert w.counts() == {} and w.warnings() == []


def test_polls_only_every_poll_s():
    w, moon, clock = _env()
    _step(w, clock, 0)
    moon.stats["mcu"][0] += 5
    _step(w, clock, 1)                              # too early: not read
    assert w.counts() == {}
    clock.t += POLL_S - 1
    _step(w, clock, 0)
    assert w.counts()["mcu"]["retransmit"] == 5

