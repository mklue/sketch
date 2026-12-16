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
| Run on `localhost` | Where `save_server.py` listens (default `:8791` — verify) |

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
https://your-host/sketch/index.html?save=http://your-host:<PORT>/save
```

Replace `<PORT>` with whatever your server actually listens on — **do not assume
8791**. Check it first:

```bash
ss -ltnp | grep save_server          # or: pgrep -af save_server.py
curl -s http://127.0.0.1:<PORT>/health
```

Port 8791 is only the default. On a busy host it is often already taken by
something unrelated, and `?save=` pointing at the wrong port produces silent
404s: the page posts, the server never sees it, and the sketch is lost with no
error in the UI.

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

1. **Port — check before anything else.** `PORT = 8791` at the top of `save_server.py`.
   Run `ss -ltnp | grep :8791` first: if something else already holds it, the server
   fails to start or the page posts into the void. Pick a free port, change `PORT`,
   and put that same number in the `?save=` URL. The two must match exactly.
2. **Bind address** — currently `0.0.0.0`. Set `127.0.0.1` if a reverse proxy fronts it,
   and let the proxy handle TLS.
3. **Output location** — `inbox/` is created next to `save_server.py`. Edit `INBOX` if
   sketches should land elsewhere.
4. **`?save=` URL** — must match the real host, port and path, or saves silently fall
   back to downloads.
5. **Firewall** — open the port only if the browser reaches the server directly.
6. **Served path — confirm it matches the nginx location, not the html root.**
   `ls /var/www/html/ | grep sketch` proves nothing: a `location /Kluebot/` subtree
   serves from `/var/www/html/Kluebot/...`, so a root listing misses the whole thing.
   Verify the URL actually replies instead:

   ```bash
   curl -sk -o /dev/null -w '%{http_code}\n' \
     https://<host>/Kluebot/sketch/index.html        # expect 200
   ```

   Do this **before** writing a proxy for a page that might not be there, and again
   after — a 200 here is the only proof the deployment exists.

### Serving the page over HTTPS

This is the most common way to get stuck. If the page is served over `https://` and the
save server is plain `http://`, the browser blocks the POST as mixed content — and the
failure is easy to misread as "saves don't work".

**Do not solve this by adding TLS to `save_server.py`.** Let nginx terminate TLS and
forward to a loopback-bound server, so the page posts same-origin and there is no
mixed content and no CORS involved at all.

1. Bind the save server to loopback and pick a free port:

   ```python
   PORT = 8792                      # anything not already taken
   srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
   ```

2. Put **all four** routes in the proxy — not just `/save`. A saved sketch that
   cannot be listed or reopened is a half-working setup:

   ```nginx
   # inside the ACTIVE `listen 443 ssl` server block
   location = /save   { proxy_pass http://127.0.0.1:8792/save;   }  # exact, POST
   location = /list   { proxy_pass http://127.0.0.1:8792/list;   }  # exact, GET
   location = /health { proxy_pass http://127.0.0.1:8792/health; }  # liveness
   location /file/    { proxy_pass http://127.0.0.1:8792/file/;  }  # prefix KEPT
   ```

   **Two details here are load-bearing — do not "tidy" them.** Both were verified
   on a real nginx against this server, not assumed:

   - **`/file/` needs the slash on *both* sides.** With `location /file/` and
     `proxy_pass .../file/`, nginx replaces the matched prefix, so
     `/file/abc.png` arrives as `/file/abc.png`. Drop the slash from `proxy_pass`
     and it arrives as `/abc.png`, which the server rejects → 404.
   - **Use `=` (exact) for `/save` and `/list`.** A prefix `location /save` also
     matches `/saveanything` and **relays it upstream** — the save server then
     404s it, so it looks blocked from outside while the request still crossed the
     trust boundary. `location = /save` stops it at nginx with no upstream hit.

   **Placement matters.** Many configs contain a commented-out duplicate of an existing
   `location` block further down. Adding your routes next to the commented one puts them
   in a dead block that looks live. Put them inside the served `listen 443 ssl` block,
   above any commented duplicates.

3. **Raise the request body limit.** nginx defaults to **1 MB**; a sketch is a base64
   PNG plus stroke JSON, and a photo background alone runs to several megabytes. Without
   this, the first real save through the proxy returns **413 Request Entity Too Large** —
   and the page will report it as a failed save. `save_server.py` already caps bodies at
   64 MB, so match it:

   ```nginx
   server {
       listen 443 ssl;
       server_name your-host;
       client_max_body_size 64m;   # SERVER level — anywhere in this block,
                                   # but NOT inside a location
       ...
   }
   ```

   **What matters is the level, not the position.** `client_max_body_size` is inherited
   per context: a directive inside `location /something/` covers *only that location*.
   A server-level directive covers the whole server — and it works **anywhere inside the
   `server` block**, above or below the `location` blocks. Position is not semantic;
   level is.

   A new `location = /save` inherits the nginx default of **1 MB** unless the server
   itself sets a limit, and returns 413 on the first sketch with a photo background.
   This is the easy mistake to make, because a config that already has per-location body
   limits *looks* like it covers the site.

   ```nginx
   # WRONG - covers only /something/, /save still inherits 1m
   location /something/ { client_max_body_size 64m; ... }
   location = /save     { proxy_pass http://127.0.0.1:8792/save; }
   ```

   Measure before assuming — a 4 MB sketch on disk is normal:

   ```bash
   ls -lS inbox/*.png | head -3
   ```

4. Test before reloading — a bad edit takes the whole site down:

   ```bash
   sudo nginx -t && sudo systemctl reload nginx
   ```

5. Load the page with a **relative** `?save=/save`:

   ```
   https://your-host/Kluebot/sketch/index.html?save=/save
   ```

   The relative path resolves against the page origin, so it hits the proxy on the same
   scheme and port — no mixed content, no CORS, no need to repeat the hostname.

   **A bare URL with no `?save=` will not work here.** The page only auto-detects a save
   server on `localhost`/`127.0.0.1`; anywhere else it reports *"Saves download to your
   machine"* and never contacts the proxy. That is correct behaviour for a static copy,
   and the wrong answer for a proxy setup — if you see it, the URL is missing `?save=`,
   not the proxy misconfigured.

   Confirm the round trip, do not assume it:

   ```bash
   curl -sk -o /dev/null -w '%{http_code}\n' \
     'https://your-host/Kluebot/sketch/index.html?save=/save'   # page: 200
   curl -sk -o /dev/null -w '%{http_code}\n' \
     'https://your-host/save' -X POST -H 'Content-Type: application/json' -d '{}'  # not 404
   curl -s  -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8792/health           # 200
   ```

**Why not bind `0.0.0.0` behind a proxy:** the proxy would forward correctly while the
port stayed open to the whole LAN. Bind to `127.0.0.1` so the proxy is the only way in.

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
