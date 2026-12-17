"""Behavioral regressions: physical SVG units, CSS coverage and map scope."""
import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('figure_check', ROOT/'scripts/check.py')
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
HEAD = '<svg xmlns="http://www.w3.org/2000/svg" width="90mm" height="50mm" viewBox="0 0 255.1181102362 141.7322834646">'
BASE = '<g font-family="Arial"><text id="panel" x="10" y="20" style="font-size:8px;font-weight:bold">a</text><text x="20" y="35" style="font-size:6px">Example</text></g>'


class SVGChecks(unittest.TestCase):
    def rows(self, content, head=HEAD, profile='none'):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/'figure.svg'; p.write_text(head+content+'</svg>')
            return {row['name']:row for row in check.check_svg(p, ['a'], rules=check.Rules(profile))}

    def test_baseline(self):
        self.assertTrue(all(row['status']=='PASS' for row in self.rows(BASE).values()))

    def test_scaled_text_fails(self):
        self.assertEqual(self.rows('<g transform="scale(.1)">'+BASE+'</g>')['font sizes']['status'], 'FAIL')

    def test_nested_transforms_cancel(self):
        rows = self.rows('<g transform="scale(.1)"><g transform="scale(10)">'+BASE+'</g></g>')
        self.assertEqual(rows['font sizes']['status'], 'PASS')

    def test_mm_inkscape_units(self):
        head = HEAD.replace('255.1181102362 141.7322834646', '90 50')
        body = BASE.replace('8px','2.822222px').replace('6px','2.116667px')
        self.assertEqual(self.rows(body,head)['font sizes']['status'], 'PASS')

    def test_absolute_font_units(self):
        head = HEAD.replace('255.1181102362 141.7322834646', '340.157480315 188.976377953')
        self.assertEqual(self.rows(BASE.replace('px','pt'),head)['font sizes']['status'], 'PASS')

    def test_parent_font_and_tspan(self):
        body = '<g style="font: 6px Arial"><text>body</text><text><tspan style="font: 700 8px Arial">a</tspan></text></g>'
        self.assertEqual(self.rows(body)['panel labels']['status'], 'PASS')

    def test_rgb_and_short_hex(self):
        for c in ('rgb(0,255,0)', 'rgb(0% 100% 0%)', '#0f0', 'rgba(0,255,0,.4)'):
            self.assertEqual(self.rows(BASE+f'<rect fill="{c}"/>')['colours']['status'], 'FAIL')

    def test_thin_line_and_scaled_line(self):
        for shape in ('<path stroke="black" stroke-width=".01"/>', '<g transform="scale(.1)"><path stroke="black" stroke-width="1"/></g>'):
            self.assertEqual(self.rows(BASE+shape)['SVG line widths']['status'], 'FAIL')

    def test_use_reference_checked(self):
        shape = '<defs><path id="line" stroke="black" stroke-width=".01"/></defs><use href="#line"/>'
        self.assertEqual(self.rows(BASE+shape)['SVG line widths']['status'], 'FAIL')

    def test_unknown_css_in_defs(self):
        rows = self.rows('<defs><style>.small {font-size:1px}</style></defs>'+BASE)
        self.assertEqual(rows['SVG coverage']['status'], 'NOT_CHECKED')

    def test_foreign_object_not_silently_accepted(self):
        self.assertEqual(self.rows(BASE+'<foreignObject/>')['SVG coverage']['status'], 'NOT_CHECKED')

    def test_raster_needs_manual_review(self):
        self.assertEqual(self.rows(BASE+'<image href="data:image/png;base64,AA"/>')['raster content']['status'], 'NOT_CHECKED')

    def test_gradient_unknown(self):
        self.assertEqual(self.rows(BASE+'<rect fill="url(#gradient)"/>')['colours']['status'], 'NOT_CHECKED')

    def test_map_scoped_to_data_fill(self):
        rules = check.Rules('none')
        c = next(c for c in rules.maps['sequential']['colors'] if c not in rules.allowed)
        rect = f'<rect fill="#{c}"/>'
        self.assertEqual(self.rows(BASE+rect)['colours']['status'],'FAIL')
        group = '<g data-zoya-cmap="sequential" data-zoya-vmin="0" data-zoya-vmax="1" data-zoya-norm="linear">'
        self.assertEqual(self.rows(BASE+group+rect+'</g>')['colours']['status'],'PASS')
        text = f'<text font-family="Arial" font-size="6px" fill="#{c}">label</text>'
        self.assertEqual(self.rows(BASE+group+text+'</g>')['colours']['status'],'FAIL')

    def test_invalid_map_contract(self):
        shape = '<g data-zoya-cmap="sequential" data-zoya-vmin="1" data-zoya-vmax="0" data-zoya-norm="linear"><rect/></g>'
        self.assertEqual(self.rows(BASE+shape)['colormap contract']['status'],'FAIL')

    def test_missing_file_nonzero(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.main(['/missing/figure.svg']),1)

    def test_empty_arguments_rejected(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            check.main([])
        self.assertEqual(cm.exception.code,2)

    def test_pdf_missing_dependency_not_pass(self):
        with patch.object(check.subprocess,'run',side_effect=FileNotFoundError('pdffonts')):
            self.assertEqual(check.check_pdf('figure.pdf')[0]['status'],'NOT_CHECKED')

    def test_pdf_embedding(self):
        value = 'name type encoding emb sub uni object ID\n----\nABC+ArialMT CID TrueType Identity-H yes yes yes 1 0\n'
        with patch.object(check.subprocess,'run',return_value=type('Result',(),{'returncode':0,'stdout':value})()):
            self.assertEqual(check.check_pdf('figure.pdf')[0]['status'],'PASS')
        with patch.object(check.subprocess,'run',return_value=type('Result',(),{'returncode':0,'stdout':value.replace('yes yes yes','no yes yes')})()):
            self.assertEqual(check.check_pdf('figure.pdf')[0]['status'],'FAIL')


if __name__ == '__main__':
    unittest.main()
