"""
Reusable token-backed frontend component primitives for FlatCAM.

Provides accessible, density-aware, theme-aware UI building blocks:
- SectionCard: Grouped surface container with header
- ActionButton: Primary, secondary, danger, and ghost buttons
- FieldRow: Accessible labeled form field row with buddy linking
- StatusBadge: Semantic status chips (success, warning, danger, info, neutral)
- EmptyState: Placeholder surface for empty collections or views
"""

from typing import Optional, Literal
from appGUI.qt import QtWidgets, QtGui, QtCore
from appGUI.design.tokens import get_token

ThemeType = Literal["light", "dark"]
DensityType = Literal["compact", "comfortable"]


class SectionCard(QtWidgets.QFrame):
    """Grouped surface container with rounded corners, subtle border, and optional header."""

    def __init__(
        self,
        title: Optional[str] = None,
        parent: Optional[QtWidgets.QWidget] = None,
        theme: ThemeType = "dark",
        density: DensityType = "comfortable",
    ):
        super().__init__(parent)
        self.theme = theme
        self.density = density
        self._title = title

        self.setObjectName("SectionCard")
        if title:
            self.setAccessibleName(title)

        self.root_layout = QtWidgets.QVBoxLayout(self)
        pad = get_token("space_sm" if density == "compact" else "space_md", theme)
        self.root_layout.setContentsMargins(pad, pad, pad, pad)
        self.root_layout.setSpacing(get_token("space_xs" if density == "compact" else "space_sm", theme))

        if title:
            self.header_label = QtWidgets.QLabel(title, self)
            self.header_label.setObjectName("SectionCardHeader")
            self.header_label.setAccessibleName(f"{title} heading")
            self.root_layout.addWidget(self.header_label)
        else:
            self.header_label = None

        self.content_widget = QtWidgets.QWidget(self)
        self.content_layout = QtWidgets.QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(get_token("space_xs" if density == "compact" else "space_sm", theme))
        self.root_layout.addWidget(self.content_widget)

        self.apply_theme(theme, density)

    def add_widget(self, widget: QtWidgets.QWidget):
        self.content_layout.addWidget(widget)

    def apply_theme(self, theme: ThemeType, density: Optional[DensityType] = None):
        self.theme = theme
        if density:
            self.density = density

        bg = get_token("surface_secondary", theme)
        border = get_token("border_subtle", theme)
        radius = get_token("radius_md", theme)
        text_color = get_token("text_primary", theme)
        font_size = get_token("font_size_md" if self.density == "compact" else "font_size_lg", theme)

        self.setStyleSheet(
            f"#SectionCard {{"
            f"  background-color: {bg};"
            f"  border: 1px solid {border};"
            f"  border-radius: {radius}px;"
            f"}}"
        )
        if self.header_label:
            self.header_label.setStyleSheet(
                f"#SectionCardHeader {{"
                f"  color: {text_color};"
                f"  font-size: {font_size}px;"
                f"  font-weight: bold;"
                f"}}"
            )


class ActionButton(QtWidgets.QPushButton):
    """Token-backed accessible action button with multiple visual variants."""

    def __init__(
        self,
        text: str = "",
        parent: Optional[QtWidgets.QWidget] = None,
        variant: Literal["primary", "secondary", "danger", "ghost"] = "secondary",
        theme: ThemeType = "dark",
        density: DensityType = "comfortable",
    ):
        super().__init__(text, parent)
        self.variant = variant
        self.theme = theme
        self.density = density
        self.setAccessibleName(text)
        self.apply_theme(theme, density)

    def apply_theme(self, theme: ThemeType, density: Optional[DensityType] = None):
        self.theme = theme
        if density:
            self.density = density

        radius = get_token("radius_md", theme)
        font_size = get_token("font_size_sm" if self.density == "compact" else "font_size_md", theme)
        min_height = get_token("row_height_compact" if self.density == "compact" else "row_height_comfortable", theme)
        pad_x = get_token("space_sm" if self.density == "compact" else "space_md", theme)
        focus_ring = get_token("focus_ring", theme)

        if self.variant == "primary":
            bg = get_token("accent_primary", theme)
            bg_hover = get_token("accent_hover", theme)
            bg_active = get_token("accent_active", theme)
            text_color = get_token("text_inverse", theme)
            border = "none"
        elif self.variant == "danger":
            bg = get_token("danger", theme)
            bg_hover = "#b91c1c"
            bg_active = "#991b1b"
            text_color = get_token("text_inverse", theme)
            border = "none"
        elif self.variant == "ghost":
            bg = "transparent"
            bg_hover = get_token("surface_secondary", theme)
            bg_active = get_token("surface_tertiary", theme)
            text_color = get_token("text_primary", theme)
            border = "none"
        else:  # secondary
            bg = get_token("surface_secondary", theme)
            bg_hover = get_token("surface_tertiary", theme)
            bg_active = get_token("border_default", theme)
            text_color = get_token("text_primary", theme)
            border = f"1px solid {get_token('border_default', theme)}"

        self.setStyleSheet(
            f"QPushButton {{"
            f"  background-color: {bg};"
            f"  color: {text_color};"
            f"  border: {border};"
            f"  border-radius: {radius}px;"
            f"  font-size: {font_size}px;"
            f"  min-height: {min_height}px;"
            f"  padding: 0 {pad_x}px;"
            f"}}"
            f"QPushButton:hover {{"
            f"  background-color: {bg_hover};"
            f"}}"
            f"QPushButton:pressed {{"
            f"  background-color: {bg_active};"
            f"}}"
            f"QPushButton:focus {{"
            f"  border: 2px solid {focus_ring};"
            f"}}"
            f"QPushButton:disabled {{"
            f"  opacity: 0.5;"
            f"  color: {get_token('text_muted', theme)};"
            f"}}"
        )


class FieldRow(QtWidgets.QWidget):
    """Accessible labeled field row pairing a text label to an input widget with buddy linking."""

    def __init__(
        self,
        label_text: str,
        control_widget: QtWidgets.QWidget,
        unit_text: Optional[str] = None,
        parent: Optional[QtWidgets.QWidget] = None,
        theme: ThemeType = "dark",
        density: DensityType = "comfortable",
    ):
        super().__init__(parent)
        self.theme = theme
        self.density = density
        self.control_widget = control_widget

        self.layout = QtWidgets.QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(get_token("space_sm", theme))

        self.label = QtWidgets.QLabel(label_text, self)
        self.label.setBuddy(control_widget)
        self.setAccessibleName(label_text)
        self.layout.addWidget(self.label, 1)

        self.layout.addWidget(control_widget, 2)

        if unit_text:
            self.unit_label = QtWidgets.QLabel(unit_text, self)
            self.unit_label.setAccessibleName(f"units {unit_text}")
            self.layout.addWidget(self.unit_label, 0)
        else:
            self.unit_label = None

        self.apply_theme(theme, density)

    def apply_theme(self, theme: ThemeType, density: Optional[DensityType] = None):
        self.theme = theme
        if density:
            self.density = density

        min_height = get_token("row_height_compact" if self.density == "compact" else "row_height_comfortable", theme)
        self.setMinimumHeight(min_height)

        text_sec = get_token("text_secondary", theme)
        text_muted = get_token("text_muted", theme)
        font_size = get_token("font_size_sm" if self.density == "compact" else "font_size_md", theme)

        self.label.setStyleSheet(f"color: {text_sec}; font-size: {font_size}px;")
        if self.unit_label:
            self.unit_label.setStyleSheet(f"color: {text_muted}; font-size: {font_size}px;")


class StatusBadge(QtWidgets.QLabel):
    """Compact semantic status chip indicating state."""

    def __init__(
        self,
        text: str,
        status: Literal["success", "warning", "danger", "info", "neutral"] = "neutral",
        parent: Optional[QtWidgets.QWidget] = None,
        theme: ThemeType = "dark",
    ):
        super().__init__(text, parent)
        self.status = status
        self.theme = theme
        self.setAccessibleName(f"Status: {text}")
        self.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.apply_theme(theme)

    def apply_theme(self, theme: ThemeType):
        self.theme = theme
        radius = get_token("radius_full", theme)
        font_size = get_token("font_size_xs", theme)

        if self.status == "success":
            bg = get_token("success_surface", theme)
            color = get_token("success_text", theme)
        elif self.status == "warning":
            bg = get_token("warning_surface", theme)
            color = get_token("warning_text", theme)
        elif self.status == "danger":
            bg = get_token("danger_surface", theme)
            color = get_token("danger_text", theme)
        elif self.status == "info":
            bg = get_token("info_surface", theme)
            color = get_token("info_text", theme)
        else:  # neutral
            bg = get_token("surface_tertiary", theme)
            color = get_token("text_secondary", theme)

        self.setStyleSheet(
            f"QLabel {{"
            f"  background-color: {bg};"
            f"  color: {color};"
            f"  border-radius: {radius}px;"
            f"  font-size: {font_size}px;"
            f"  font-weight: bold;"
            f"  padding: 2px 8px;"
            f"}}"
        )


class EmptyState(QtWidgets.QFrame):
    """Placeholder view shown when a list, canvas, or selection is empty."""

    def __init__(
        self,
        title: str,
        description: str,
        action_text: Optional[str] = None,
        on_action: Optional[QtCore.pyqtBoundSignal] = None,
        parent: Optional[QtWidgets.QWidget] = None,
        theme: ThemeType = "dark",
    ):
        super().__init__(parent)
        self.theme = theme
        self.setAccessibleName(f"{title}: {description}")

        layout = QtWidgets.QVBoxLayout(self)
        layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        pad = get_token("space_xl", theme)
        layout.setContentsMargins(pad, pad, pad, pad)
        layout.setSpacing(get_token("space_sm", theme))

        self.title_label = QtWidgets.QLabel(title, self)
        self.title_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)

        self.desc_label = QtWidgets.QLabel(description, self)
        self.desc_label.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.desc_label.setWordWrap(True)

        layout.addWidget(self.title_label)
        layout.addWidget(self.desc_label)

        if action_text:
            self.action_btn = ActionButton(action_text, self, variant="primary", theme=theme)
            if on_action:
                self.action_btn.clicked.connect(on_action)
            layout.addWidget(self.action_btn, alignment=QtCore.Qt.AlignmentFlag.AlignCenter)
        else:
            self.action_btn = None

        self.apply_theme(theme)

    def apply_theme(self, theme: ThemeType):
        self.theme = theme
        title_color = get_token("text_primary", theme)
        desc_color = get_token("text_muted", theme)
        title_size = get_token("font_size_lg", theme)
        desc_size = get_token("font_size_md", theme)

        self.title_label.setStyleSheet(f"color: {title_color}; font-size: {title_size}px; font-weight: bold;")
        self.desc_label.setStyleSheet(f"color: {desc_color}; font-size: {desc_size}px;")
        if self.action_btn:
            self.action_btn.apply_theme(theme)
