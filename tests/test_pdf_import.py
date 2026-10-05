import pytest
import pikepdf
from pikepdf import Pdf, parse_content_stream
from appParsers.ParsePDF import PdfParser
from packaging.version import Version



def test_pikepdf_version():
    assert Version(pikepdf.__version__) >= Version("10.8.0")


def test_pikepdf_parse_content_stream_and_pdf_parser(tmp_path):
    pdf_path = tmp_path / "test_layers.pdf"

    pdf = Pdf.new()
    page = pdf.add_blank_page(page_size=(300, 300))
    stream_lines = [
        b"0 0 0 RG",
        b"1 w",
        b"20 20 m",
        b"100 20 l",
        b"100 100 l",
        b"20 100 l",
        b"h",
        b"S",
        b"10 10 m",
        b"50 50 l",
        b"S"
    ]
    page.Contents = pdf.make_stream(b"\n".join(stream_lines))
    pdf.save(pdf_path)

    with Pdf.open(pdf_path) as opened_pdf:
        assert len(opened_pdf.pages) == 1
        page0 = opened_pdf.pages[0]

        decomp_file = ""
        for operands, command in parse_content_stream(page0):
            line = ""
            for op in operands:
                try:
                    line += str(op) + " "
                except Exception:
                    pass
            line += str(command)
            decomp_file += line + "\n"

    assert "20 20 m" in decomp_file
    assert "100 20 l" in decomp_file
    assert "h" in decomp_file
    assert "S" in decomp_file

    parser = PdfParser(units="MM", resolution=64, abort=False)
    parsed = parser.parse_pdf(pdf_content=decomp_file)

    assert isinstance(parsed, dict)
    assert len(parsed) > 0
    layer1 = parsed[1]
    assert len(layer1) > 0
