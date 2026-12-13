import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from pages_bundle import MANIFEST, pack, verify_smoke

SHA = "ab" * 20


class PagesBundleTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.site = self.root / "site"
        self.out = self.root / "package"
        self.site.mkdir()
        (self.site / "index.html").write_bytes(b"<html>home\n</html>\n")
        (self.site / "404.html").write_bytes(b"<html>missing</html>\n")

    def test_copies_exact_bytes_and_binds_full_sha(self):
        snapshot = pack(self.site, self.out, SHA)
        manifest = (self.out / MANIFEST).read_bytes()
        self.assertEqual(json.loads(manifest), snapshot)
        self.assertEqual(snapshot["source_commit"], SHA)
        self.assertFalse((self.site / MANIFEST).exists())
        self.assertEqual((self.out / "index.html").read_bytes(), (self.site / "index.html").read_bytes())
        verify_smoke(manifest, (self.out / "index.html").read_bytes(), SHA)

    def test_proof_rejects_wrong_page_or_sha(self):
        pack(self.site, self.out, SHA)
        manifest = (self.out / MANIFEST).read_bytes()
        home = (self.out / "index.html").read_bytes()
        with self.assertRaisesRegex(ValueError, "bytes|match"):
            verify_smoke(manifest, home.replace(b"home", b"Home"), SHA)
        with self.assertRaisesRegex(ValueError, "snapshot"):
            verify_smoke(manifest, home, "cd" * 20)

    def test_refuses_stale_output_and_unbound_sha(self):
        with self.assertRaisesRegex(ValueError, "Git source SHA"):
            pack(self.site, self.out, "main")
        with self.assertRaisesRegex(ValueError, "inside"):
            pack(self.site, self.site / "output", SHA)
        self.out.mkdir()
        with self.assertRaisesRegex(ValueError, "new"):
            pack(self.site, self.out, SHA)

    def test_refuses_missing_entry_point_or_preexisting_manifest(self):
        (self.site / MANIFEST).write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "may not supply"):
            pack(self.site, self.out, SHA)
        (self.site / MANIFEST).unlink()
        (self.site / "index.html").unlink()
        with self.assertRaisesRegex(ValueError, "entry point"):
            pack(self.site, self.out, SHA)
        self.assertFalse(self.out.exists())

    def test_refuses_nonregular_static_entries(self):
        # Windows accounts without Developer Mode cannot create a symlink.
        try:
            os.symlink(self.root, self.site / "outside")
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation unavailable")
        with self.assertRaisesRegex(ValueError, "must be regular"):
            pack(self.site, self.out, SHA)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
