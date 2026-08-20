import os
import random
import subprocess
import sys

from krita import Extension, Krita
from PyQt5.QtCore import Qt, QTimer, QRect, QUrl, QSettings, QPointF
from PyQt5.QtGui import QImage, QPainter, QPixmap, QKeySequence, QColor
from PyQt5.QtWidgets import (
    QWidget, QApplication, QDialog, QFormLayout, QSpinBox,
    QComboBox, QShortcut, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox,
    QPushButton, QFrame, QGraphicsDropShadowEffect,
)

try:
    from PyQt5.QtMultimedia import QSoundEffect
    MULTIMEDIA_AVAILABLE = True
except ImportError:
    MULTIMEDIA_AVAILABLE = False

# Sprachen fuers Admin Panel. "en" ist Standard/Fallback.
LANG_DEFAULT = "en"
LANG_ORDER = ["en", "de", "fr", "tr", "es"]
LANG_NAMES = {
    "en": "English",
    "de": "Deutsch",
    "fr": "Français",
    "tr": "Türkçe",
    "es": "Español",
}

# Strafe-Optionen: interner Wert, Anzeigetext kommt aus TRANSLATIONS
PENALTY_NONE = "none"
PENALTY_CLOSE_KRITA = "close_krita"
PENALTY_UNDO5 = "undo5"
PENALTY_SHAKE = "shake"
PENALTY_KEYS = [PENALTY_NONE, PENALTY_CLOSE_KRITA, PENALTY_UNDO5, PENALTY_SHAKE]
PENALTY_TEXT_KEY = {
    PENALTY_NONE: "penalty_none",
    PENALTY_CLOSE_KRITA: "penalty_close",
    PENALTY_UNDO5: "penalty_undo",
    PENALTY_SHAKE: "penalty_shake",
}

TRANSLATIONS = {
    "en": {
        "panel_title": "A-90 ADMIN PANEL",
        "language_label": "Language:",
        "status_armed": "ARMED // SCANNING",
        "status_standby": "STANDBY",
        "enable_checkbox": "Enable A-90",
        "section_timer": "// SPAWN TIMER",
        "min_seconds": "Min. seconds:",
        "max_seconds": "Max. seconds:",
        "section_penalty": "// PENALTY ON CATCH",
        "spawn_button": "SPAWN A-90 NOW",
        "ok": "OK",
        "cancel": "Cancel",
        "penalty_none": "None",
        "penalty_close": "Krita closes",
        "penalty_undo": "Undo (Ctrl+Z ×5)",
        "penalty_shake": "Shake",
    },
    "de": {
        "panel_title": "A-90 ADMIN PANEL",
        "language_label": "Sprache:",
        "status_armed": "AKTIV // SCANNT",
        "status_standby": "BEREITSCHAFT",
        "enable_checkbox": "A-90 aktivieren",
        "section_timer": "// SPAWN-TIMER",
        "min_seconds": "Min. Sekunden:",
        "max_seconds": "Max. Sekunden:",
        "section_penalty": "// STRAFE BEI ERWISCHEN",
        "spawn_button": "A-90 JETZT SPAWNEN",
        "ok": "OK",
        "cancel": "Abbrechen",
        "penalty_none": "Nichts",
        "penalty_close": "Krita wird geschlossen",
        "penalty_undo": "Rückgängig (Strg+Z ×5)",
        "penalty_shake": "Shake",
    },
    "fr": {
        "panel_title": "A-90 ADMIN PANEL",
        "language_label": "Langue :",
        "status_armed": "ACTIF // SCAN EN COURS",
        "status_standby": "VEILLE",
        "enable_checkbox": "Activer A-90",
        "section_timer": "// MINUTEUR D'APPARITION",
        "min_seconds": "Secondes min. :",
        "max_seconds": "Secondes max. :",
        "section_penalty": "// PÉNALITÉ SI ATTRAPÉ",
        "spawn_button": "FAIRE APPARAÎTRE A-90",
        "ok": "OK",
        "cancel": "Annuler",
        "penalty_none": "Aucune",
        "penalty_close": "Krita se ferme",
        "penalty_undo": "Annuler (Ctrl+Z ×5)",
        "penalty_shake": "Secousse",
    },
    "tr": {
        "panel_title": "A-90 ADMIN PANEL",
        "language_label": "Dil:",
        "status_armed": "AKTİF // TARANIYOR",
        "status_standby": "BEKLEMEDE",
        "enable_checkbox": "A-90'ı etkinleştir",
        "section_timer": "// BELİRME ZAMANLAYICISI",
        "min_seconds": "Min. saniye:",
        "max_seconds": "Maks. saniye:",
        "section_penalty": "// YAKALANINCA CEZA",
        "spawn_button": "A-90'I ŞİMDİ BAŞLAT",
        "ok": "Tamam",
        "cancel": "İptal",
        "penalty_none": "Hiçbiri",
        "penalty_close": "Krita kapanır",
        "penalty_undo": "Geri al (Ctrl+Z ×5)",
        "penalty_shake": "Sallanma",
    },
    "es": {
        "panel_title": "A-90 ADMIN PANEL",
        "language_label": "Idioma:",
        "status_armed": "ACTIVO // ESCANEANDO",
        "status_standby": "EN ESPERA",
        "enable_checkbox": "Activar A-90",
        "section_timer": "// TEMPORIZADOR DE APARICIÓN",
        "min_seconds": "Segundos mín.:",
        "max_seconds": "Segundos máx.:",
        "section_penalty": "// PENALIZACIÓN SI TE ATRAPA",
        "spawn_button": "INVOCAR A-90 AHORA",
        "ok": "Aceptar",
        "cancel": "Cancelar",
        "penalty_none": "Ninguna",
        "penalty_close": "Krita se cierra",
        "penalty_undo": "Deshacer (Ctrl+Z ×5)",
        "penalty_shake": "Sacudida",
    },
}


def tr(lang, key):
    """i18n-helper: holt den text fuer key in lang, faellt auf englisch zurueck"""
    table = TRANSLATIONS.get(lang, TRANSLATIONS[LANG_DEFAULT])
    return table.get(key, TRANSLATIONS[LANG_DEFAULT].get(key, key))


ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")

# attack bild ist 260*1.5
ATTACK_IMAGE_SIZE = 390

# timings in ms, alles an die wav-laengen angepasst damit nix abgeschnitten wirkt
SPAWN_PHASE_MS = 700
CENTER_REACTION_MS = 200    # kurz nix erkennen, sonst hat man keine chance
CENTER_ARMED_MS = 700       # ab hier zaehlt bewegung, schild ist sichtbar
# reaction + armed = 900ms, passt genau zu stop_right_there.wav
CENTER_AFTER_STOP_MS = 100

# jumpscare.wav laeuft ~1.657s, krita wird erst danach zugemacht (bei der strafe)
JUMPSCARE_SOUND_MS = 1657
JUMPSCARE_END_DELAY_MS = 1700

# wackeln: normal vs. intensiver beim jumpscare selbst
WOBBLE_SHIFT_NORMAL = 5      # px
WOBBLE_ANGLE_NORMAL = 4       # grad
WOBBLE_SHIFT_INTENSE = 14
WOBBLE_ANGLE_INTENSE = 10

# idle bild soll klein bleiben, nicht den ganzen screen fluten
IDLE_SCREEN_FRACTION = 0.30

# static-deckkraft je phase
STATIC_OPACITY_IDLE = 0.0
STATIC_OPACITY_STOP = 0.35
STATIC_OPACITY_ATTACK = 1.0


# doors-ish look: dunkles navy + blau/cyan, jetzt mit terminal-vibe
ADMIN_PANEL_STYLE = """
QDialog#AdminPanel {
    background-color: #0a1226;
    border: 2px solid #2f6fed;
    border-radius: 10px;
}
QDialog#AdminPanel, QDialog#AdminPanel QWidget {
    font-family: 'Consolas', 'Cascadia Mono', 'Courier New', monospace;
}
QLabel#PanelTitle {
    color: #6fd3ff;
    font-size: 19px;
    font-weight: 800;
    letter-spacing: 3px;
}
QLabel#StatusDot {
    font-size: 15px;
}
QLabel#StatusText {
    color: #6c85b8;
    font-size: 10px;
    letter-spacing: 1px;
}
QLabel#SectionLabel {
    color: #5ab8ff;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
    padding-top: 6px;
}
QFrame#Divider {
    background-color: #23407a;
    max-height: 1px;
    border: none;
}
QLabel {
    color: #d7e4ff;
}
QCheckBox {
    color: #d7e4ff;
    font-weight: 600;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #2f6fed;
    background-color: #0c1730;
}
QCheckBox::indicator:checked {
    background-color: #2f6fed;
}
QSpinBox, QComboBox {
    background-color: #101f42;
    color: #d7e4ff;
    border: 1px solid #2f6fed;
    border-radius: 5px;
    padding: 4px 6px;
}
QComboBox QAbstractItemView {
    background-color: #101f42;
    color: #d7e4ff;
    selection-background-color: #2f6fed;
}
QPushButton {
    background-color: #16295a;
    color: #d7e4ff;
    border: 1px solid #2f6fed;
    border-radius: 6px;
    padding: 7px 14px;
    font-weight: 700;
    letter-spacing: 1px;
}
QPushButton:hover {
    background-color: #1f3968;
    border: 1px solid #6fd3ff;
}
QPushButton#SpawnButton {
    background-color: #b0202f;
    border: 1px solid #ff4d5e;
    color: #ffe3e6;
}
QPushButton#SpawnButton:hover {
    background-color: #d1283a;
    border: 1px solid #ff8a94;
}
"""


def asset(name):
    return os.path.join(ASSETS_DIR, name)


class StaticOverlay(QWidget):
    """rahmenloses vollbild-overlay. je nach phase kein/leichtes/volles
    rotes static, plus das aktuelle bild (ggf zitternd) und das stopp-
    schild. meldet mausbewegung per callback solang wir "zuhoeren"."""

    def __init__(self):
        super().__init__(None, Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setAttribute(Qt.WA_TranslucentBackground)  # ohne static soll der screen durchscheinen
        self.setGeometry(QApplication.primaryScreen().geometry())
        self.setMouseTracking(True)
        self.setCursor(Qt.BlankCursor)

        self.idle_pix = QPixmap(asset("idle.png"))
        self.attack_pix = QPixmap(asset("attack.png"))
        self.stop_pix = QPixmap(asset("stop_sign.png"))

        self._current_image = None
        self._image_rect = QRect()
        self._show_stop = False

        self._noise = None
        self._static_opacity = 0.0
        self._noise_timer = QTimer(self)
        self._noise_timer.timeout.connect(self._regen_noise)
        self._noise_timer.start(180)  # nicht schneller, sonst wirds ein stroboskop
        self._regen_noise()

        self._last_mouse_pos = None
        self._movement_callback = None

        # zittern fuers idle bild (position + bissl rotation)
        self._wobble = False
        self._wobble_dx = 0.0
        self._wobble_dy = 0.0
        self._wobble_angle = 0.0
        self._wobble_max_shift = WOBBLE_SHIFT_NORMAL
        self._wobble_max_angle = WOBBLE_ANGLE_NORMAL
        self._wobble_timer = QTimer(self)
        self._wobble_timer.timeout.connect(self._update_wobble)

    def _update_wobble(self):
        self._wobble_dx = random.uniform(-self._wobble_max_shift, self._wobble_max_shift)
        self._wobble_dy = random.uniform(-self._wobble_max_shift, self._wobble_max_shift)
        self._wobble_angle = random.uniform(-self._wobble_max_angle, self._wobble_max_angle)
        self.update()

    def _regen_noise(self):
        w, h = 160, 90
        buf = bytearray(os.urandom(w * h * 4))
        for i in range(0, len(buf), 4):
            red = buf[i + 2]
            buf[i] = 0                   # Blau -> 0
            buf[i + 1] = 0                # Gruen -> 0
            buf[i + 2] = max(red, 40)     # Rot, immer sichtbar
            buf[i + 3] = 255              # X/Alpha
        self._noise = QImage(bytes(buf), w, h, QImage.Format_RGB32)
        if self._static_opacity > 0:
            self.update()

    def set_static_opacity(self, opacity):
        self._static_opacity = opacity
        self.update()

    def set_image(self, pixmap, rect, wobble=False, intense=False):
        self._current_image = pixmap
        self._image_rect = rect
        self._wobble_max_shift = WOBBLE_SHIFT_INTENSE if intense else WOBBLE_SHIFT_NORMAL
        self._wobble_max_angle = WOBBLE_ANGLE_INTENSE if intense else WOBBLE_ANGLE_NORMAL
        if wobble and not self._wobble:
            self._wobble = True
            self._wobble_timer.start(70)  # ~14x/sek, anderer takt als das static
        elif not wobble and self._wobble:
            self._wobble = False
            self._wobble_timer.stop()
            self._wobble_dx = self._wobble_dy = self._wobble_angle = 0.0
        self.update()

    def set_stop_visible(self, visible):
        self._show_stop = visible
        self.update()

    def start_listening_for_movement(self, callback):
        self._last_mouse_pos = None
        self._movement_callback = callback

    def stop_listening_for_movement(self):
        self._movement_callback = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.SmoothPixmapTransform, False)

        if self._noise is not None and self._static_opacity > 0:
            painter.setOpacity(self._static_opacity)
            painter.drawImage(self.rect(), self._noise)
            painter.setOpacity(1.0)

        if self._current_image is not None:
            if self._wobble:
                painter.save()
                center = self._image_rect.center() + QPointF(self._wobble_dx, self._wobble_dy)
                painter.translate(center)
                painter.rotate(self._wobble_angle)
                painter.translate(-self._image_rect.center().x(), -self._image_rect.center().y())
                painter.drawPixmap(self._image_rect, self._current_image)
                painter.restore()
            else:
                painter.drawPixmap(self._image_rect, self._current_image)

        if self._show_stop:
            size = min(self.width(), self.height()) // 4
            rect = QRect(0, 0, size, size)
            rect.moveCenter(self.rect().center())
            painter.drawPixmap(rect, self.stop_pix)

    def mouseMoveEvent(self, event):
        if self._movement_callback is None:
            return
        pos = event.globalPos()
        if self._last_mouse_pos is None:
            self._last_mouse_pos = pos
            return
        delta = pos - self._last_mouse_pos
        if abs(delta.x()) + abs(delta.y()) > 3:
            cb, self._movement_callback = self._movement_callback, None
            cb()
        else:
            self._last_mouse_pos = pos

    def closeEvent(self, event):
        self._noise_timer.stop()
        self._wobble_timer.stop()
        super().closeEvent(event)


class A90Extension(Extension):

    def __init__(self, parent):
        super().__init__(parent)
        self.settings = QSettings("KritaFunPlugins", "A90Jumpscare")
        self.overlay = None
        self._sounds = {}  # filename -> QSoundEffect, wird wiederverwendet
        self._caught = False
        self._undo_remaining = 0
        self._undo_timer = QTimer()
        self._undo_timer.timeout.connect(self._undo_step)

        self._shake_qwin = None
        self._shake_steps = 0
        self._shake_was_fullscreen = False
        self._shake_was_maximized = False
        self._shake_original_geometry = None
        self._shake_center_x = 0
        self._shake_center_y = 0
        self._shake_amp_x = 0
        self._shake_amp_y = 0
        self._shake_timer = QTimer()
        self._shake_timer.timeout.connect(self._shake_step)

        self.schedule_timer = QTimer()
        self.schedule_timer.setSingleShot(True)
        self.schedule_timer.timeout.connect(self.trigger_encounter)

        self._admin_shortcut = None

    def setup(self):
        if self.settings.value("enabled", False, type=bool):
            self._schedule_next()

    def createActions(self, window):
        # kein menue mehr, stattdessen cheatcode: A dann 9 (nacheinander) oeffnet das panel
        qwin = window.qwindow()
        if qwin is not None:
            self._admin_shortcut = QShortcut(QKeySequence("A, 9"), qwin)
            self._admin_shortcut.setContext(Qt.ApplicationShortcut)
            self._admin_shortcut.activated.connect(self.open_admin_panel)

    def set_enabled(self, enabled):
        self.settings.setValue("enabled", enabled)
        if enabled:
            self._schedule_next()
        else:
            self.schedule_timer.stop()

    def _schedule_next(self):
        lo = self.settings.value("min_seconds", 60, type=int)
        hi = self.settings.value("max_seconds", 120, type=int)
        lo, hi = min(lo, hi), max(lo, hi)
        delay_ms = int(random.uniform(lo, hi) * 1000)
        self.schedule_timer.start(delay_ms)

    def open_admin_panel(self):
        lang = self.settings.value("language", LANG_DEFAULT, type=str)
        if lang not in TRANSLATIONS:
            lang = LANG_DEFAULT
        state = {"lang": lang}

        dialog = QDialog()
        dialog.setObjectName("AdminPanel")
        dialog.setWindowTitle("A-90 Admin Panel")
        dialog.setStyleSheet(ADMIN_PANEL_STYLE)
        dialog.setMinimumWidth(360)

        glow = QGraphicsDropShadowEffect(dialog)
        glow.setBlurRadius(45)
        glow.setOffset(0, 0)
        glow.setColor(QColor(47, 111, 237, 190))
        dialog.setGraphicsEffect(glow)

        root = QVBoxLayout(dialog)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(10)

        title = QLabel(tr(lang, "panel_title"))
        title.setObjectName("PanelTitle")
        title.setAlignment(Qt.AlignCenter)
        root.addWidget(title)

        # --- Sprache, ganz oben, damit man sofort umschalten kann ---
        lang_row = QHBoxLayout()
        lang_label = QLabel(tr(lang, "language_label"))
        lang_box = QComboBox()
        for code in LANG_ORDER:
            lang_box.addItem(LANG_NAMES[code], code)
        idx = lang_box.findData(lang)
        lang_box.setCurrentIndex(idx if idx >= 0 else 0)
        lang_row.addWidget(lang_label)
        lang_row.addWidget(lang_box, 1)
        root.addLayout(lang_row)

        def divider():
            line = QFrame()
            line.setObjectName("Divider")
            line.setFrameShape(QFrame.HLine)
            return line

        root.addWidget(divider())

        # --- Status (kein eigener Abschnitt mehr, keine Blink-Animation) ---
        enabled_check = QCheckBox(tr(lang, "enable_checkbox"))
        enabled_check.setChecked(self.settings.value("enabled", False, type=bool))
        root.addWidget(enabled_check)

        status_row = QHBoxLayout()
        status_row.setAlignment(Qt.AlignCenter)
        status_row.setSpacing(6)
        status_dot = QLabel("●")
        status_dot.setObjectName("StatusDot")
        status_text = QLabel()
        status_text.setObjectName("StatusText")
        status_row.addWidget(status_dot)
        status_row.addWidget(status_text)
        root.addLayout(status_row)

        def update_status():
            armed = enabled_check.isChecked()
            status_text.setText(tr(state["lang"], "status_armed" if armed else "status_standby"))
            status_dot.setStyleSheet(f"color: {'#5cff9d' if armed else '#4a5a80'};")

        enabled_check.stateChanged.connect(update_status)

        root.addWidget(divider())

        # --- Timing ---
        timing_label = QLabel(tr(lang, "section_timer"))
        timing_label.setObjectName("SectionLabel")
        root.addWidget(timing_label)

        timing_form = QFormLayout()
        min_spin = QSpinBox()
        min_spin.setRange(1, 3600)
        min_spin.setValue(self.settings.value("min_seconds", 60, type=int))
        max_spin = QSpinBox()
        max_spin.setRange(1, 3600)
        max_spin.setValue(self.settings.value("max_seconds", 120, type=int))
        min_row_label = QLabel(tr(lang, "min_seconds"))
        max_row_label = QLabel(tr(lang, "max_seconds"))
        timing_form.addRow(min_row_label, min_spin)
        timing_form.addRow(max_row_label, max_spin)
        root.addLayout(timing_form)

        # --- Strafe ---
        penalty_label = QLabel(tr(lang, "section_penalty"))
        penalty_label.setObjectName("SectionLabel")
        root.addWidget(penalty_label)

        penalty_box = QComboBox()
        current_penalty = self.settings.value("penalty", PENALTY_NONE, type=str)
        for value in PENALTY_KEYS:
            penalty_box.addItem(tr(lang, PENALTY_TEXT_KEY[value]), value)
        idx = penalty_box.findData(current_penalty)
        penalty_box.setCurrentIndex(idx if idx >= 0 else 0)
        root.addWidget(penalty_box)

        root.addWidget(divider())

        # --- Aktionen ---
        spawn_button = QPushButton(tr(lang, "spawn_button"))
        spawn_button.setObjectName("SpawnButton")
        spawn_button.clicked.connect(self.trigger_encounter)
        spawn_glow = QGraphicsDropShadowEffect(spawn_button)
        spawn_glow.setBlurRadius(25)
        spawn_glow.setOffset(0, 0)
        spawn_glow.setColor(QColor(255, 77, 94, 170))
        spawn_button.setGraphicsEffect(spawn_glow)
        root.addWidget(spawn_button)

        # eigene Ok/Cancel-Buttons statt QDialogButtonBox, damit die
        # Beschriftung der Sprachauswahl folgt statt der Qt-Systemsprache
        button_row = QHBoxLayout()
        button_row.addStretch(1)
        cancel_button = QPushButton(tr(lang, "cancel"))
        ok_button = QPushButton(tr(lang, "ok"))
        cancel_button.clicked.connect(dialog.reject)
        ok_button.clicked.connect(dialog.accept)
        button_row.addWidget(cancel_button)
        button_row.addWidget(ok_button)
        root.addLayout(button_row)

        # alles neu beschriften, wenn im Dropdown die Sprache gewechselt wird
        def retranslate(new_lang):
            state["lang"] = new_lang
            title.setText(tr(new_lang, "panel_title"))
            lang_label.setText(tr(new_lang, "language_label"))
            enabled_check.setText(tr(new_lang, "enable_checkbox"))
            update_status()
            timing_label.setText(tr(new_lang, "section_timer"))
            min_row_label.setText(tr(new_lang, "min_seconds"))
            max_row_label.setText(tr(new_lang, "max_seconds"))
            penalty_label.setText(tr(new_lang, "section_penalty"))
            for i, value in enumerate(PENALTY_KEYS):
                penalty_box.setItemText(i, tr(new_lang, PENALTY_TEXT_KEY[value]))
            spawn_button.setText(tr(new_lang, "spawn_button"))
            cancel_button.setText(tr(new_lang, "cancel"))
            ok_button.setText(tr(new_lang, "ok"))

        lang_box.currentIndexChanged.connect(lambda _i: retranslate(lang_box.currentData()))

        update_status()

        if dialog.exec_() == QDialog.Accepted:
            self.settings.setValue("language", lang_box.currentData())
            self.settings.setValue("min_seconds", min_spin.value())
            self.settings.setValue("max_seconds", max_spin.value())
            self.settings.setValue("penalty", penalty_box.currentData())
            self.set_enabled(enabled_check.isChecked())

    def _play_fallback(self, filename):
        """spielt die wav ohne qt ab, ueber bordmittel vom jeweiligen os.
        greift wenn QtMultimedia fehlt oder kein backend hat."""
        path = asset(filename)
        try:
            if sys.platform.startswith("win"):
                import winsound
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            elif sys.platform == "darwin":
                subprocess.Popen(["afplay", path],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                for player in ("paplay", "aplay", "ffplay"):
                    args = [player, path] if player != "ffplay" else \
                        [player, "-nodisp", "-autoexit", "-loglevel", "quiet", path]
                    try:
                        subprocess.Popen(args, stdout=subprocess.DEVNULL,
                                          stderr=subprocess.DEVNULL)
                        break
                    except FileNotFoundError:
                        continue
                else:
                    print(f"A-90 Plugin: kein Audio-Player gefunden fuer {filename}.")
        except Exception as e:
            print(f"A-90 Plugin: Fallback-Sound fehlgeschlagen ({filename}): {e}")

    def _play(self, filename):
        """spielt ne wav via QSoundEffect. objekte werden einmal angelegt
        und wiederverwendet. wenn das fehlschlaegt (meist stumm, ohne
        fehler), geht's automatisch auf den os-player."""
        if not os.path.exists(asset(filename)):
            print(f"A-90 Plugin: Sound-Datei fehlt: {asset(filename)}")
            return

        if not MULTIMEDIA_AVAILABLE:
            print("A-90 Plugin: QtMultimedia nicht verfuegbar, nutze Fallback-Player.")
            self._play_fallback(filename)
            return

        effect = self._sounds.get(filename)
        if effect is None:
            effect = QSoundEffect()
            effect.setSource(QUrl.fromLocalFile(asset(filename)))
            effect.setVolume(0.8)

            def _on_status_changed(eff=effect, fname=filename):
                if eff.status() == QSoundEffect.Error:
                    print(f"A-90 Plugin: QSoundEffect-Fehler bei {fname}, "
                          f"nutze Fallback-Player.")
                    self._play_fallback(fname)

            effect.statusChanged.connect(_on_status_changed)
            self._sounds[filename] = effect

        if effect.status() == QSoundEffect.Error:
            self._play_fallback(filename)  # backend eh schon kaputt, nicht nochmal versuchen
            return

        effect.play()

    def trigger_encounter(self):
        if self.overlay is not None:
            return

        self._caught = False
        self.overlay = StaticOverlay()
        self.overlay.showFullScreen()
        self.overlay.raise_()
        self.overlay.activateWindow()

        screen = QApplication.primaryScreen().geometry()
        size = int(min(screen.width(), screen.height()) * IDLE_SCREEN_FRACTION)
        scaled_idle = self.overlay.idle_pix.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)

        rand_x = random.randint(0, max(0, screen.width() - scaled_idle.width()))
        rand_y = random.randint(0, max(0, screen.height() - scaled_idle.height()))
        rect = QRect(rand_x, rand_y, scaled_idle.width(), scaled_idle.height())

        self.overlay.set_static_opacity(STATIC_OPACITY_IDLE)  # beim spawn selbst noch kein static
        self.overlay.set_image(scaled_idle, rect, wobble=True)
        self._play("on_screen.wav")

        QTimer.singleShot(SPAWN_PHASE_MS, lambda: self._move_to_center(scaled_idle))

    def _move_to_center(self, scaled_idle):
        if self.overlay is None:
            return
        screen = QApplication.primaryScreen().geometry()
        rect = QRect(0, 0, scaled_idle.width(), scaled_idle.height())
        rect.moveCenter(screen.center())

        self.overlay.set_static_opacity(STATIC_OPACITY_STOP)
        self.overlay.set_image(scaled_idle, rect, wobble=True)
        self.overlay.set_stop_visible(True)
        self._play("stop_right_there.wav")

        # schild ist schon da, bewegung zaehlt aber noch nicht - kurz zeit zum stillhalten
        QTimer.singleShot(CENTER_REACTION_MS, self._arm_movement_detection)

    def _arm_movement_detection(self):
        if self.overlay is None:
            return
        self.overlay.start_listening_for_movement(self._on_caught_moving)
        QTimer.singleShot(CENTER_ARMED_MS, self._hide_stop_sign)

    def _hide_stop_sign(self):
        if self.overlay is None:
            return
        self.overlay.stop_listening_for_movement()
        self.overlay.set_stop_visible(False)
        QTimer.singleShot(CENTER_AFTER_STOP_MS, self._encounter_survived)  # kurz danach alles weg

    def _on_caught_moving(self):
        if self.overlay is None:
            return
        self._caught = True
        screen = QApplication.primaryScreen().geometry()
        attack = self.overlay.attack_pix.scaled(
            ATTACK_IMAGE_SIZE, ATTACK_IMAGE_SIZE, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        rect = QRect(0, 0, attack.width(), attack.height())
        rect.moveCenter(screen.center())
        self.overlay.set_static_opacity(STATIC_OPACITY_ATTACK)
        self.overlay.set_stop_visible(False)
        self.overlay.set_image(attack, rect, wobble=True, intense=True)
        self._play("jumpscare.wav")

        QTimer.singleShot(500, lambda: self._grow_attack_image(screen))  # nach 0.5s wirds doppelt so gross
        QTimer.singleShot(JUMPSCARE_END_DELAY_MS, self._end_encounter)

        # shake faengt schon waehrend des schreis an, nicht erst danach
        if self.settings.value("penalty", PENALTY_NONE, type=str) == PENALTY_SHAKE:
            self._start_shake_krita_window()

    def _grow_attack_image(self, screen):
        if self.overlay is None:
            return
        size = ATTACK_IMAGE_SIZE * 2
        attack = self.overlay.attack_pix.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        rect = QRect(0, 0, attack.width(), attack.height())
        rect.moveCenter(screen.center())
        self.overlay.set_image(attack, rect, wobble=True, intense=True)

    def _encounter_survived(self):
        if self.overlay is None:
            return
        self.overlay.stop_listening_for_movement()
        self._end_encounter()

    def _end_encounter(self):
        if self.overlay is not None:
            self.overlay.close()
            self.overlay = None
        caught, self._caught = self._caught, False
        if caught:
            self._apply_penalty()
        if self.settings.value("enabled", False, type=bool):
            self._schedule_next()

    def _apply_penalty(self):
        penalty = self.settings.value("penalty", PENALTY_NONE, type=str)
        if penalty == PENALTY_CLOSE_KRITA:
            action = Krita.instance().action("file_quit")
            if action is not None:
                action.trigger()
            else:
                QApplication.instance().quit()
        elif penalty == PENALTY_UNDO5:
            self._undo_remaining = 5
            self._undo_timer.start(200)
        # shake laeuft schon (siehe _on_caught_moving), none macht eh nix

    def _undo_step(self):
        if self._undo_remaining <= 0:
            self._undo_timer.stop()
            return
        action = Krita.instance().action("edit_undo")
        if action is not None:
            action.trigger()
        self._undo_remaining -= 1
        if self._undo_remaining <= 0:
            self._undo_timer.stop()

    def _start_shake_krita_window(self):
        """holt krita kurz aus vollbild/maximiert, verkleinert und wackelt
        es ueber den bildschirm, dann zurueck in den alten zustand."""
        window = Krita.instance().activeWindow()
        qwin = window.qwindow() if window is not None else None
        if qwin is None or self._shake_qwin is not None:
            return

        screen = QApplication.primaryScreen().geometry()
        self._shake_qwin = qwin
        self._shake_was_fullscreen = qwin.isFullScreen()
        self._shake_was_maximized = qwin.isMaximized()
        self._shake_original_geometry = qwin.geometry()

        # fenster verkleinern, sonst wackelt's nur ein paar pixel im vollbild rum
        w = int(screen.width() * 0.6)
        h = int(screen.height() * 0.6)
        qwin.showNormal()
        qwin.resize(w, h)
        self._shake_center_x = screen.x() + (screen.width() - w) // 2
        self._shake_center_y = screen.y() + (screen.height() - h) // 2
        self._shake_amp_x = int(screen.width() * 0.18)
        self._shake_amp_y = int(screen.height() * 0.18)
        qwin.move(self._shake_center_x, self._shake_center_y)

        self._shake_steps = 60  # ~2.4s bei 40ms/schritt, laeuft laenger als der schrei
        self._shake_timer.start(40)

    def _shake_step(self):
        qwin = self._shake_qwin
        if qwin is None or self._shake_steps <= 0:
            self._shake_timer.stop()
            if qwin is not None:
                qwin.setGeometry(self._shake_original_geometry)
                if self._shake_was_fullscreen:
                    qwin.showFullScreen()
                elif self._shake_was_maximized:
                    qwin.showMaximized()
            self._shake_qwin = None
            return
        dx = random.randint(-self._shake_amp_x, self._shake_amp_x)
        dy = random.randint(-self._shake_amp_y, self._shake_amp_y)
        qwin.move(self._shake_center_x + dx, self._shake_center_y + dy)
        self._shake_steps -= 1
