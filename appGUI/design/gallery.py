"""
Standalone Component Gallery showcasing FlatCAM frontend design primitives.

Displays SectionCard, ActionButton, FieldRow, StatusBadge, and EmptyState
across light and dark themes and density variations.

Run standalone via:
    python -m appGUI.design.gallery
"""

import sys
from appGUI.qt import QtWidgets, QtCore
from appGUI.design.components import SectionCard, ActionButton, FieldRow, StatusBadge, EmptyState
from appGUI.design.tokens import get_token


class ComponentGallery(QtWidgets.QMainWindow):
    """Interactive preview gallery for FlatCAM token-backed design primitives."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("FlatCAM Design Component Gallery")
        self.resize(800, 700)

        self.current_theme = "dark"
        self.current_density = "comfortable"

        central = QtWidgets.QWidget(self)
        self.setCentralWidget(central)
        self.main_layout = QtWidgets.QVBoxLayout(central)

        # Controls bar
        ctrl_bar = QtWidgets.QHBoxLayout()
        ctrl_bar.addWidget(QtWidgets.QLabel("Theme:"))
        self.theme_combo = QtWidgets.QComboBox()
        self.theme_combo.addItems(["dark", "light"])
        self.theme_combo.currentTextChanged.connect(self.on_theme_changed)
        ctrl_bar.addWidget(self.theme_combo)

        ctrl_bar.addWidget(QtWidgets.QLabel("Density:"))
        self.density_combo = QtWidgets.QComboBox()
        self.density_combo.addItems(["comfortable", "compact"])
        self.density_combo.currentTextChanged.connect(self.on_density_changed)
        ctrl_bar.addWidget(self.density_combo)

        ctrl_bar.addStretch()
        self.main_layout.addLayout(ctrl_bar)

        # Scroll area for component showcase
        scroll = QtWidgets.QScrollArea(self)
        scroll.setWidgetResizable(True)
        self.showcase = QtWidgets.QWidget()
        self.showcase_layout = QtWidgets.QVBoxLayout(self.showcase)
        scroll.setWidget(self.showcase)
        self.main_layout.addWidget(scroll)

        self.build_gallery()

    def build_gallery(self):
        # Clear previous
        while self.showcase_layout.count():
            item = self.showcase_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        theme = self.current_theme
        density = self.current_density

        # 1. Action Buttons
        btn_card = SectionCard(title="Action Buttons", theme=theme, density=density)
        btn_row = QtWidgets.QHBoxLayout()
        btn_row.addWidget(ActionButton("Primary Action", variant="primary", theme=theme, density=density))
        btn_row.addWidget(ActionButton("Secondary Action", variant="secondary", theme=theme, density=density))
        btn_row.addWidget(ActionButton("Danger Action", variant="danger", theme=theme, density=density))
        btn_row.addWidget(ActionButton("Ghost Action", variant="ghost", theme=theme, density=density))
        btn_card.content_layout.addLayout(btn_row)
        self.showcase_layout.addWidget(btn_card)

        # 2. Status Badges
        badge_card = SectionCard(title="Status Badges", theme=theme, density=density)
        badge_row = QtWidgets.QHBoxLayout()
        badge_row.addWidget(StatusBadge("Success: Done", status="success", theme=theme))
        badge_row.addWidget(StatusBadge("Warning: Low Feed", status="warning", theme=theme))
        badge_row.addWidget(StatusBadge("Danger: Error", status="danger", theme=theme))
        badge_row.addWidget(StatusBadge("Info: Processing", status="info", theme=theme))
        badge_row.addWidget(StatusBadge("Neutral: Idle", status="neutral", theme=theme))
        badge_card.content_layout.addLayout(badge_row)
        self.showcase_layout.addWidget(badge_card)

        # 3. Form Field Rows
        form_card = SectionCard(title="Form Field Rows", theme=theme, density=density)
        spinner = QtWidgets.QDoubleSpinBox()
        spinner.setValue(0.15)
        form_card.content_layout.addWidget(
            FieldRow("Tool Diameter", spinner, unit_text="mm", theme=theme, density=density)
        )
        combo = QtWidgets.QComboBox()
        combo.addItems(["Climb", "Conventional"])
        form_card.content_layout.addWidget(
            FieldRow("Milling Type", combo, theme=theme, density=density)
        )
        self.showcase_layout.addWidget(form_card)

        # 4. Empty State
        empty_card = SectionCard(title="Empty State", theme=theme, density=density)
        empty = EmptyState(
            title="No Gerber Selected",
            description="Open or select a Gerber layer to configure isolation routing.",
            action_text="Open Gerber...",
            theme=theme
        )
        empty_card.content_layout.addWidget(empty)
        self.showcase_layout.addWidget(empty_card)

        self.showcase_layout.addStretch()

        # Update background
        bg = get_token("surface_primary", theme)
        self.setStyleSheet(f"background-color: {bg};")

    def on_theme_changed(self, val):
        self.current_theme = val
        self.build_gallery()

    def on_density_changed(self, val):
        self.current_density = val
        self.build_gallery()


def main():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    gallery = ComponentGallery()
    gallery.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
