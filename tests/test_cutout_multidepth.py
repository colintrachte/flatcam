import re
import pytest
from shapely.geometry import LineString, LinearRing
import camlib
from preprocessors.default import default


class MockExcAreas:
    def travel_coordinates(self, *args, **kwargs):
        return []


class MockApp:
    def __init__(self):
        self.log = type('Log', (), {
            'warning': lambda *a: None,
            'debug': lambda *a: None,
            'error': lambda *a: None,
            'info': lambda *a: None
        })()
        self.options = {
            'tools_mill_f_plunge': 300,
            'cncjob_coords_type': 'G90',
            'tools_mill_optimization_type': '0',
            'tools_mill_search_time': 1,
            'cncjob_steps_per_circle': 64
        }
        self.exc_areas = MockExcAreas()
        self.abort_flag = False
        self.decimals = 4


def setup_cnc_job(z_cut, z_depthpercut):
    cnc = object.__new__(camlib.CNCjob)
    app = MockApp()
    cnc.app = app
    pp = default()
    cnc.pp_geometry = pp
    cnc.z_cut = z_cut
    cnc.z_depthpercut = z_depthpercut
    cnc.feedrate = 120
    cnc.z_feedrate = 60
    cnc.feedrate_rapid = 1000
    cnc.spindlespeed = 10000
    cnc.coords_decimals = 4
    cnc.fr_decimals = 2
    cnc.dwell = False
    cnc.dwelltime = 1
    cnc.spindledelay = 0
    cnc.seg_x = 0
    cnc.seg_y = 0
    cnc.special_feedrate = None
    cnc._bed_skew_x = 0
    cnc._bed_skew_y = 0
    cnc._bed_offset_x = 0
    cnc._bed_offset_y = 0
    cnc.z_move = 2.0
    cnc.x = 0
    cnc.y = 0
    return cnc, pp


def extract_z_cuts(gcode_str):
    return [float(m) for m in re.findall(r'G01\s+Z(-?\d+\.?\d*)', gcode_str)]


def test_multidepth_even_division():
    # Issue #591 investigation: verify multi-depth cutout passes evenly divide total depth
    cnc, pp = setup_cnc_job(z_cut=-1.5, z_depthpercut=0.5)
    line = LineString([(0, 0), (20, 0), (20, 20), (0, 20)])
    gc, _ = cnc.create_gcode_multi_pass(
        line, cdia=1.0, extracut=False, extracut_length=0.1, tolerance=0.001, postproc=pp, z_move=2.0
    )
    z_cuts = extract_z_cuts(gc)
    assert z_cuts == [-0.5, -1.0, -1.5], f'Expected [-0.5, -1.0, -1.5], got {z_cuts}'


def test_multidepth_with_remainder():
    # When z_depthpercut does not divide z_cut evenly, final pass must cap exactly at z_cut
    cnc, pp = setup_cnc_job(z_cut=-1.6, z_depthpercut=0.5)
    line = LineString([(0, 0), (20, 0), (20, 20), (0, 20)])
    gc, _ = cnc.create_gcode_multi_pass(
        line, cdia=1.0, extracut=False, extracut_length=0.1, tolerance=0.001, postproc=pp, z_move=2.0
    )
    z_cuts = extract_z_cuts(gc)
    assert z_cuts == [-0.5, -1.0, -1.5, -1.6], f'Expected [-0.5, -1.0, -1.5, -1.6], got {z_cuts}'


def test_multidepth_depthpercut_larger_than_zcut():
    # When depthpercut >= abs(z_cut), only a single pass at z_cut should be executed
    cnc, pp = setup_cnc_job(z_cut=-1.0, z_depthpercut=2.0)
    line = LineString([(0, 0), (10, 0)])
    gc, _ = cnc.create_gcode_multi_pass(
        line, cdia=1.0, extracut=False, extracut_length=0.1, tolerance=0.001, postproc=pp, z_move=2.0
    )
    z_cuts = extract_z_cuts(gc)
    assert z_cuts == [-1.0], f'Expected [-1.0], got {z_cuts}'


def test_multidepth_closed_loop_ring():
    # LinearRing loops must visit all depth levels down to z_cut
    cnc, pp = setup_cnc_job(z_cut=-1.5, z_depthpercut=0.5)
    ring = LinearRing([(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)])
    gc, _ = cnc.create_gcode_multi_pass(
        ring, cdia=1.0, extracut=False, extracut_length=0.1, tolerance=0.001, postproc=pp, z_move=2.0
    )
    z_cuts = extract_z_cuts(gc)
    assert z_cuts == [-0.5, -1.0, -1.5], f'Expected [-0.5, -1.0, -1.5], got {z_cuts}'
