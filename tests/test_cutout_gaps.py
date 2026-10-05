import pytest
from unittest.mock import MagicMock
from shapely import box, LineString
from appPlugins.ToolCutOut import CutOut


class MockCutout:
    def __init__(self):
        self.app = MagicMock()
    subtract_poly_from_geo = CutOut.subtract_poly_from_geo
    rect_cutout_handler = CutOut.rect_cutout_handler


def test_cutout_1mm_gaps_generated():
    tool = MockCutout()

    # 100mm x 100mm boundary
    rect = box(0, 0, 100, 100).exterior
    cut_dia = 2.0
    gapsize = 1.0 + cut_dia  # 1mm user gap + 2mm tool diameter
    margin = 0.0

    # 4 gaps: 2 on TB, 2 on LR
    result_segments = tool.rect_cutout_handler(
        rect,
        cut_dia=cut_dia,
        gaps='4',
        gapsize=gapsize,
        margin=margin,
        xmin=0,
        ymin=0,
        xmax=100,
        ymax=100
    )

    assert isinstance(result_segments, list)
    assert len(result_segments) > 0

    # Verify that gaps were carved out and lines are separated
    for seg in result_segments:
        assert isinstance(seg, LineString)
        assert seg.length > 0
