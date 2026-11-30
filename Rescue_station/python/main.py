import random

from arduino.app_bricks.web_ui import WebUI
from arduino.app_utils import App, Bridge

# Each preset: (description shown in the UI, storm chance 0..1, codes most likely here)
PRESETS = {
    "day": ("temperature 41 C, strong sun, storm approaching", 0.15, ["water", "danger"]),
    "night": ("temperature -15 C, night, snowing, no signs of water", 0.25, ["sos", "injured"]),
}
conditions, storm, likely = PRESETS["day"]

# Known Morse codes -> code name
CODES = {
    "...": "sos",
    ".-": "water",
    "-.": "injured",
    "--": "danger",
    ".--": "alive",
}
MESSAGES = {
    "sos": "SOS - emergency, we need rescue",
    "water": "We need water",
    "injured": "Someone is injured",
    "danger": "Danger, stay away",
    "alive": "We are alive, send help",
}

# What the rescue station answers for each decoded code
REPORTS = {
    "sos": "Distress call received. Rescue Ship 01 has been dispatched to your last known position. Stay where you are.",
    "water": "Water request received. Delivery Robot 02 has been dispatched. Prepare for arrival in approximately 30 minutes.",
    "injured": "Medical emergency received. Medical Drone 03 has been dispatched. Stay calm and do not move.",
    "danger": "Danger warning received. Rescue team is rerouting. Keep away from the danger zone.",
    "alive": "Survivors confirmed. Your position has been logged. Help is on the way.",
}
INTERFERENCE_TEXT = (
    "Atmospheric interference detected.\n"
    "A magnetic storm has corrupted part of your transmission. "
    "Please repeat your request."
)
UNRECOGNIZED_TEXT = (
    "Signal not recognized.\n"
    "Please repeat your request."
)
FAILED_TEXT = (
    "Connection to rescue station lost.\n"
    "Communication unavailable. Attempt retransmission."
)

# Sounds played by the Modulino buzzer (see sketch.ino)
SOUND_SUCCESS, SOUND_INTERFERENCE, SOUND_FAILED = 1, 2, 3

ui = WebUI()

sequence = []
history = []  # list of decoded code names, e.g. ["water", "unknown"]
transmission = 0


def disturb(code):
    """Simulate the storm: sometimes a signal is lost, sometimes it is swapped."""
    result = ""
    for s in code:
        r = random.random()
        if r < storm / 2:
            continue  # signal lost
        if r < storm:
            s = "-" if s == "." else "."  # signal swapped
        result += s
    return result


def distance(a, b):
    """How many symbols must be added/removed/changed to turn a into b."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def decode(received):
    """Local decoder (no internet): closest known code, context breaks ties."""
    scored = sorted((distance(received, seq), name) for seq, name in CODES.items())
    best = scored[0][0]
    candidates = [name for d, name in scored if d == best]

    if best == 0:
        code = candidates[0]
        return {"code": code, "message": MESSAGES[code], "confidence": "high",
                "why": "Exact match with a known code."}

    if best > 1:
        return {"code": "unknown", "message": "Unknown signal", "confidence": "low",
                "why": "Too different from every known code."}

    # One symbol off: if only one code fits, take it
    if len(candidates) == 1:
        code = candidates[0]
        return {"code": code, "message": MESSAGES[code], "confidence": "medium",
                "why": "One symbol corrupted, only one code is close."}

    # Several codes fit: use the previous message, then the planet conditions
    last = history[-1] if history else None
    if last in candidates:
        code = last
        return {"code": code, "message": MESSAGES[code], "confidence": "medium",
                "why": f"Ambiguous; repeats the previous message ({code})."}
    for code in likely:
        if code in candidates:
            return {"code": code, "message": MESSAGES[code], "confidence": "medium",
                    "why": f"Ambiguous; most likely given conditions: {conditions}."}

    return {"code": "unknown", "message": "Ambiguous signal: " + " or ".join(candidates),
            "confidence": "low", "why": "Several codes match and the context does not help."}


def letters(code):
    """'.-' -> 'A B'"""
    return " ".join("A" if s == "." else "B" for s in code)


def partial_letters(sent, received):
    """Letters that arrived intact, '?' where the storm corrupted the signal."""
    out = []
    for i, s in enumerate(sent):
        ok = i < len(received) and received[i] == s
        out.append(("A" if s == "." else "B") if ok else "?")
    return " ".join(out)


def play_sound(kind):
    """Ask the sketch to play a sound on the Modulino buzzer."""
    try:
        Bridge.notify("sound", kind)
    except Exception:
        try:
            Bridge.call("sound", kind)
        except Exception as e:
            print("Sound error:", e)


def build_report(sent, received, data):
    """Decide TRANSMISSION status, text and sound. Edit the rules here."""
    code = data.get("code", "unknown")
    confidence = data.get("confidence", "low")

    if code in REPORTS and confidence in ("high", "medium"):
        return "success", letters(received), REPORTS[code], SOUND_SUCCESS

    # Unknown code or low confidence: ask to repeat
    if received != sent:
        return "interference", partial_letters(sent, received), INTERFERENCE_TEXT, SOUND_INTERFERENCE
    return "interference", letters(received), UNRECOGNIZED_TEXT, SOUND_INTERFERENCE


def on_symbol(s):
    sequence.append(s)
    ui.send_message("sequence", {"sequence": "".join(sequence)})


def on_send():
    global transmission
    sent = "".join(sequence)
    sequence.clear()
    ui.send_message("sequence", {"sequence": ""})
    if not sent:
        return

    transmission += 1
    tx = f"{transmission:03d}"
    received = disturb(sent)

    base = {"sent": sent, "received": received, "conditions": conditions, "transmission": tx}

    # Everything was lost in the storm: connection lost
    if not received:
        ui.send_message(
            "decoded",
            {**base, "status": "failed", "signal": "", "report": FAILED_TEXT,
             "message": "No signal", "confidence": "low", "why": "All signals lost in the storm"},
        )
        history.append("none")
        play_sound(SOUND_FAILED)
        return

    data = decode(received)
    status, signal, report, sound = build_report(sent, received, data)

    history.append(data["code"])
    ui.send_message(
        "decoded",
        {**base, **data, "status": status, "signal": signal, "report": report},
    )
    play_sound(sound)


def on_press(sid, data):
    """Same as the physical buttons, from the on-screen buttons."""
    key = data.get("key")
    if key == "A":
        on_symbol(".")
    elif key == "B":
        on_symbol("-")
    elif key == "C":
        on_send()


def on_conditions(sid, data):
    global conditions, storm, likely
    conditions, storm, likely = PRESETS.get(data.get("preset"), (conditions, storm, likely))
    # Tell the page right away, so the conditions text is never empty
    ui.send_message("conditions", {"conditions": conditions})


ui.on_message("press", on_press)
ui.on_message("conditions", on_conditions)

Bridge.provide("symbol", on_symbol)
Bridge.provide("send", on_send)

App.run()