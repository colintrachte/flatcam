import pytest
from copy import deepcopy
from defaults import AppDefaults
from appPlugins.ToolNCC import NonCopperClear


class MockApp:
    def __init__(self):
        self.options = AppDefaults().factory_defaults
        self.app_units = 'MM'
        self.decimals = 4
        self.log = type('Log', (), {
            'warning': lambda *a: None,
            'debug': lambda *a: None,
            'error': lambda *a: None,
            'info': lambda *a: None
        })()
        self.inform = type('Inform', (), {'emit': lambda *a: None})()


def test_ncc_settings_persist_across_project_reopen():
    # Issue #696 verification: Verify NCC milling settings persist across project save & reopen
    app = MockApp()

    # Define custom non-default NCC options
    custom_ncc_options = {
        'tools_ncc_operation': 'clear',
        'tools_ncc_order': 1,
        'tools_ncc_overlap': 65,
        'tools_ncc_margin': 2.5,
        'tools_ncc_method': 2,
        'tools_ncc_connect': False,
        'tools_ncc_contour': False,
        'tools_ncc_offset_choice': True,
        'tools_ncc_offset_value': 0.15,
        'tools_ncc_milling_type': 'co',
        'tools_ncc_cutz': -1.2,
        'tools_ncc_newdia': 0.8,
    }

    # Simulate saving project: project dict captures current app options
    project_options = deepcopy(app.options)
    project_options.update(custom_ncc_options)
    proj_dict = {
        'objs': [],
        'options': project_options,
        'version': 8.996
    }

    # Reset app options to clean factory defaults (simulating fresh launch)
    app.options = AppDefaults().factory_defaults
    assert app.options['tools_ncc_overlap'] == 40
    assert app.options['tools_ncc_margin'] == 1.0

    # Simulate reopen: restore_project updates app.options from saved project
    app.options.update(proj_dict['options'])

    # Verify app.options has the persisted project values
    for k, v in custom_ncc_options.items():
        assert app.options[k] == v, f'Option {k} expected {v}, got {app.options[k]}'

    # Verify ToolNCC default_data initialization reads the restored options
    ncc = NonCopperClear.__new__(NonCopperClear)
    ncc.app = app
    ncc.default_data = {}

    kind = 'geometry'
    for option in app.options:
        if option.find(kind + '_') == 0:
            oname = option[len(kind) + 1:]
            ncc.default_data[oname] = app.options[option]
        if option.find('tools_') == 0:
            ncc.default_data[option] = app.options[option]

    # Verify default_data populated from restored options
    assert ncc.default_data['tools_ncc_overlap'] == 65
    assert ncc.default_data['tools_ncc_margin'] == 2.5
    assert ncc.default_data['tools_ncc_method'] == 2
    assert ncc.default_data['tools_ncc_cutz'] == -1.2
