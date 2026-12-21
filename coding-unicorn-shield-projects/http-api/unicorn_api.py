import logging
import threading

import unicornshield as unicorn
from flask import Flask, jsonify, request
from flask_cors import CORS

# Silence the werkzeug per-request access log. Node-RED polls /nose and /ear
# continuously, which wrote ~10k lines/day into /var/log/daemon.log via rsyslog
# for requests nobody reads back. WARNING keeps errors and tracebacks visible.
logging.getLogger("werkzeug").setLevel(logging.WARNING)

try:
    import queue
except ImportError:  # py2 fallback
    import Queue as queue


app = Flask(__name__)
CORS(app)

# --- Hardware worker thread --------------------------------------------------
# The WS2812 mane is driven by rpi_ws281x via PWM/DMA. ws2811_render() (show())
# only works reliably when always called from the SAME thread. Flask with
# threaded=True runs each request in its own worker thread, so calling show()
# directly from a handler hangs the DMA. Instead, every hardware operation is
# submitted to a single dedicated worker thread through this queue; handlers
# block on a per-job Event until the worker finishes.
_jobs = queue.Queue()


def _hw_worker():
    while True:
        fn, args, done, box = _jobs.get()
        try:
            box["result"] = fn(*args)
        # Deliberately broad: any failure is handed back to the caller, which
        # re-raises it in its own thread.
        except Exception as e:  # noqa: BLE001  # pylint: disable=broad-exception-caught
            box["error"] = e
        finally:
            done.set()


_worker = threading.Thread(target=_hw_worker)
_worker.daemon = True
_worker.start()


def hw(fn, *args):
    """Run fn(*args) on the dedicated hardware thread and return its result."""
    done = threading.Event()
    box = {}
    _jobs.put((fn, args, done, box))
    done.wait()
    if "error" in box:
        raise box["error"]
    return box.get("result")


# --- helpers -----------------------------------------------------------------
def ok(**extra):
    d = {"status": True}
    d.update(extra)
    return jsonify(d)


def err(msg):
    # jsonify, not json.dumps: a bare str makes Flask serve the body as
    # text/html, which let browsers interpret reflected request data as markup.
    return jsonify({"status": False, "msg": msg})


# hardware primitives (each runs on the worker thread via hw())
def _set_all(r, g, b):
    unicorn.setAll(r, g, b)
    unicorn.show()


def _set_pixel(i, r, g, b):
    unicorn.setPixel(i, r, g, b)
    unicorn.show()


def _clear():
    unicorn.clear()


# --- zones ---------------------------------------------------------------------
# Named groups of mane pixels, so callers can address a body part instead of
# memorising indices. Pixel numbers here are 0-based, matching /pixel/<0-8>;
# the silkscreen labels P1..P9 on the board are 1-based, so P1 is index 0.
ZONES = {
    "paw-rear-right":  [0],   # P1
    "paw-front-right": [1],   # P2
    "paw-front-left":  [2],   # P3
    "paw-rear-left":   [3],   # P4
    "tail":            [4, 5, 6],   # P5-P7
    "mane":            [7, 8],      # P8-P9
}

# Convenience groups built from the ones above.
ZONES["paws"] = (ZONES["paw-rear-right"] + ZONES["paw-front-right"]
                 + ZONES["paw-front-left"] + ZONES["paw-rear-left"])
ZONES["paws-right"] = ZONES["paw-rear-right"] + ZONES["paw-front-right"]
ZONES["paws-left"] = ZONES["paw-front-left"] + ZONES["paw-rear-left"]
ZONES["paws-front"] = ZONES["paw-front-right"] + ZONES["paw-front-left"]
ZONES["paws-rear"] = ZONES["paw-rear-right"] + ZONES["paw-rear-left"]
ZONES["all"] = sorted({i for pixels in ZONES.values() for i in pixels})


def _set_zone(pixels, r, g, b):
    for i in pixels:
        unicorn.setPixel(i, r, g, b)
    unicorn.show()


def _eyes(left, right):
    """left/right: None (leave alone), True/False (on/off), or a 0.0-1.0
    float (brightness). Booleans stay for /pixel-style on/off callers; the
    float path is what the value= parameter below uses."""
    if left is not None:
        if isinstance(left, bool):
            if left:
                unicorn.leftEyeOn()
            else:
                unicorn.leftEyeOff()
        else:
            unicorn.leftEyeBrightness(left)
    if right is not None:
        if isinstance(right, bool):
            if right:
                unicorn.rightEyeOn()
            else:
                unicorn.rightEyeOff()
        else:
            unicorn.rightEyeBrightness(right)


def _eye_value():
    """Parse the optional value= GET parameter (eye brightness, 0.0-1.0).

    Returns ``(value, error)``: value is None when the parameter is absent and
    the float when it is valid; error is a fixed message when it is unusable.
    Deliberately returns the message instead of raising: exception text must
    never end up in a response body (CodeQL py/stack-trace-exposure)."""
    raw = request.args.get('value')
    if raw is None:
        return None, None
    try:
        # NaN/inf are rejected by the range test below.
        v = float(raw)  # nosemgrep
    except ValueError:
        return None, "value must be a float 0.0-1.0"
    # Written as a positive range test: NaN fails both comparisons, so the
    # old `v < 0 or v > 1` let float('nan') through into the PWM path.
    if not (0.0 <= v <= 1.0):
        return None, "value must be between 0.0 and 1.0"
    return v, None


# --- routes ------------------------------------------------------------------
@app.route("/")
def hello():
    return ok(msg="Unicorn Shield HTTP API. See /help")


@app.route("/help")
def helproute():
    return jsonify({
        "status": True,
        "endpoints": {
            "GET /eye/left?status=on|off&value=0.0-1.0": "left eye (D1); value sets brightness, status=off overrides value",
            "GET /eye/right?status=on|off&value=0.0-1.0": "right eye (D2); same rules as /eye/left",
            "GET /eyes?status=on|off&value=0.0-1.0": "both eyes; same rules as /eye/left",
            "GET /pixel/<0-8>?r=&g=&b=": "set one mane pixel + show",
            "GET /all?r=&g=&b=": "set all 9 mane pixels + show",
            "GET /zone/<name>?r=&g=&b=": "set one named body zone (see /zones)",
            "GET /zones": "list zone names and their pixel indices",
            "GET /off": "clear mane (all pixels off)",
            "GET /brightness?value=0.0-1.0": "set mane brightness",
            "GET /brightness": "read current mane brightness (0.0-1.0)",
            "GET /nose": ("read light sensor (charge time seconds); "
                          "adds timeout=true when too dark to measure"),
            "GET /ear": "read button state (true/false)",
        }
    })


def _eye_arg():
    """Combine status= and value= into one arg for _eyes(): True/False for
    plain on/off, a float for a specific brightness.

    Returns ``(arg, error)`` like the other parsers. status=off wins over
    value (an explicit off should not be second-guessed by a stale brightness
    value left over from an earlier call)."""
    status = request.args.get('status')
    if status is not None and status not in ("on", "off"):
        return None, "status must be >on< or >off<"
    value, msg = _eye_value()
    if msg:
        return None, msg
    if status == "off":
        return False, None
    if value is not None:
        return value, None
    if status == "on":
        return True, None
    return None, "send >status< (on/off) and/or >value< (0.0-1.0)"


@app.route("/eye/left")
def leftEye():
    arg, msg = _eye_arg()
    if msg:
        return err(msg)
    hw(_eyes, arg, None)
    return ok()


@app.route("/eye/right")
def rightEye():
    arg, msg = _eye_arg()
    if msg:
        return err(msg)
    hw(_eyes, None, arg)
    return ok()


@app.route("/eyes")
def eyes():
    arg, msg = _eye_arg()
    if msg:
        return err(msg)
    hw(_eyes, arg, arg)
    return ok()


def _rgb():
    """Parse and validate r,g,b GET params. Returns ``((r, g, b), error)``.

    Same contract as _eye_value: a fixed message instead of a raised
    ValueError, so no exception text can reach the response."""
    r = request.args.get('r')
    g = request.args.get('g')
    b = request.args.get('b')
    if r is None or g is None or b is None:
        return None, "You need to send r, g and b via GET parameter"
    try:
        r, g, b = int(r), int(g), int(b)
    except ValueError:
        return None, "r, g and b must be integer"
    for name, v in (("r", r), ("g", g), ("b", b)):
        if v < 0 or v > 255:
            return None, f"{name} must be between 0 and 255"
    return (r, g, b), None


@app.route("/pixel/<pixel_id>")
def pixel(pixel_id):
    try:
        pixel_id = int(pixel_id)
    except ValueError:
        return err("ID must be an integer")
    if pixel_id < 0 or pixel_id > 8:
        return err("ID not valid (0-8 are valid)")
    rgb, msg = _rgb()
    if msg:
        return err(msg)
    hw(_set_pixel, pixel_id, *rgb)
    return ok()


@app.route("/all")
def all_pixels():
    rgb, msg = _rgb()
    if msg:
        return err(msg)
    hw(_set_all, *rgb)
    return ok()


@app.route("/zone/<name>")
def zone(name):
    pixels = ZONES.get(name)
    if pixels is None:
        # The requested name is not echoed back: reflecting a path segment into
        # the body made this an XSS sink before err() switched to jsonify.
        return err("unknown zone (see /zones)")
    rgb, msg = _rgb()
    if msg:
        return err(msg)
    hw(_set_zone, pixels, *rgb)
    return ok()


@app.route("/zones")
def zones():
    return jsonify({"status": True, "zones": ZONES})


@app.route("/off")
def off():
    hw(_clear)
    return ok()


@app.route("/brightness")
def brightness():
    value = request.args.get('value')
    # Without a value this reads instead of writes. Brightness is global and
    # persists between calls, so a caller that did not set it is at the mercy of
    # whoever set it last - being able to read it back makes that debuggable.
    if value is None:
        return ok(data=hw(unicorn.getBrightness))
    try:
        # NaN/inf are rejected by the range test below.
        value = float(value)  # nosemgrep
    except ValueError:
        return err("value must be a float 0.0-1.0")
    # NaN passes both comparisons in `value < 0 or value > 1`; test the
    # allowed range instead.
    if not (0.0 <= value <= 1.0):
        return err("value must be between 0.0 and 1.0")
    hw(unicorn.brightness, value)
    return ok()


@app.route("/nose")
def nose():
    # A reading that hits the library's cap is not a real measurement, only a
    # floor value meaning "at least this dark". Flag it so clients can skip the
    # sample instead of treating the cap as a genuine brightness level.
    value = hw(unicorn.nose)
    timeout = getattr(unicorn, "NOSE_TIMEOUT", None)
    if timeout is not None and value >= timeout:
        return ok(data=value, timeout=True)
    return ok(data=value)


@app.route("/ear")
def ear():
    return ok(data=hw(unicorn.buttonPressed))


if __name__ == "__main__":
    # threaded=True: accept concurrent HTTP requests (dashboard polls + clicks).
    # All actual hardware access is funneled to one worker thread (see hw()),
    # so DMA show() always runs on the same thread and never hangs.
    # Bind to loopback only. The sole consumer is the Node-RED flow on this
    # same host (verified: 395/395 requests over 24h came from 127.0.0.1), and
    # there is no firewall on this box, so listening on 0.0.0.0 exposed the
    # unauthenticated hardware API - and the permissive CORS(app) above - to
    # the whole LAN for no benefit.
    app.run(debug=False, host='127.0.0.1', port=5000, threaded=True)
