"""Left navigation. Emits the page name and does not call business code."""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QButtonGroup, QLabel, QPushButton, QVBoxLayout, QWidget

from ui.theme import COLORS, FONT_FAMILY


class Sidebar(QWidget):
    page_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAutoFillBackground(True)
        self.setStyleSheet(
            "background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1, "
            f"stop:0 {COLORS['brand-navy']}, stop:1 {COLORS['brand-purple']}); border-radius: 20px;"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 20, 16, 16)
        layout.setSpacing(6)
        logo = QLabel("号码工作台")
        logo.setStyleSheet(
            f"color: {COLORS['on-primary']}; font-family: '{FONT_FAMILY}'; font-size: 18px; font-weight: 600; background: transparent;"
        )
        layout.addWidget(logo)
        caption = QLabel("NOTION")
        caption.setStyleSheet(
            f"color: {COLORS['stone']}; font-family: '{FONT_FAMILY}'; font-size: 11px; letter-spacing: 1px; background: transparent;"
        )
        layout.addWidget(caption)
        layout.addSpacing(16)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        for name in ("仪表板", "质量校验", "库匹配", "事务恢复", "设置"):
            button = QPushButton(name)
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setStyleSheet(
                f"""
                QPushButton {{
                    text-align: left; padding: 8px 12px; border: none; border-radius: 8px;
                    color: {COLORS['stone']}; background: transparent;
                    font-family: '{FONT_FAMILY}'; font-size: 14px;
                }}
                QPushButton:hover {{ background: {COLORS['brand-navy-mid']}; color: white; }}
                QPushButton:checked {{ background: {COLORS['primary']}; color: {COLORS['on-primary']}; font-weight: 600; }}
                """
            )
            button.clicked.connect(lambda _checked=False, page=name: self.page_changed.emit(page))
            self._group.addButton(button)
            layout.addWidget(button)
        layout.addStretch()
        self._group.buttons()[0].setChecked(True)
        self._origin = None

    def mousePressEvent(self, event):
        from PyQt6.QtWidgets import QPushButton
        target = self.childAt(event.position().toPoint())
        if event.button() == Qt.MouseButton.LeftButton and not isinstance(target, QPushButton):
            self._origin = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
        else:
            self._origin = None
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._origin is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._origin)
        super().mouseMoveEvent(event)
