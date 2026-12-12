import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.chunker import main


class CliOutputTest(unittest.TestCase):
    def test_prints_separator_between_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'notes.txt'
            path.write_text('One. Two. Three.', encoding='utf-8')
            output = io.StringIO()
            with redirect_stdout(output):
                code = main([str(path), '--size', '10', '--overlap', '3'])
        self.assertEqual(code, 0)
        rendered = output.getvalue()
        self.assertIn('One. Two.', rendered)
        self.assertIn('---', rendered)

    def test_rejects_overlap_not_smaller_than_size(self):
        with self.assertRaises(SystemExit):
            main(['notes.txt', '--size', '10', '--overlap', '10'])


if __name__ == '__main__':
    unittest.main()
