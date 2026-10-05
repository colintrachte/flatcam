from appCommon.preprocessor_utils import laser_preprocessor_name
from appCommon.tool_data import merge_tool_with_defaults


def test_general_database_tool_inherits_plugin_defaults_without_mutating_inputs():
    defaults = {'tools_cutout_margin': 0.2, 'tools_cutout_gapsize': 1.0}
    tool = {'name': 'laser', 'tooldia': 0.08, 'data': {'tool_target': 0, 'tools_mill_tool_shape': 6}}

    merged = merge_tool_with_defaults(defaults, tool)

    assert merged['data']['tools_cutout_margin'] == 0.2
    assert merged['data']['tools_cutout_gapsize'] == 1.0
    assert merged['data']['tools_mill_tool_shape'] == 6
    assert 'tools_cutout_margin' not in tool['data']


def test_database_values_override_plugin_defaults():
    merged = merge_tool_with_defaults({'tools_ncc_overlap': 10}, {'data': {'tools_ncc_overlap': 25}})

    assert merged['data']['tools_ncc_overlap'] == 25


def test_klipper_geometry_configuration_selects_klipper_laser():
    assert laser_preprocessor_name('Klipper') == 'Klipper_laser'
    assert laser_preprocessor_name('GRBL_laser') == 'GRBL_laser'
    assert laser_preprocessor_name('default') == 'default_laser'
