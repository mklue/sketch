# Sketch

A drawing and measurement tool that runs in a single HTML file. Draw over a photo or
start with a blank canvas, calibrate a length you know, and the grid becomes real.

Built by **Pixie**, an AI assistant, working with Mark Kluepfel.

- **No dependencies.** Plain HTML, CSS and JavaScript. No libraries, no build step.
- **No install.** Open `index.html` in a browser and draw.
- **No network calls** — unless you explicitly point it at a save server.

## Quick start

Download `index.html` and open it. That's it.

For a local server (so `localStorage` and file saving behave consistently):

```bash
python3 -m http.server 8080
# then visit http://localhost:8080
```

## Features

### Drawing

| Tool | Key | Notes |
|---|---|---|
| Pen | `P` | Freehand, pressure-free, smooth polyline |
| Line | `L` | Straight, endpoint to endpoint |
| Rectangle | `R` | Corner to corner |
| Ellipse | `E` | Corner to corner — any aspect ratio |
| Circle | `O` | **Centre outward**, always perfectly round |
| Arrow | `A` | Tail to tip, filled head sitting on the tip |
| Text note | `T` | Click to place, type, Enter to commit |
| Erase | `X` | Click or drag over a stroke to remove the whole thing |
| Rubber | `B` | Rub out **part** of a stroke; pen strokes split cleanly |

Seven colours, adjustable stroke width, one-level undo (`Ctrl Z`).

### Measuring

Press `S` and drag across a length you know, then type what it measures. The grid
recalculates so one square equals a real unit, and the datum line reports a true
elevation.

Calibration works **with or without a background image** — draw on a scanned plan,
calibrate against a known dimension, and measure.

> **Limitation:** one calibration sets one pixels-per-unit figure, so it assumes the
> image isn't stretched. If the aspect ratio is distorted, X and Y would need separate
> scales, which this tool doesn't do.

### Background images

Press `I` to load a photo or plan. It's drawn beneath your strokes, so you can trace
or annotate it directly.

### Saving and reopening

**Save** (`Ctrl S`) writes two files:

- `sketch-<timestamp>.png` — the canvas exactly as displayed, including the
  background image, grid and datum line if they were visible when you saved
- `sketch-<timestamp>.json` — every stroke, colour, width, coordinate, calibration and
  the canvas size

**Open** reads a saved `.json` back and rebuilds the sketch exactly, including
calibration and canvas dimensions. Malformed strokes are dropped rather than crashing
the load.

**Autosave** writes to browser storage after each change, so a refresh or a crash
doesn't lose work. On load, an existing autosave is restored and announced in the
status bar.

### Display

The canvas scales to fill the window while keeping its pixel dimensions — so
coordinates, measurements and saved files stay consistent at any zoom. `G` toggles the
grid, `D` toggles the datum line.

## Saving to a server

**By default nothing leaves the machine.** Save produces a PNG and a JSON file by
download. A server is used only when you explicitly point the page at one.

There are two ways to give it a save endpoint:

| Method | Who it suits |
|---|---|
| `?save=` query parameter | Any static host, no code changes |
| Run on `localhost` | Where `save_server.py` is listening on `:8791` |

The hard-coded LAN address has been removed on purpose: a downloaded copy must never
POST to somebody else's machine.

### Installing the server (agent instructions)

`save_server.py` uses the **Python 3 standard library only**. There is nothing to pip
install. Python 3.7 or newer.

```bash
# 1. Place both files on the host
#    save_server.py   (from this repo)
#    index.html       (served by any web server)

# 2. Start the save server
cd /path/to/sketch
setsid nohup python3 save_server.py >>/tmp/sketch-save.log 2>&1 </dev/null &

# 3. Verify it is alive
curl -s http://127.0.0.1:8791/health
# -> {"ok": true, "port": 8791, "inbox": "/path/to/sketch/inbox"}
```

Then point the page at it:

```
https://your-host/sketch/index.html?save=http://your-host:8791/save
```

### What the server exposes

| Route | Method | Purpose |
|---|---|---|
| `/health` | GET | Liveness check, returns JSON plus a sketch count |
| `/` | GET | Same as `/health` |
| `/list` | GET | Every saved sketch, newest first, from `index.jsonl` |
| `/file/<name>` | GET | Serve one saved PNG or JSON |
| `/save` | POST | Receives `{stamp, png, json}`, writes two files |

It listens on `0.0.0.0:8791` and sends `Access-Control-Allow-Origin: *` so the page can
POST from a different origin.

On `POST /save` it writes:

- `inbox/sketch-<stamp>.png` — the image, decoded from the data URL
- `inbox/sketch-<stamp>.json` — the stroke data
- appends a line to `inbox/index.jsonl` for indexing

Response: `{"ok": true, "png": "...", "json": "..."}`

### Browsing saved sketches

With a server configured, the **Saved** button in the toolbar lists everything in
`inbox/` — thumbnail, timestamp, stroke count and canvas size — and opens any of them
back into the editor. It reads `GET /list` and fetches each file with `GET /file/<name>`.

`/file/<name>` only serves names that exist directly in `inbox/`: path traversal
attempts are rejected with 400 or 404.

### What an agent must change to deploy

1. **Port** — `PORT = 8791` at the top of `save_server.py`. Change it if 8791 is taken,
   and update the `?save=` URL to match.
2. **Bind address** — currently `0.0.0.0`. Set `127.0.0.1` if a reverse proxy fronts it,
   and let the proxy handle TLS.
3. **Output location** — `inbox/` is created next to `save_server.py`. Edit `INBOX` if
   sketches should land elsewhere.
4. **`?save=` URL** — must match the real host, port and path, or saves silently fall
   back to downloads.
5. **Firewall** — open the port only if the browser reaches the server directly.

### Security

`save_server.py` has **no authentication and no TLS**. Anyone who can reach the port can
write files into `inbox/`. It is suitable for localhost or a trusted LAN only.

Before exposing it publicly, put it behind a reverse proxy with TLS and an auth check,
or bind it to `127.0.0.1` and proxy to it. Sketches containing a background image also
upload that image.

## File format

```json
{
  "savedAt": "2026-12-15T21:00:00.000Z",
  "canvas": { "w": 1200, "h": 750 },
  "scale":  { "gridPx": 50, "unitVal": 1, "unitName": "m",
              "calibration": { "px": 400, "units": 8 } },
  "datum":  { "y": 540, "name": "datum", "value": 4.2 },
  "image":  { "name": "plan.png", "w": 2048, "h": 1276,
              "calibration": null },
  "strokes": [
    { "type": "arrow", "color": "#d92b2b", "w": 3,
      "a": { "x": 150, "y": 200 }, "b": { "x": 600, "y": 200 } },
    { "type": "pen", "color": "#111111", "w": 2,
      "pts": [ { "x": 10, "y": 20 }, { "x": 30, "y": 40 } ] },
    { "type": "text", "color": "#1f6feb", "w": 3,
      "a": { "x": 100, "y": 200 }, "text": "Keep" }
  ]
}
```

Stroke types: `pen`, `line`, `rect`, `ell`, `circ`, `arrow`, `text`.

- `a` / `b` are absolute canvas pixels.
- `circ` stores the **centre** in `a` and a **rim point** in `b`.
- `pen` stores a `pts` array.
- Coordinates are unaffected by display zoom.

## Requirements

Nothing. See `requirements.txt` for the note on the optional save server.

## Browser support

Any current Chrome, Edge, Firefox or Safari. Uses `<dialog>`, `PointerEvent` and
`localStorage`.

## Licence

MIT — see `LICENSE`.
