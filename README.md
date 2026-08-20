# A-90 Encounter — Krita Plugin

A Roblox *Doors* fan-gimmick, but it's hunting you inside Krita.

Spawns somewhere random on your screen, drifts to the center, holds up a
stop sign. Move your mouse → jumpscare. Hold still → it leaves. Red TV
static the whole time.

*(Also available in [Deutsch](README.de.md).)*

## Install

**Option A — Plugin Importer**
1. Krita → `Tools → Scripts → Import Python Plugin…`
2. Pick `a90_jumpscare_plugin.zip`, confirm.
3. Restart Krita.
4. `Settings → Configure Krita… → Python Plugin Manager` → enable **A-90 Encounter**.
5. Restart again.

**Option B — Manual**
Open your resource folder (`Settings → Manage Resources… → Open Resource
Folder`), drop `a90_jumpscare.desktop` + the `a90_jumpscare/` folder into
`pykrita`, restart twice.

## Usage

No menu entry — it's a cheat code. Press **A** then **9** (quick
succession, not at the same time) anywhere in the Krita window. Opens the
**A-90 Admin Panel**:

- **Enable A-90** — starts the random spawn timer while Krita is open.
- **Spawn timer** — min/max seconds until the next spawn (60–120 default,
  5–10 for testing).
- **Penalty on catch** — None (default), Krita closes, Undo (Ctrl+Z ×5,
  reversible with Ctrl+Y), or Shake (Krita's window shrinks and shakes
  across the screen during the jumpscare scream, then snaps back to
  fullscreen/maximized).
- **Spawn A-90 now** — instant trigger, no waiting around to test.
- **Language** — top of the panel. English by default, also German,
  French, Turkish, Spanish. Switches live in the panel, saved on "OK".

Changes only apply on "OK". The jumpscare scream (~1.66s) always plays
out fully before any penalty kicks in.

## How an encounter plays out

Idle image spawns somewhere, jitters a bit, no static/sound yet → after a
moment it moves to center, static + stop sign + sound kick in (0.9s —
exactly the window where mouse movement counts) → sign disappears, 0.1s
later everything's gone if you held still. Move during that window and
you get the full jumpscare instead — full static, bigger and harder-
shaking attack image (doubles in size after 0.5s) + sound, then whatever
penalty is set.

## Notes

- Audio runs through `QSoundEffect` (Qt Multimedia). If that's missing
  or broken (some Krita Windows builds without DirectShow/WMF, Linux
  AppImage/Flatpak without GStreamer), it falls back to an OS player:
  `winsound` on Windows, `afplay` on macOS, `paplay`/`aplay`/`ffplay` on
  Linux. Still silent? You're probably missing the fallback player too —
  check the console / script editor window.
- Red static flickers at ~2.8 changes/sec, deliberately not faster.
  Still, test carefully if you're photosensitive.
- Turn your volume down first — the jumpscare is meant to hit suddenly.
- Overlay only covers the primary monitor; other screens stay normal.
- To turn it off, just uncheck "Enable A-90" in the panel.
