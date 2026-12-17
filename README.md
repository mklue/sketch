# Sketch

**Point at it. Ask about it.**

![Sketch: a photo of the 'shrine' with a red arrow at the stonework, the note "What is this?", the headline circled, and an "Ancient Greece" tag. Status bar: Saved.](media/poster.jpg)

*One screenshot, one save. The arrow points at the stonework, the circle marks the claim,
the note asks the question, the tag supplies the context. That is the whole prompt —
no paragraph describing which part of the picture you meant.*

Sketch is how you talk to an AI about a picture without typing a paragraph describing
which part of the picture you mean.

You can draw what you mean in four seconds. Writing it out takes four sentences, and a
sentence still can't say *this* stone, *this* headline, *this* corner of the frame. So:
load a photo or a screenshot, draw an arrow at the thing, circle the part that's wrong,
write two words — then hand it to an **LLM** that can see. A **local model** on your own
machine, or any **cloud model** with image input. The image plus two strokes is a better
prompt than anything you would type.

```
Load a photo  →  draw  →  save  →  the model reads it
```

The loop is short on purpose. Local models make it shorter still: no upload, no account,
no waiting — the image lands in a folder on the machine the model is already running on.

Built by **Pixie**, an AI assistant, working with Mark Kluepfel.

- **No dependencies.** Plain HTML, CSS and JavaScript. No libraries, no build step.
- **No install.** Open `index.html` in a browser and draw.
- **No network calls** — unless you explicitly point it at a save server.
- **Model-agnostic.** Works with a local LLM (llama.cpp, Ollama, vLLM) or a cloud model.
  Sketch draws the prompt; which model answers is your choice.

### Why this beats typing

Text is a poor channel for spatial meaning. "The headline in the middle, not the caption
under it — is it accurate, and what's the building behind it?" is a lot of words to point
at two things you can see. Two strokes do it exactly, with no ambiguity and no retyping
when the model misunderstands.

That gap is widest with **local models**: they are the ones you *can* loop tightly with,
because nothing has to leave the machine and there is no per-image cost.

### Using it with a model

1. **Draw.** Load an image, then use the arrow (`A`), ellipse (`E`) and text (`T`) tools.
   Label what you're pointing at; ask your question in a text note.
2. **Save.** With a save server running, the annotated image is written to
   `inbox/sketch-<stamp>.png` — see [Saving to a server](#saving-to-a-server).
3. **Ask.** Point your LLM at that file and ask. With a local vision model this is a
   single call, and the marks you drew are part of the prompt.

> **Status:** the drawing, saving and file format are built and documented. The
> folder-watching bridge from `inbox/` to a running model is **not** in this repo yet —
> whatever reads that folder is currently your own script. If you want Sketch to be the
> front half of a local AI conversation out of the box, that bridge is the next piece.

## The loop, in one screenshot

![The canvas at the moment of saving: arrow on the stonework, note "What is this?",
circled headline, "Ancient Greece" tag, redraw of the headline as text, and the status
bar reading Saved.](media/poster.jpg)

Four things happen in that frame, in this order:

1. **The arrow** (`A`) lands on the thing being asked about — the stonework, not the
   pyramid, not the headline. A sentence would have to say *the diagonal stone courses
   behind the upper pyramid shaft*, and would still be arguable.
2. **The note** (`T`) asks the question in six words: *What is this?*
3. **The ellipse** (`E`) encloses the claim under test, and a second note — *is this true
   tell me about this?* — refers to the whole thing.
4. **The tag** supplies context the pixels can't: *Ancient Greece*.

Bottom-right, the status bar reads `Saved → sketch-<stamp>.png (image included)`. That
line is the moment the loop closes: the annotated image now exists as a file the model
can be pointed at, and the drawing itself is the prompt.

### The whole sequence, recorded

`media/sketch-ai.mp4` — 83 s, 1280×720, no audio. It opens on the empty canvas and ends on
the save confirmation: load the photo, place the tag, ask with a note, circle the claim,
draw the arrow, save. The opening second is the canvas, not the file picker — the clip was
cut at a keyframe to start there deliberately, because a demo whose first frame is a
`~/Downloads` listing shows the wrong thing first.

Faststart muxed (`moov` before `mdat`), so it begins playing while it downloads rather than
waiting for all 33 MB.

## Quick start

Download `index.html` and open it. That's it.

For a local server (so `localStorage` and file saving behave consistently):

```bash
python3 -m http.server 8080
# then visit http://localhost:8080
```

## Features

### Drawing — how you point at things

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

### Measuring — when precision matters

Not every sketch is a question. Calibrate a known length and the grid becomes real
millimetres, for plans, parts and photographs of things you need to measure. This is the
tooling that came first; the AI conversation above is what it turned out to be good for.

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

**Pick your endpoint before you deploy. This is the decision that determines your risk.**

> **Recommended: same-origin `?save=/save` behind a reverse proxy.**
> The save server stays on loopback, TLS and auth live in nginx, the page never crosses
> origins, and the hard-coded LAN address below never comes into play. Everything else in
> this README is either that setup, or a shortcut for a single trusted machine.

| Situation | Use this | Port exposure | Verdict |
|---|---|---|---|
| Just you, on this machine | serve from `localhost` | loopback | fine |
| You, plus a few devices on **your** LAN | `?save=http://host:port/save` + `SKETCH_BIND=0.0.0.0` | LAN-wide | acceptable if you trust the network |
| Anyone else, or a network you share | **proxy** + `?save=/save` | loopback | **recommended** |
| Public internet, today | — | — | **do not**; no auth, no TLS, open write |

If you cannot say which row you are in, take the proxy. It is the only option where the
dangerous thing — a write endpoint reachable by someone else — is structurally impossible
rather than merely configured away.

**How the page chooses**, in `index.html`:

```js
const SAVE_URL = _saveParam                                  // ?save= wins if present
  || ((location.hostname === 'localhost' || location.hostname === '127.0.0.1')
        ? 'http://127.0.0.1:8791/save'                       // same machine
        : 'http://192.168.1.22:8791/save');                  // LAN fallback — SEE RISKS
```

That third line is a **deliberate convenience for one specific LAN**. If you serve the page
anywhere else, change it or override with `?save=`. Left as-is on a public host, opening the
page downloads instead of uploading (the URL simply fails to resolve), so the failure is a
lost upload, not a leak — but it is still a broken deployment.

> **Read "Risks of the default configuration" below before deploying on a network you do
> not control.**

### Installing the server (agent instructions)

`save_server.py` uses the **Python 3 standard library only**. There is nothing to pip
install. Python 3.7 or newer.

```bash
# 1. Place both files on the host
#    save_server.py   (from this repo)
#    index.html       (served by any web server)

# 2. Start the save server. The bind host is a LITERAL-LOOPBACK DEFAULT, so a plain
#    start is NOT reachable from the LAN. Choose your binding explicitly:
cd /path/to/sketch

#    (a) loopback only — correct behind a reverse proxy:
setsid nohup python3 save_server.py >>/tmp/sketch-save.log 2>&1 </dev/null &

#    (b) LAN-reachable — required if the browser connects straight to the port:
SKETCH_BIND=0.0.0.0 setsid nohup python3 save_server.py >>/tmp/sketch-save.log 2>&1 </dev/null &

# 3. Verify it is alive AND check what it actually bound
curl -s http://127.0.0.1:8791/health
# -> {"ok": true, "port": 8791, "inbox": "/path/to/sketch/inbox"}
ss -ltn | grep ':8791 '        # 127.0.0.1:8791 vs 0.0.0.0:8791 — these are not the same thing
```

The startup line prints the address it **actually bound**, not the one it was configured
with, so the log is evidence rather than intent:

```
sketch save server on 127.0.0.1:8791 -> /path/to/sketch/inbox
```

### Environment

| Variable | Default | Effect |
|---|---|---|
| `SKETCH_BIND` | `127.0.0.1` | Bind address. `0.0.0.0` exposes the port to the network. |
| `SKETCH_PORT` | `8791` | Listen port. Must match the `?save=` URL exactly. |

**The default is loopback on purpose.** Forgetting to set `SKETCH_BIND` gives you a port
nobody can reach — an obviously broken tool. The opposite default would give you an open
write endpoint that looks like it works. Prefer the failure you notice.

### Running it under systemd (recommended)

A `setsid nohup` process survives a shell exit but **not a reboot**, and nothing restarts
it if it dies. That is the most common cause of "uploads stopped working" — the code is
fine and the process is simply gone.

```ini
# ~/.config/systemd/user/sketch-save.service
[Unit]
Description=Sketch save server
After=network-online.target

[Service]
Type=simple
WorkingDirectory=/path/to/sketch
# Deliberately opens the LAN, because the browser posts to this port directly.
# Remove this line (or set 127.0.0.1) when a reverse proxy fronts the server.
Environment=SKETCH_BIND=0.0.0.0
# Refuse to start if the port is taken, instead of dying with errno 98 in a restart loop.
ExecStartPre=/bin/sh -c 'ss -ltn 2>/dev/null | grep -q ":8791 " && exit 1 || true'
ExecStart=/usr/bin/python3 /path/to/sketch/save_server.py
Restart=on-failure
RestartSec=3

[Install]
WantedBy=default.target
```

```bash
systemctl --user daemon-reload
systemctl --user enable --now sketch-save.service
systemctl --user is-active sketch-save.service      # active
# prove the supervision works — this is the whole point of a unit:
kill -9 $(pgrep -f save_server.py); sleep 5; ss -ltn | grep ':8791 '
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

It listens on `SKETCH_BIND:SKETCH_PORT` — **`127.0.0.1:8791` unless you change it** — and
sends `Access-Control-Allow-Origin: *` so the page can POST from a different origin. That
wildcard is why the port must not be reachable by anything you do not trust; see
"Risks of the default configuration".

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

1. **Port — check before anything else.** `SKETCH_PORT` defaults to `8791`.
   Run `ss -ltn | grep :8791` first: if something else already holds it, the server
   fails to start or the page posts into the void. Pick a free port, set `SKETCH_PORT`,
   and put that same number in the `?save=` URL. The two must match exactly.
2. **Bind address — the default is `127.0.0.1`, not `0.0.0.0`.** Decide deliberately:
   - browser connects straight to the port → `SKETCH_BIND=0.0.0.0`, **and firewall it**
   - a reverse proxy fronts it → leave the default and proxy `/save` to it
   Do not assume a systemd `Environment=` line changes this if the code hard-codes a
   literal — check the startup log, which prints what was really bound.
3. **Decide the page's default endpoint.** `index.html` falls back to
   `http://192.168.1.22:8791/save` off-localhost. That suits exactly one LAN. For any
   other host, change that line or always pass `?save=`.
4. **Output location** — `inbox/` is created next to `save_server.py`. Edit `INBOX` if
   sketches should land elsewhere. **`inbox/` is gitignored: it is not in the repo and not
   on GitHub. It is the only data here that cannot be regenerated — back it up before
   re-cloning or moving the directory.**
5. **`?save=` URL** — must match the real host, port and path, or saves silently fall
   back to downloads.
6. **Firewall** — open the port only if the browser reaches the server directly.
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

1. Bind the save server to loopback and pick a free port — **no code edit needed**:

   ```bash
   # loopback is already the default. 8791 is fine unless something else holds it,
   # in which case pick a free port and use the SAME number in the nginx blocks below.
   python3 save_server.py                          # listens 127.0.0.1:8791
   # SKETCH_PORT=8792 python3 save_server.py       # only if 8791 is taken
   ```

   The examples below use **8791** throughout. If you change the port, change it in all
   four `proxy_pass` lines too — a mismatch there returns 502 while the server is healthy
   and the page reports a failed save.

   Then set the page's endpoint to the proxy's own path, so it stays same-origin:

   ```
   https://your-host/sketch/?save=/save
   ```

   `?save=/save` is a **relative** path: the page resolves it against its own origin, so the
   POST goes to nginx and never to a LAN address. This is the option that removes the
   hard-coded `192.168.1.22` fallback from the picture entirely — if you want a deployment
   that does not depend on that line at all, this is it.

2. Put **all four** routes in the proxy — not just `/save`. A saved sketch that
   cannot be listed or reopened is a half-working setup:

   ```nginx
   # inside the ACTIVE `listen 443 ssl` server block
   location = /save   { proxy_pass http://127.0.0.1:8791/save;   }  # exact, POST
   location = /list   { proxy_pass http://127.0.0.1:8791/list;   }  # exact, GET
   location = /health { proxy_pass http://127.0.0.1:8791/health; }  # liveness
   location /file/    { proxy_pass http://127.0.0.1:8791/file/;  }  # prefix KEPT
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
   location = /save     { proxy_pass http://127.0.0.1:8791/save; }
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
   curl -s  -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8791/health           # 200
   ```

**Why not bind `0.0.0.0` behind a proxy:** the proxy would forward correctly while the
port stayed open to the whole LAN. Bind to `127.0.0.1` so the proxy is the only way in.

### Risks of the default configuration

**Read this before putting this on a network you do not fully control.** The defaults are
chosen to make the tool *work*, not to make it *safe*, and the difference is worth stating
plainly rather than discovering in production.

**1. The save server has no authentication and no TLS.**
`POST /save` from anyone who can reach the port writes two files into `inbox/` and appends
to `index.jsonl`. There is no token, no origin check at the server, and no rate limit.
`Access-Control-Allow-Origin: *` means any web page in any tab on the network can POST to
it. **Anyone who can reach the port can fill your disk.**

**2. Binding `0.0.0.0` exposes that to every host on the LAN.** The service file ships with
`SKETCH_BIND=0.0.0.0` because the browser posts to the port directly. On a trusted home LAN
that is a reasonable trade; on shared, guest, hotel, or office wifi it is an open write
endpoint. Bind loopback and proxy instead if you do not control the network.

**3. The page's LAN fallback reveals a host address.** `http://192.168.1.22:8791/save` is
baked into `index.html`. It is RFC1918, so it does nothing useful off-LAN — but it does tell
every reader of the page which host runs the save server, and a copy opened on that LAN will
attempt to POST. Change it, or pass `?save=`, for any deployment that is not Mark's LAN.

**4. Saved sketches are unencrypted and unbacked.** `inbox/` is gitignored, so it is not in
the repo, not on GitHub, and has no copy anywhere unless you make one. It contains **PNG
images and stroke JSON** — including the *background image* you drew over, which means
anything you photographed goes to disk too. Treat `inbox/` as you would any unencrypted
document folder: it is exactly as private as the disk it sits on.

**5. Data loss is silent by design.** The page reports a failed upload honestly ("Server save
failed … downloaded a local copy as backup"), but a save the *server never received* — wrong
port, proxy misroute, mixed content — can still end as a download you did not notice was a
downgrade. Check `inbox/` after the first few saves of any new deployment.

**6. The server is a single unprivileged process with no supervision by default.** Run it
under systemd (above). Without a unit, a reboot, an OOM kill, or a stray `kill` silently ends
uploads, and the page keeps working — only the save button fails.

**Mitigations, in order of value:**
- bind `127.0.0.1` and proxy with TLS + auth (correct for anything beyond a trusted LAN)
- run under systemd so it is either up or visibly failing
- back up `inbox/` off-machine (`rsync -a inbox/ /backup/sketch-inbox/`)
- keep the page and server on the same origin so mixed-content blocking cannot bite
- firewall the port to the subnet that needs it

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
