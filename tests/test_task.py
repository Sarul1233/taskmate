
import unittest

from app.web import Task, PriorityTask


class TestTask(unittest.TestCase):
    def test_nama_dibersihkan(self):
        task = Task("  Belajar Python  ")
        self.assertEqual(task.nama, "Belajar Python")

    def test_nama_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            Task("")

    def test_status_harus_boolean(self):
        with self.assertRaises(ValueError):
            Task("Belajar", "false")

    def test_toggle_status(self):
        task = Task("Belajar")
        task.toggle()
        self.assertTrue(task.selesai)
        task.toggle()
        self.assertFalse(task.selesai)

    def test_priority_task_mewarisi_task(self):
        task = PriorityTask("Belajar OOP", prioritas="tinggi")
        self.assertIsInstance(task, Task)
        self.assertEqual(task.to_dict()["prioritas"], "tinggi")


if __name__ == "__main__":
    unittest.main()
