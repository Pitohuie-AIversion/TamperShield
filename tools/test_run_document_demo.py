"""CLI input checks use only empty fixtures, without OCR or report generation."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.run_document_demo import EXIT_OUTPUT_BLOCKED, discover_inputs, main


class DemoInputTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pdf = self.root / "scan.PDF"
        self.doc = self.root / "source.Docx"
        self.pdf.touch()
        self.doc.touch()

    def test_discovery_ignores_lock_files_and_directories(self):
        (self.root / "~$source.docx").touch()
        (self.root / "folder.pdf").mkdir()
        self.assertEqual(discover_inputs(self.root), (self.pdf, self.doc))
        (self.root / "another.pdf").touch()
        with self.assertRaises(ValueError):
            discover_inputs(self.root)

    def test_overwrite_never_targets_an_input(self):
        alias = self.root / "report.md"
        os.link(self.doc, alias)
        for report in (self.pdf, self.doc, alias):
            code = main(["--candidate", str(self.pdf), "--baseline", str(self.doc),
                         "--report-output", str(report), "--allow-write", "--overwrite"])
            self.assertEqual(code, EXIT_OUTPUT_BLOCKED)
