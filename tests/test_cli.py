import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from src.cli import main

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_committed_example_is_reproducible(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(main([str(ROOT / 'data' / 'synthetic.json')]), 0)
        self.assertEqual(json.loads(output.getvalue()), json.loads((ROOT / 'reports' / 'example-output.json').read_text()))

    def test_invalid_input_fails_without_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / 'invalid.json'
            fixture.write_text('{invalid')
            output, error = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
                self.assertEqual(main([str(fixture)]), 2)
            self.assertEqual(output.getvalue(), '')
            self.assertIn('Assessment rejected:', error.getvalue())
