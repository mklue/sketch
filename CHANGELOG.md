# Changelog

**Why this file exists.** Eight commits in this repo's history share the identical message
*"Fix the deploy traps found by putting this on an HTTPS host"* (23:40 → 00:30, 2026-12-15/16).
Each one is a distinct change of 12–102 lines. The message was typed eight times rather than
written eight times, so **the history no longer says what changed** — only that something did.

Git history is immutable here on purpose: `sketch` is public, and rewriting it would change
every SHA and break any clone, fork or link. So the story is recorded below instead, written
from each commit's diff rather than from memory.

---

## The eight commits, described from their diffs

| Commit | Time | Files | What it actually changed |
|---|---|---|---|
| `043ae76` | 23:40 | README, index.html | Port is no longer assumed 8791 in the `?save=` URL |
| `cae75aa` | 23:44 | .gitignore, README | nginx proxy: four routes, exact-match `/save`, trailing-slash rule |
| `9d1cd12` | 23:49 | index.html | Relative `?save=` accepted; no more POST to the literal `"null"` |
| `5b06339` | 23:54 | index.html | A failed upload stops claiming "saved locally" |
| `b9575aa` | 00:05 | README | `client_max_body_size` — the 1 MB limit and the 413 it causes |
| `798f2f7` | 00:11 | README | That limit belongs at **server** level, not inside a `location` |
| `8626991` | 00:14 | README | Correction: level matters, position within the block does not |
| `2288d17` | 00:30 | README | `?save=/save` — relative path, no hostname, no mixed content |

---

### `043ae76` — Stop assuming the save port is 8791

**Symptom it fixes:** the page posts to a port nothing is listening on. The sketch is lost and
the UI shows no error.

Port 8791 is only the default. On a busy host it is often already held by something unrelated,
and `?save=` pointing at the wrong port produces **silent 404s**: the page posts, the server
never sees it, and the work disappears.

Added the habit of checking before configuring:

```bash
ss -ltnp | grep save_server          # or: pgrep -af save_server.py
curl -s http://127.0.0.1:<PORT>/health
```

### `cae75aa` — The proxy needs four routes, and two details are load-bearing

Three corrections, both verified against a real nginx rather than assumed:

- **`/file/` needs the trailing slash on both sides.** With `location /file/` and
  `proxy_pass …/file/`, nginx replaces the matched prefix and `/file/abc.png` arrives intact.
  Drop the slash from `proxy_pass` and it arrives as `/abc.png`, which the server rejects.
- **`/save` and `/list` need exact matching (`=`).** A prefix `location /save` also matches
  `/saveanything` and relays it upstream.
- **`/health` was missing entirely** — added for liveness checks.

Also stopped committing Python bytecode.

### `9d1cd12` — A relative `?save=` is a real endpoint

`?save=/save` used to be treated as "no server configured", because the check only accepted
`http://` and `https://` URLs. That produced a specific, nasty contradiction: **the page told
the user saves were local while actually uploading them.**

```js
// before: only absolute URLs count
return !!SAVE_URL && /^https?:/i.test(SAVE_URL);
// after: relative paths resolve against the page origin and are valid
return !!SAVE_URL && /^(https?:)?\//i.test(SAVE_URL);
```

Resolving against `location.href` also means `new URL(SAVE_URL, location.href).origin` gives the
page's own origin instead of throwing — which is what makes a same-origin proxy setup work at all.

One more guard: `fetch(null)` stringifies to the literal `"null"` and **POSTs the whole sketch to
`.../null`**. Never reach the network without a real endpoint.

### `5b06339` — A failed save must not report success

The worst bug of the eight, and purely a messaging one:

```js
// before
st.textContent = 'Saved locally — downloaded PNG + JSON';
```

That ran whenever the upload failed, including on a 500, a wrong path, or a dropped connection —
and it described the failure as if it were the plan. A user reads "saved locally" and closes the
tab.

```js
// after
if (err.message === 'no-save-server')      'No save server configured — downloaded a local copy'
else 'Server save failed (<reason>) — downloaded a local copy as backup'
```

The local download is a **backup**, not a success. "No server configured", "wrong port", "server
returned 500" and "connection dropped" are different events and the user has to be able to tell
them apart.

### `b9575aa` — nginx's 1 MB body limit, and the 413 it causes

A sketch is a base64 PNG plus stroke JSON. A photo background alone runs to several megabytes.
nginx defaults `client_max_body_size` to **1 MB**, so the first real save through a proxy returns
**413 Request Entity Too Large** — and, before `5b06339`, reported it as a failed save.

`save_server.py` already caps bodies at 64 MB; the proxy must match:

```nginx
client_max_body_size 64m;
```

### `798f2f7` — That limit must be at server level

Inheritance, not placement-in-passing: `client_max_body_size` set inside
`location /something/` covers **only that location**. A new `location = /save` inherits the
nginx default of **1 MB** and 413s on the first sketch with a photo.

Easy mistake to make, because a config that already has per-location body limits *looks* like it
covers the site.

### `8626991` — Correction: the level matters, not the position

`798f2f7` over-specified. It implied the directive had to sit directly under `server_name`.
Wrong: it works **anywhere in the `server` block**, above or below the `location` blocks.

**Position is not semantic; level is.** Corrected in place rather than left to mislead.

### `2288d17` — Use a relative `?save=/save`

The page URL needs `?save=/save`, not the bare path:

```
https://your-host/Kluebot/sketch/index.html?save=/save
```

The relative path resolves against the page origin, so it hits the proxy on the same scheme and
port — **no mixed content, no CORS, no repeating the hostname**.

**A bare URL with no `?save=` will not work.** The page only auto-detects a save server on
`localhost`/`127.0.0.1`; anywhere else it reports *"Saves download to your machine"* and never
contacts the proxy. That is correct for a static copy and the wrong answer for a proxy setup —
seeing that message means the URL is missing `?save=`, not that the proxy is broken.

---

## The pattern worth naming

Five of these eight are **the same failure shape**: the system confidently reporting a state it
had not checked.

- a relative `?save=` called "no server" while the page uploaded
- a failed POST called "saved locally"
- a proxy that "covers the site" while `/save` inherits 1 MB
- a port assumed rather than verified
- a directive placed correctly but described wrongly

None of them crashed. Every one of them told the user something untrue. **That is the class of
bug this file exists to make visible**, because the commit messages no longer do.

---

*Later commits carry their own messages and are not listed here.*
