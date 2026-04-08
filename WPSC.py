import sys
import subprocess
import re
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QComboBox,
                               QGridLayout, QHBoxLayout, QPushButton, QMessageBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

# ── Power setting GUIDs ──────────────────────────────────────────────
SUB_BUTTONS = "4f971e89-eebd-4455-a8de-9e59040e7347"

SETTINGS = {
    "power_button": "7648efa3-dd9c-4e3e-b566-50f929386280",
    "sleep_button": "96996bc0-ad50-47ec-923b-6f41874dd9eb",
    "lid_close":    "5ca83367-6e45-459f-a27b-476b1d01c936",
}

# Display text  →  powercfg index  (power / sleep / lid all use same map)
VALUE_MAP = {
    "Do nothing": 0,
    "Sleep":      1,
    "Hibernate":  2,
    "Shutdown":   3,
}
INDEX_MAP = {v: k for k, v in VALUE_MAP.items()}


# ── Helper functions ─────────────────────────────────────────────────
def _unhide_setting(setting_guid):
    """Remove the ATTRIB_HIDE flag so powercfg -q can see the setting."""
    try:
        subprocess.run(
            ["powercfg", "-attributes", SUB_BUTTONS, setting_guid, "-ATTRIB_HIDE"],
            capture_output=True, timeout=10,
        )
    except Exception:
        pass


def query_setting(setting_guid):
    """Return (dc_value, ac_value) for a power-button / lid setting."""
    _unhide_setting(setting_guid)
    try:
        result = subprocess.run(
            ["powercfg", "-q", "SCHEME_CURRENT", SUB_BUTTONS, setting_guid],
            capture_output=True, text=True, timeout=10,
        )
        ac = re.search(r"Current AC Power Setting Index:\s*0x([0-9a-fA-F]+)", result.stdout)
        dc = re.search(r"Current DC Power Setting Index:\s*0x([0-9a-fA-F]+)", result.stdout)
        return (int(dc.group(1), 16) if dc else 0,
                int(ac.group(1), 16) if ac else 0)
    except Exception:
        return 0, 0


def apply_setting(setting_guid, dc_value, ac_value):
    """Write AC / DC indices for a single power setting."""
    subprocess.run(
        ["powercfg", "-setdcvalueindex", "SCHEME_CURRENT",
         SUB_BUTTONS, setting_guid, str(dc_value)],
        capture_output=True, timeout=10,
    )
    subprocess.run(
        ["powercfg", "-setacvalueindex", "SCHEME_CURRENT",
         SUB_BUTTONS, setting_guid, str(ac_value)],
        capture_output=True, timeout=10,
    )


# ── GUI ──────────────────────────────────────────────────────────────
class PowerSettingsGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("System Settings")
        self.combos = {}          # key → (cb_battery, cb_plugged)

        layout = QGridLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setHorizontalSpacing(24)
        layout.setVerticalSpacing(24)

        options = ["Do nothing", "Shutdown", "Sleep", "Hibernate"]

        # ── Column headers ───────────────────────────────────────────
        bat_layout = QHBoxLayout()
        bat_layout.setContentsMargins(0, 0, 0, 10)
        bat_icon = QLabel("🔋")
        bat_icon.setFont(QFont("Segoe UI", 16))
        bat_text = QLabel("On battery")
        bat_text.setFont(QFont("Segoe UI", 10, QFont.Bold))
        bat_text.setStyleSheet("color: #64748B;")
        bat_layout.addWidget(bat_icon)
        bat_layout.addWidget(bat_text)
        bat_layout.setAlignment(Qt.AlignLeft)
        layout.addLayout(bat_layout, 0, 2)

        plug_layout = QHBoxLayout()
        plug_layout.setContentsMargins(0, 0, 0, 10)
        plug_icon = QLabel("🔌")
        plug_icon.setFont(QFont("Segoe UI", 16))
        plug_text = QLabel("Plugged in")
        plug_text.setFont(QFont("Segoe UI", 10, QFont.Bold))
        plug_text.setStyleSheet("color: #64748B;")
        plug_layout.addWidget(plug_icon)
        plug_layout.addWidget(plug_text)
        plug_layout.setAlignment(Qt.AlignLeft)
        layout.addLayout(plug_layout, 0, 3)

        # ── Row factory ──────────────────────────────────────────────
        def create_row(row, icon, text, setting_key, default_val):
            icon_lbl = QLabel(icon)
            icon_lbl.setFont(QFont("Segoe UI", 16))
            icon_lbl.setAlignment(Qt.AlignCenter)
            layout.addWidget(icon_lbl, row, 0)

            text_lbl = QLabel(text)
            text_lbl.setFont(QFont("Segoe UI", 10))
            layout.addWidget(text_lbl, row, 1)

            cb_bat = QComboBox()
            cb_bat.addItems(options)
            cb_bat.setCurrentText(default_val)
            cb_bat.setMinimumWidth(180)
            layout.addWidget(cb_bat, row, 2)

            cb_plug = QComboBox()
            cb_plug.addItems(options)
            cb_plug.setCurrentText(default_val)
            cb_plug.setMinimumWidth(180)
            layout.addWidget(cb_plug, row, 3)

            self.combos[setting_key] = (cb_bat, cb_plug)

        create_row(1, "⏻", "When I press the power button:", "power_button", "Do nothing")
        create_row(2, "🌙", "When I press the sleep button:", "sleep_button", "Do nothing")
        create_row(3, "💻", "When I close the lid:",          "lid_close",    "Do nothing")

        # ── Save button ──────────────────────────────────────────────
        save_btn = QPushButton("Save")
        save_btn.setObjectName("saveButton")
        save_btn.setMinimumHeight(40)
        save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn, 4, 2, 1, 2)

        self.setLayout(layout)

        # Load current OS values into the dropdowns
        self.load_settings()

        self.adjustSize()
        self.setFixedSize(self.size())

    # ── Backend ──────────────────────────────────────────────────────
    def load_settings(self):
        """Read current power-button / lid settings from Windows."""
        for key, guid in SETTINGS.items():
            dc_val, ac_val = query_setting(guid)
            cb_bat, cb_plug = self.combos[key]
            if dc_val in INDEX_MAP:
                cb_bat.setCurrentText(INDEX_MAP[dc_val])
            if ac_val in INDEX_MAP:
                cb_plug.setCurrentText(INDEX_MAP[ac_val])

    def save_settings(self):
        """Write all dropdown values back to the active power scheme."""
        try:
            for key, guid in SETTINGS.items():
                cb_bat, cb_plug = self.combos[key]
                dc = VALUE_MAP.get(cb_bat.currentText(), 0)
                ac = VALUE_MAP.get(cb_plug.currentText(), 0)
                apply_setting(guid, dc, ac)

            # Activate the scheme so changes take effect immediately
            subprocess.run(
                ["powercfg", "-setactive", "SCHEME_CURRENT"],
                capture_output=True, timeout=10,
            )
            QMessageBox.information(self, "Success",
                                    "Power settings have been saved successfully.")
        except Exception as e:
            QMessageBox.critical(self, "Error",
                                 f"Failed to save settings:\n{e}\n\n"
                                 "Try running the app as Administrator.")


# ── Entry point ──────────────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    modern_style = """
        QWidget {
            background-color: #FAFAFA;
            color: #1E293B;
            font-family: "Segoe UI", sans-serif;
        }
        QLabel {
            background-color: transparent;
        }
        QComboBox {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            padding: 8px 14px;
            font-size: 13px;
            color: #334155;
        }
        QComboBox:hover {
            border: 1px solid #CBD5E1;
            background-color: #F8FAFC;
        }
        QComboBox:focus {
            border: 1px solid #3B82F6;
        }
        QComboBox::drop-down {
            border: none;
            width: 32px;
        }
        QComboBox::down-arrow {
            image: none;
            border-left: 4px solid transparent;
            border-right: 4px solid transparent;
            border-top: 5px solid #94A3B8;
            margin-right: 12px;
            margin-top: 2px;
        }
        QComboBox::down-arrow:hover {
            border-top: 5px solid #475569;
        }
        QComboBox QAbstractItemView {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 6px;
            selection-background-color: #EFF6FF;
            selection-color: #1D4ED8;
            outline: none;
        }
        QComboBox QAbstractItemView::item {
            padding: 8px 12px;
            min-height: 24px;
        }
        QPushButton#saveButton {
            background-color: #3B82F6;
            color: #FFFFFF;
            border: none;
            border-radius: 8px;
            padding: 10px 24px;
            font-size: 13px;
            font-weight: bold;
        }
        QPushButton#saveButton:hover {
            background-color: #2563EB;
        }
        QPushButton#saveButton:pressed {
            background-color: #1D4ED8;
        }
    """
    app.setStyleSheet(modern_style)

    window = PowerSettingsGUI()
    window.show()
    sys.exit(app.exec())
