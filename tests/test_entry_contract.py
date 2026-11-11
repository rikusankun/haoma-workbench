"""Behavior contract for the process entry. main() is no longer AST-frozen."""
import sys

import pytest

import customer_number_processor_single as app


def test_help_and_unknown_command(monkeypatch, capsys):
    monkeypatch.setattr(sys, 'argv', ['workbench', 'help'])
    assert app._dispatch_console() == 0
    assert 'normalize' in capsys.readouterr().out

    monkeypatch.setattr(sys, 'argv', ['workbench', 'no-such-command'])
    assert app._dispatch_console() == 2


def test_normalize_contract(tmp_path, monkeypatch, capsys):
    source = tmp_path / 'in.txt'
    source.write_text('2125551234\n', encoding='utf-8')
    output = tmp_path / 'out.txt'
    monkeypatch.setattr(sys, 'argv', ['workbench', 'normalize', str(source), str(output)])
    assert app._dispatch_console() == 0
    assert output.read_text(encoding='utf-8').strip() == '12125551234'


def test_main_without_arguments_calls_launch_gui(monkeypatch):
    called = []
    monkeypatch.setattr(sys, 'argv', ['workbench'])
    monkeypatch.setattr(app, 'launch_gui', lambda: called.append(True))
    app.main()
    assert called == [True]


def test_main_with_arguments_does_not_open_gui(monkeypatch, capsys):
    called = []
    monkeypatch.setattr(sys, 'argv', ['workbench', 'help'])
    monkeypatch.setattr(app, 'launch_gui', lambda: called.append(True))
    with pytest.raises(SystemExit) as raised:
        app.main()
    assert raised.value.code == 0
    assert called == []
    assert 'normalize' in capsys.readouterr().out
