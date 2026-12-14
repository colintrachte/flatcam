from flatcam_core import AppContextFacade


def test_valid_empty_kicad_gerber_is_preserved(tmp_path, ctx):
    source = tmp_path / 'empty-adhesive.gbr'
    source.write_text(
        '%TF.FileFunction,Glue,Top*%\n'
        '%FSLAX46Y46*%\n'
        '%MOMM*%\n'
        '%LPD*%\n'
        'G01*\n'
        'M02*\n'
    )
    gerber = AppContextFacade(ctx).make_gerber()

    result = gerber.parse_file(source)

    assert result is None
    assert gerber.is_empty()
    assert gerber.bounds() == (0, 0, 0, 0)
