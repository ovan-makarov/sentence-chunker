# sentence-chunker

Split long text into overlapping chunks on sentence boundaries. Each chunk stays within the requested character size, and the splitter starts a new chunk at a sentence edge whenever one fits.

    python -m src.chunker notes.txt --size 1200 --overlap 150

Chunks print to stdout separated by `---`. The overlap value repeats a trailing portion of the previous chunk when it fits, so adjacent chunks retain context.

The command accepts UTF-8 text files and writes only to standard output. Use `--overlap 0` to disable repetition.

The test suite uses the standard library `unittest` runner.
