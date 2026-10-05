from io import StringIO
from types import SimpleNamespace

from appCommon.gcode_utils import resolve_gcode_bookends
from appObjects.CNCJobObject import CNCJobObject


class FakeTextArea:
    def __init__(self, value):
        self.value = value

    def get_value(self):
        return self.value


class FakeCheckBox:
    def __init__(self, value=False):
        self.value = value

    def blockSignals(self, _blocked):  # noqa: N802
        return False

    def set_value(self, value):
        self.value = value

    def get_value(self):
        return self.value


def test_omitted_bookends_use_preferences():
    options = {'cncjob_prepend': 'HOME', 'cncjob_append': 'LASER_OFF'}

    assert resolve_gcode_bookends(options) == ('HOME', 'LASER_OFF')


def test_explicit_empty_bookends_disable_preferences():
    options = {'cncjob_prepend': 'HOME', 'cncjob_append': 'LASER_OFF'}

    assert resolve_gcode_bookends(options, '', '') == ('', '')


def test_per_job_bookends_override_preferences_independently():
    options = {'cncjob_prepend': 'GLOBAL_START', 'cncjob_append': 'GLOBAL_END'}

    assert resolve_gcode_bookends(options, 'JOB_START', None) == ('JOB_START', 'GLOBAL_END')


def test_apply_bookends_enables_nonempty_job_snippets():
    updated = []
    job = SimpleNamespace(
        ui=SimpleNamespace(
            prepend_text=FakeTextArea('HOME'),
            append_text=FakeTextArea('M5'),
            snippets_cb=FakeCheckBox(),
        ),
        on_update_source_file=lambda: updated.append(True),
    )

    CNCJobObject.on_apply_bookends(job)

    assert job.prepend_snippet == 'HOME'
    assert job.append_snippet == 'M5'
    assert job.ui.snippets_cb.get_value() is True
    assert updated == [True]


def test_disabling_bookends_rebuilds_with_explicit_empty_values():
    exported = []
    job = SimpleNamespace(
        ui=SimpleNamespace(snippets_cb=FakeCheckBox(False)),
        prepend_snippet='HOME',
        append_snippet='M5',
        export_gcode=lambda **kwargs: exported.append(kwargs) or StringIO('BODY'),
        app=SimpleNamespace(
            should_we_save=False,
            inform=SimpleNamespace(emit=lambda _message: None),
        ),
    )

    CNCJobObject.on_update_source_file(job)

    assert exported == [{'preamble': '', 'postamble': '', 'to_file': True}]
    assert job.source_file == 'BODY'
    assert job.snippets_enabled is False
    assert job.app.should_we_save is True
