import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from zero import REQUIRED, revision, stage, verify


class ZeroReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "source"
        self.source.mkdir()
        files = REQUIRED | {"offline.js", "new.mjs", "subword/index.html"}
        manifest = {"version": 1, "offline": sorted(REQUIRED), "sha256": {}}
        for name in files:
            file = self.source / name
            file.parent.mkdir(exist_ok=True)
            data = name.encode()
            file.write_bytes(data)
            manifest["sha256"][name] = hashlib.sha256(data).hexdigest()
        (self.source / "release.json").write_text(json.dumps(manifest))

    def test_pin_must_be_one_full_revision(self):
        pin = self.root / "pin"
        pin.write_text("a" * 40 + "\n")
        self.assertEqual(revision(pin), "a" * 40)
        for value in ["main", "1234", "a" * 40 + "\nhello"]:
            pin.write_text(value)
            with self.assertRaises(ValueError):
                revision(pin)

    def test_missing_model_stops_before_copy(self):
        (self.source / "model.litq8").unlink()
        with self.assertRaisesRegex(ValueError, "model.litq8"):
            stage(self.source, self.root / "target")
        self.assertFalse((self.root / "target").exists())

    def test_detect_staged_change_in_new_asset(self):
        target = self.root / "target"
        stage(self.source, target)
        (target / "new.mjs").write_text("edited")
        with self.assertRaisesRegex(ValueError, "new.mjs"):
            verify(target)

    def test_reject_unlisted_files_and_links(self):
        unexpected = self.source / "other"
        unexpected.write_bytes(b"unknown")
        with self.assertRaisesRegex(ValueError, "unexpected"):
            verify(self.source)
        unexpected.unlink()
        unexpected.symlink_to("index.html")
        with self.assertRaisesRegex(ValueError, "symlink"):
            verify(self.source)


if __name__ == "__main__":
    unittest.main()
