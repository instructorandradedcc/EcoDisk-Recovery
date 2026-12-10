import tempfile
import unittest
from pathlib import Path
from ecodisk.core import inventory, duplicates, backup

class EcoDiskTests(unittest.TestCase):
    def test_inventory_duplicates_and_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "source"
            root.mkdir()
            (root / "a.txt").write_bytes(b"hello")
            (root / "b.txt").write_bytes(b"hello")
            (root / "c.txt").write_bytes(b"world")
            self.assertEqual(len(inventory(root)["files"]), 3)
            groups = duplicates(root)["groups"]
            self.assertEqual(len(groups), 1)
            self.assertEqual(set(groups[0]["paths"]), {"a.txt", "b.txt"})
            dest = Path(tmp) / "backup"
            report = backup(root, dest)
            self.assertEqual(report["errors"], [])
            self.assertEqual(len(report["verified"]), 3)
            self.assertEqual((dest / "a.txt").read_bytes(), b"hello")
            with self.assertRaises(FileExistsError):
                backup(root, dest)
            self.assertTrue((root / "a.txt").exists())

    def test_nested_destination_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            with self.assertRaises(ValueError):
                backup(root, root / "nested")

if __name__ == "__main__":
    unittest.main()
