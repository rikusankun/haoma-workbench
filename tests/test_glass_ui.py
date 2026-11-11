"""Notion shell smoke tests. No event loop."""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "windows")

import pytest
from PyQt6.QtWidgets import QApplication

import customer_number_processor_single as app
from ui.glass_window import _precheck_libraries
from ui.stat_card import StatCard
from ui.theme import COLORS


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def test_stat_card_uses_design_tint(qapp):
    card = StatCard("有效", COLORS["card-tint-mint"])
    card.set_value(1280)
    assert card.value_label.text() == "1,280"
    assert COLORS["card-tint-mint"] in card.styleSheet()


def test_wrapper_updates_notion_cards_and_log(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(app, "_LOG_DIR", str(tmp_path))
    window = app.MainUI()
    stats = {
        "file": "in.txt",
        "total_lines": 10,
        "valid_numbers": 6,
        "invalid_format": 1,
        "invalid_npanxx": 2,
        "duplicates": 1,
        "validity_rate": 60.0,
    }
    window.verify_tab.verify_panel._show_statistics(stats)
    cards = window._notion.cards
    assert cards["invalid_format"].value_label.text() == "1"
    assert cards["duplicates"].value_label.text() == "1"
    assert cards["invalid_npanxx"].value_label.text() == "2"
    assert cards["valid_numbers"].value_label.text() == "6"
    assert "格式错误" in window.verify_tab.verify_panel.verify_text.toPlainText()
    window.processing_tab._log("包装仍写原日志")
    assert "包装仍写原日志" in window.processing_tab.log_text.toPlainText()
    assert "包装仍写原日志" in window._notion.log_view.toPlainText()
    window.close()


def test_wrapper_does_not_swallow_exceptions(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(app, "_LOG_DIR", str(tmp_path))
    window = app.MainUI()
    with pytest.raises(KeyError):
        window.verify_tab.verify_panel._show_statistics({})
    assert window._notion.cards["valid_numbers"].value_label.text() == "0"
    window.close()


def test_empty_libraries_log_a_warning(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(app, "_LOG_DIR", str(tmp_path))
    window = app.MainUI()
    for edit in window.processing_tab.category_files.values():
        edit.setText("")
    _precheck_libraries("", "", "", window.processing_tab._log)
    text = window.processing_tab.log_text.toPlainText()
    assert "[警告] 三个分类库均未指定，本次处理将不会剔除任何号码，直接输出源文件！" in text
    window.close()
