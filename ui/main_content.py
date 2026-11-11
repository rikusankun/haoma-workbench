"""Right-hand dashboard. Buttons are inert until the window connects them."""
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QGraphicsDropShadowEffect,
    QComboBox,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from ui.stat_card import StatCard
from ui.theme import COLORS, FONT_FAMILY

_CARDS = (
    ("结构错误", "card-tint-rose", "invalid_format"),
    ("重复", "brand-purple-300", "duplicates"),
    ("NPA/NXX", "card-tint-lavender", "invalid_npanxx"),
    ("有效", "card-tint-mint", "valid_numbers"),
)


class MainContent(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAutoFillBackground(True)
        self.setStyleSheet(
            f"background-color: {COLORS['canvas']}; border-radius: 15px;"
        )
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(18)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(10, 21, 48, 28))
        self.setGraphicsEffect(shadow)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(16)
        self.heading = QLabel("仪表板")
        self.heading.setStyleSheet(
            f"color: {COLORS['ink']}; font-family: '{FONT_FAMILY}'; font-size: 22px; font-weight: 600; background: transparent;"
        )
        layout.addWidget(self.heading)

        tools = QHBoxLayout()
        tools.setSpacing(8)
        self.pick_button = QPushButton("选择文件")
        self.start_button = QPushButton("开始处理")
        for button, primary in ((self.pick_button, False), (self.start_button, True)):
            button.setStyleSheet(self._button_qss(primary))
        self.encoding_combo = QComboBox()
        self.encoding_combo.setStyleSheet(
            f"QComboBox {{ background: {COLORS['surface']}; border: 1px solid {COLORS['hairline-strong']}; "
            f"border-radius: 8px; padding: 6px 10px; color: {COLORS['ink']}; font-family: '{FONT_FAMILY}'; }}"
        )
        self.path_label = QLabel("尚未选择源文件")
        self.path_label.setStyleSheet(
            f"color: {COLORS['slate']}; font-family: '{FONT_FAMILY}'; font-size: 13px; background: transparent;"
        )
        tools.addWidget(self.pick_button)
        tools.addWidget(self.encoding_combo)
        tools.addWidget(self.start_button)
        tools.addWidget(self.path_label, 1)
        layout.addLayout(tools)

        grid = QGridLayout()
        grid.setSpacing(12)
        self.cards = {}
        for index, (title, tint, field) in enumerate(_CARDS):
            card = StatCard(title, COLORS[tint])
            self.cards[field] = card
            grid.addWidget(card, index // 2, index % 2)
        layout.addLayout(grid)

        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setPlaceholderText("日志")
        self.log_view.setStyleSheet(
            f"QTextEdit {{ background: {COLORS['surface']}; border: 1px solid {COLORS['hairline']}; "
            f"border-radius: 12px; color: {COLORS['charcoal']}; font-family: '{FONT_FAMILY}'; font-size: 13px; }}"
        )
        layout.addWidget(self.log_view, 1)
        self.status_label = QLabel("")
        self.status_label.setStyleSheet(
            f"color: {COLORS['slate']}; font-family: '{FONT_FAMILY}'; font-size: 12px; background: transparent;"
        )
        layout.addWidget(self.status_label)

    def update_cards(self, stats: dict) -> None:
        for field, card in self.cards.items():
            if field in stats:
                card.set_value(int(stats[field]))

    def append_log(self, text: str) -> None:
        self.log_view.append(str(text))

    def set_status(self, text: str) -> None:
        self.status_label.setText(text)

    def set_page(self, name: str) -> None:
        self.heading.setText(name)

    @staticmethod
    def _button_qss(primary: bool) -> str:
        if primary:
            return (
                f"QPushButton {{ background: {COLORS['primary']}; color: {COLORS['on-primary']}; "
                f"border: none; border-radius: 8px; padding: 10px 18px; font-family: '{FONT_FAMILY}'; font-size: 14px; }}"
                f"QPushButton:pressed {{ background: {COLORS['primary-pressed']}; }}"
            )
        return (
            f"QPushButton {{ background: transparent; color: {COLORS['ink']}; "
            f"border: 1px solid {COLORS['hairline-strong']}; border-radius: 8px; padding: 10px 18px; "
            f"font-family: '{FONT_FAMILY}'; font-size: 14px; }}"
        )
