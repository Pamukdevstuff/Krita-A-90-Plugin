# A-90 Encounter – Krita Plugin (Fan-Gimmick, Roblox Doors)

*(Auch auf [Englisch](README.md).)*

Poppt zufaellig irgendwo auf'm Bildschirm auf, wandert dann in die Mitte
und zeigt das Stopp-Schild. Maus bewegen -> Jumpscare. Stillhalten ->
verschwindet wieder von selbst. Waehrend dem ganzen Encounter laeuft
rotes TV-Static im Hintergrund.

## Installation

**Variante A – Plugin-Importer:**
1. In Krita: `Werkzeuge → Skripte → Python-Plugin importieren…`
2. `a90_jumpscare_plugin.zip` auswaehlen, bestaetigen.
3. Krita neu starten.
4. `Einstellungen → Krita konfigurieren… → Python-Plugin-Verwaltung` →
   "A-90 Encounter" anhaken.
5. Nochmal neu starten.

**Variante B – manuell:**
Ressourcenordner oeffnen (`Einstellungen → Ressourcen verwalten… →
Ressourcenordner oeffnen`), `a90_jumpscare.desktop` + den Ordner
`a90_jumpscare/` in den `pykrita`-Unterordner kopieren, zweimal neu
starten.

## Benutzung

Kein Menueintrag, stattdessen ein Cheatcode: **A** dann **9** drücken
(kurz hintereinander, nicht gleichzeitig), irgendwo im Krita-Fenster.
Oeffnet das (extra fancy gemachte, glow und blinkender Status inklusive)
**A-90 Admin Panel**:

- **A-90 aktivieren** – dann laeuft der Zufallstimer im Hintergrund,
  solang Krita offen ist.
- **Spawn-Timer** – Min./Max. Sekunden bis zum naechsten Spawn (z.B.
  60–120, zum Testen eher 5–10).
- **Strafe bei Erwischen** – Nichts (Standard), Krita schliesst sich,
  Rueckgaengig (Strg+Z ×5, kann man mit Strg+Y wiederherstellen) oder
  Shake (Krita-Fenster wird kleiner und wackelt schon waehrend dem
  Jumpscare-Schrei quer ueber den Bildschirm, geht danach zurueck in den
  alten Vollbild-/Maximiert-Zustand). Wie lang der Encounter insgesamt
  zu sehen ist, ist fix und nicht einstellbar.
- **A-90 JETZT SPAWNEN** – loest sofort aus, muss man nicht erst
  minutenlang warten zum Testen.
- **Sprache** – oben im Panel, Standard Englisch, sonst Deutsch,
  Französisch, Türkisch, Spanisch. Wechsel greift sofort im Panel,
  wird beim ersten "OK" gespeichert.

Aenderungen greifen erst mit "OK". Der Jumpscare-Schrei (~1,66 Sek.)
laeuft immer komplett durch, bevor ne eingestellte Strafe kommt.

Ablauf grob: Idle-Bild spawnt irgendwo, zittert leicht, noch kein
Static + Sound → nach kurzer Zeit Bewegung zur Mitte, weiter zittern,
dazu leichtes rotes Static + Stopp-Schild + Sound (0,9 Sek., genau die
Zeit wo Mausbewegung erkannt wird) → Schild weg, 0,1 Sek. spaeter ist
alles weg, wenn man stillgehalten hat. Bewegt man sich waehrenddessen,
kommt sofort der Jumpscare (volles Static, groesseres staerker
wackelndes Attack-Bild + Sound, wird nach 0,5 Sek. nochmal doppelt so
gross), danach halt je nach Strafe.

## Sonstiges

Sound laeuft primaer ueber `QSoundEffect` (Qt Multimedia). Wenn das
fehlt oder kaputt ist (manche Krita-Windows-Builds ohne DirectShow/WMF,
Linux AppImage/Flatpak ohne GStreamer), springt automatisch ein
OS-Player ein: `winsound` auf Windows, `afplay` auf macOS,
`paplay`/`aplay`/`ffplay` auf Linux. Kommt trotzdem kein Ton, fehlt
vermutlich auch der Fallback-Player – steht dann in der Konsole bzw.
im Skript-Editor-Fenster.

Das rote Static flackert mit ca. 2,8 Wechseln/Sek., bewusst nicht
schneller wegen Stroboskop-Effekt. Trotzdem vorsichtig testen falls
photosensitiv.

Lautstaerke vorher lieber runterdrehen, der Jumpscare kommt bewusst
plötzlich. Overlay laeuft aktuell nur auf dem primaeren Bildschirm,
der Rest bei Multi-Monitor bleibt normal. Zum Abschalten einfach den
Haken bei "A-90 aktivieren" wieder rausnehmen.
