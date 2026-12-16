# Before re-cloning this repo — preserve `inbox/` first

`inbox/` is in `.gitignore`, so it is **not in git and not on GitHub**. It is the only
data in this directory that cannot be regenerated.

**Count this yourself — do not trust a number in a document, including this one:**

```bash
ls inbox/*.png | wc -l     # sketch count
du -sh inbox               # total size
```

At time of writing this was 17 sketches / 6.1 MB, but that changed within the hour twice
tonight. The count is the thing you are protecting, so measure it, do not read it.

Everything else — `index.html`, `README.md`, `save_server.py`, `LICENSE`,
`requirements.txt`, `.gitignore` — is in git and on GitHub, and the `*.bak-*` files are
superseded copies (however many there happen to be — `ls *.bak-* | wc -l`).

## The sequence

The copy-out must happen **before** and be **verified** before anything is moved.

```bash
cd ~/.openclaw/workspace/projects

# 1. copy out
cp -a sketch/inbox /tmp/sketch-inbox-preserve

# 2. VERIFY before touching anything — the copy must match the original
ls /tmp/sketch-inbox-preserve/*.png | wc -l > /tmp/n_copy
ls inbox/*.png | wc -l                      > /tmp/n_orig
diff /tmp/n_copy /tmp/n_orig && echo "COUNTS MATCH - safe to proceed"

# 3. only now move the old tree aside
mv sketch sketch.old

# 4. clone fresh
git clone https://github.com/mklue/sketch.git sketch

# 5. copy the sketches back
cp -a /tmp/sketch-inbox-preserve/. sketch/inbox/

# 6. confirm nothing was lost, then clean up
diff <(ls sketch/inbox) <(ls sketch.old/inbox) && rm -rf /tmp/sketch-inbox-preserve
```

If step 2 does not print `COUNTS MATCH`, **stop** — do not run step 3. Compare against the
original rather than against a number written in this file; the original is the truth.
