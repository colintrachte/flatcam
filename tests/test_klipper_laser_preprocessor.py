import pytest

from flatcam_core.machine import ToolpathParams
from preprocessors.Klipper_laser import Klipper_laser


def params(**changes):
    laser_values = {
        'laser_on_code': changes.pop('laser_on_code', 'M03'),
        'laser_min_power': changes.pop('laser_min_power', 0),
    }
    values = ToolpathParams(extra=laser_values, **changes)
    values.pp_geometry_name = 'Klipper_laser'
    return values.to_attrdict()


def test_start_code_leaves_controller_setup_to_editable_bookends():
    gcode = Klipper_laser().start_code(params())

    assert gcode == ''


def test_rejects_inch_projects():
    with pytest.raises(ValueError, match=r'metric \(MM\) projects only'):
        Klipper_laser().start_code(params(units='IN'))


def test_uses_klipper_style_motion_and_normalized_laser_macros():
    preprocessor = Klipper_laser()
    values = params(
        laser_on_code='M03', spindlespeed=30, laser_min_power=0,
        feedrate=300, z_feedrate=60, feedrate_rapid=1500,
        fr_decimals=2, coords_decimals=2,
        x=-29.62, y=18.87,
    )

    assert preprocessor.rapid_code(values) == 'G1 F1500.00\nG1 X-29.62 Y18.87'
    assert preprocessor.linear_code(values) == 'G1 X-29.62 Y18.87'
    assert preprocessor.z_feedrate_code(values) == 'G1 F60.00'
    assert preprocessor.feedrate_code(values) == 'G1 F300.00'
    assert preprocessor.down_code(values) == 'M3 S30.00'
    assert preprocessor.lift_code(values) == 'M5'
    assert preprocessor.spindle_stop_code(values) == 'M5'
