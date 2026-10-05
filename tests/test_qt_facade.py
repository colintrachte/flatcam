import pytest
from appGUI.qt import QtCore, QtGui, QtWidgets, Qt, Signal, Slot, Property, QT_BINDING, get_binding, UNSUPPORTED_APIS


def test_facade_default_binding():
    assert get_binding() == "PyQt6"
    assert QT_BINDING == "PyQt6"


def test_facade_exports():
    assert QtCore is not None
    assert QtGui is not None
    assert QtWidgets is not None
    assert Qt is not None
    assert Signal is not None
    assert Slot is not None
    assert Property is not None


def test_signal_slot_on_qobject():
    class TestEmitter(QtCore.QObject):
        triggered = Signal(int, str)

        def __init__(self):
            super().__init__()
            self.received = None

        @Slot(int, str)
        def on_triggered(self, val, text):
            self.received = (val, text)

    emitter = TestEmitter()
    emitter.triggered.connect(emitter.on_triggered)
    emitter.triggered.emit(42, "hello")
    assert emitter.received == (42, "hello")


def test_unsupported_apis_documented():
    assert isinstance(UNSUPPORTED_APIS, tuple)
    assert len(UNSUPPORTED_APIS) > 0
    assert "sip" in UNSUPPORTED_APIS
    assert "shiboken6" in UNSUPPORTED_APIS


def test_migrated_columnar_flow_layout(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    _ = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from appGUI.ColumnarFlowLayout import ColumnarFlowLayout
    parent = QtWidgets.QWidget()
    layout = ColumnarFlowLayout(parent, margin=2, spacing=4)
    w1 = QtWidgets.QLabel("Item 1")
    w2 = QtWidgets.QLabel("Item 2")
    layout.addWidget(w1)
    layout.addWidget(w2)
    assert layout.count() == 2
    assert layout.itemAt(0).widget() == w1
    assert layout.itemAt(1).widget() == w2
    assert layout.spacing() == 4
    h = layout.heightForWidth(200)
    assert h >= 0


def test_migrated_startup_splash_instantiation(monkeypatch):
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    _ = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from appGUI.StartupSplash import StartupSplashScreen, CircuitBoardWidget
    cb = CircuitBoardWidget()
    assert cb is not None
    cb.set_failed(True)
    assert cb._failed is True
    splash = StartupSplashScreen()
    assert splash is not None
    splash.close()

