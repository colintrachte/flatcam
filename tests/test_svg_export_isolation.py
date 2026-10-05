import pytest
from unittest.mock import MagicMock
from shapely import Polygon
from camlib import Geometry


def test_svg_export_preserves_inner_and_outer_passes():
    app = MagicMock()
    app.app_units = "MM"
    app.options = {"geometry_paths_only": False}
    Geometry.app = app

    geo = Geometry()
    geo.kind = "geometry"
    geo.multigeo = False

    # Inner pass and outer pass (concentric polygons)
    inner_pass = Polygon([(0, 0), (10, 0), (10, 10), (0, 10)])
    outer_pass = Polygon([(-2, -2), (12, -2), (12, 12), (-2, 12)])

    geo.solid_geometry = [inner_pass, outer_pass]

    svg_str = geo.export_svg()

    # The SVG output must contain geometry elements for both passes
    assert svg_str is not None
    assert len(svg_str) > 0
    # Both sets of coordinates must appear in the SVG
    assert "10.0" in svg_str
    assert "12.0" in svg_str
    # In unary_union, the result had only 1 polygon path.
    # In GeometryCollection, both polygon paths are rendered.
    assert svg_str.count("<path") >= 2 or svg_str.count("<polygon") >= 2 or (svg_str.count("<g") >= 1 and "10.0" in svg_str and "12.0" in svg_str)
