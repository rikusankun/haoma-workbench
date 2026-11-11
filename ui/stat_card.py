"""Metric card. Display only."""
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import QLabel, QVBoxLayout, QWidget

from ui.theme import COLORS, FONT_FAMILY, VALUE


class StatCard(QWidget):
    def __init__(self, title: str, tint: str, parent=None):
        super().__init__(parent)
        self._tint = tint
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAutoFillBackground(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._paint(tint)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        heading = QLabel(title)
        heading.setStyleSheet(
            f"color: {COLORS['slate']}; font-family: '{FONT_FAMILY}'; font-size: 13px; background: transparent; border: none;"
        )
        layout.addWidget(heading)
        self.value_label = QLabel("0")
        self.value_label.setStyleSheet(
            f"color: {COLORS['ink']}; font-family: '{FONT_FAMILY}'; font-size: {VALUE}px; font-weight: 600; background: transparent; border: none;"
        )
        layout.addWidget(self.value_label)

    def _paint(self, color: str) -> None:
        self.setStyleSheet(
            f"background-color: {color}; border: 1px solid {COLORS['hairline']}; border-radius: 16px;"
        )

    def enterEvent(self, event):
        self._paint(QColor(self._tint).lighter(108).name())
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._paint(self._tint)
        super().leaveEvent(event)

    def set_value(self, value: int) -> None:
        self.value_label.setText(f"{int(value):,}")
