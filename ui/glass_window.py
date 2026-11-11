"""Notion-styled shell. The previous central widget stays alive underneath, covered by this face."""
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QHBoxLayout, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from ui.main_content import MainContent
from ui.sidebar import Sidebar
from ui.theme import COLORS, FONT_FAMILY


class _Face(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("notionFace")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAutoFillBackground(True)
        self.setStyleSheet(
            "QWidget#notionFace { background-color: rgba(255, 255, 255, 240); border-radius: 24px; }"
        )
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        self.sidebar = Sidebar()
        self.sidebar.setFixedWidth(220)
        layout.addWidget(self.sidebar)
        column = QVBoxLayout()
        column.setContentsMargins(8, 0, 8, 8)
        top = QHBoxLayout()
        top.addStretch()
        close = QPushButton("关闭")
        close.setStyleSheet(
            f"QPushButton {{ color: {COLORS['slate']}; background: {COLORS['surface']}; "
            f"border: 1px solid {COLORS['hairline']}; border-radius: 8px; padding: 6px 12px; "
            f"font-family: '{FONT_FAMILY}'; }}"
        )
        close.clicked.connect(lambda: self.window().close())
        top.addWidget(close)
        column.addLayout(top)
        self.content = MainContent()
        column.addWidget(self.content, 1)
        layout.addLayout(column, 1)
        self._origin = None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.childAt(event.position().toPoint()) is None:
            self._origin = event.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
        else:
            self._origin = None
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._origin is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.window().move(event.globalPosition().toPoint() - self._origin)
        super().mouseMoveEvent(event)


def _precheck_libraries(valid: str, invalid: str, opened: str, log) -> None:
    """Read-only warning. Does not decide whether processing continues."""
    paths = (
        ("有效触达库", valid),
        ("无效触达库", invalid),
        ("已开客库", opened),
    )
    missing = [name for name, path in paths if not str(path).strip()]
    if len(missing) == 3:
        log("[警告] 三个分类库均未指定，本次处理将不会剔除任何号码，直接输出源文件！")
        return
    for name in missing:
        log(f"[警告] 未指定“{name}”路径，本次处理将【不会】剔除该库的号码！")


def install_glass(window) -> None:
    legacy = window.takeCentralWidget()
    legacy.hide()
    window.processing_tab.hide()
    window.verify_tab.hide()
    window._legacy_ui = legacy
    face = _Face()
    face.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
    holder = QWidget()
    holder.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    holder.setAutoFillBackground(True)
    holder.setStyleSheet("background-color: #F7F7F7;")
    outer = QVBoxLayout(holder)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.addWidget(face)
    window.setCentralWidget(holder)
    window._notion = face.content
    content = face.content

    source = window.processing_tab.encoding_combo
    content.encoding_combo.blockSignals(True)
    for index in range(source.count()):
        content.encoding_combo.addItem(source.itemText(index), source.itemData(index))
    content.encoding_combo.blockSignals(False)

    content.pick_button.clicked.connect(window.processing_tab.select_source_file)

    def start_with_precheck() -> None:
        files = window.processing_tab.category_files
        _precheck_libraries(
            files['valid_customers.txt'].text(),
            files['invalid_customers.txt'].text(),
            files['opened_customers.txt'].text(),
            window.processing_tab._log,
        )
        window.processing_tab.start_processing()

    content.start_button.clicked.connect(start_with_precheck)

    def sync_encoding(_index: int) -> None:
        data = content.encoding_combo.currentData()
        for combo in (window.processing_tab.encoding_combo, window.verify_tab.encoding_combo):
            found = combo.findData(data)
            if found >= 0:
                combo.setCurrentIndex(found)

    content.encoding_combo.currentIndexChanged.connect(sync_encoding)
    face.sidebar.page_changed.connect(content.set_page)

    tab = window.processing_tab
    original_log = tab._log

    def wrapped_log(msg, _orig=original_log):
        _orig(msg)
        content.append_log(msg)

    tab._log = wrapped_log
    for worker in list(getattr(tab, "_workers", ())):
        signal = getattr(worker, "log", None)
        if signal is not None:
            signal.connect(lambda msg: content.append_log(msg))

    panel = window.verify_tab.verify_panel
    original_stats = panel._show_statistics

    def wrapped_stats(stats, _orig=original_stats):
        _orig(stats)
        content.update_cards(stats)

    panel._show_statistics = wrapped_stats

    def sync_status() -> None:
        content.set_status(window.statusBar().currentMessage())
        path = window.processing_tab.source_path_edit.text().strip()
        content.path_label.setText(path or "尚未选择源文件")

    timer = QTimer(window)
    timer.setInterval(500)
    timer.timeout.connect(sync_status)
    timer.start()
    window._glass_status_timer = timer
    sync_status()
    window.setWindowFlags(window.windowFlags() | Qt.WindowType.FramelessWindowHint)
    window.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)
    window.setStyleSheet("QMainWindow { background-color: #F7F7F7; }")
    window.menuBar().hide()
    window.statusBar().hide()
