import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from src.chunker import chunk_text, main, split_sentences


class SplitSentencesTest(unittest.TestCase):
    def test_splits_on_terminal_punctuation(self):
        self.assertEqual(split_sentences('One. Two! Three?'), ['One.', 'Two!', 'Three?'])

    def test_collapses_whitespace(self):
        self.assertEqual(split_sentences('  One.   Two.  '), ['One.', 'Two.'])

    def test_empty_text_has_no_sentences(self):
        self.assertEqual(split_sentences('   '), [])


class ChunkTextTest(unittest.TestCase):
    def test_empty_text_has_no_chunks(self):
        self.assertEqual(chunk_text('   ', size=20, overlap=5), [])

    def test_chunks_stay_within_size(self):
        text = 'Alpha one. Beta two. Gamma three. Delta four. Epsilon five.'
        chunks = chunk_text(text, size=30, overlap=10)
        self.assertTrue(chunks)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 30)

    def test_overlap_repeats_trailing_sentence(self):
        chunks = chunk_text('One. Two. Three. Four. Five.', size=12, overlap=5)
        self.assertGreaterEqual(len(chunks), 2)
        self.assertTrue(chunks[1].startswith('Two.'))

    def test_long_sentence_is_split(self):
        text = ('word ' * 30) + 'end.'
        chunks = chunk_text(text, size=20, overlap=5)
        self.assertGreater(len(chunks), 1)
        for chunk in chunks:
            self.assertLessEqual(len(chunk), 20)

    def test_rejects_bad_size(self):
        with self.assertRaises(ValueError):
            chunk_text('Text.', size=0, overlap=0)

    def test_rejects_bad_overlap(self):
        with self.assertRaises(ValueError):
            chunk_text('Text.', size=10, overlap=10)


class CliTest(unittest.TestCase):
    def test_cli_prints_chunks(self):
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

    def test_cli_rejects_bad_overlap(self):
        with self.assertRaises(SystemExit):
            main(['notes.txt', '--size', '10', '--overlap', '10'])


if __name__ == '__main__':
    unittest.main()
