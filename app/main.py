
import json
from pathlib import Path

DATA_FILE = Path("data/tasks.json")


def load_tasks():
    if DATA_FILE.exists():
        data = json.loads(DATA_FILE.read_text())
        tasks = []

        for task in data:
            if isinstance(task, str):
                tasks.append({
                    "nama": task,
                    "selesai": False
                })
            else:
                tasks.append({
                    "nama": task["nama"],
                    "selesai": task.get("selesai", False)
                })

        return tasks

    return []


def save_tasks(tasks):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(tasks, indent=2, ensure_ascii=False)
    )


def main():
    tasks = load_tasks()

    while True:
        print("\n=== TASKMATE ===")
        print("1. Lihat tugas")
        print("2. Tambah tugas")
        print("3. Tandai tugas selesai")
        print("4. Hapus tugas")
        print("5. Keluar")

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            if not tasks:
                print("Belum ada tugas.")
            else:
                for i, task in enumerate(tasks, start=1):
                    status = (
                        "Selesai"
                        if task["selesai"]
                        else "Belum selesai"
                    )
                    print(
                        f'{i}. {task["nama"]} [{status}]'
                    )

        elif pilihan == "2":
            nama = input("Masukkan nama tugas: ").strip()

            if nama:
                tasks.append({
                    "nama": nama,
                    "selesai": False
                })
                save_tasks(tasks)
                print("Tugas berhasil disimpan!")
            else:
                print("Nama tugas tidak boleh kosong.")

        elif pilihan == "3":
            if not tasks:
                print("Belum ada tugas untuk ditandai.")
                continue

            for i, task in enumerate(tasks, start=1):
                status = (
                    "Selesai"
                    if task["selesai"]
                    else "Belum selesai"
                )
                print(
                    f'{i}. {task["nama"]} [{status}]'
                )

            try:
                nomor = int(
                    input("Nomor tugas yang selesai: ")
                )

                if 1 <= nomor <= len(tasks):
                    tasks[nomor - 1]["selesai"] = True
                    save_tasks(tasks)
                    print("Tugas berhasil ditandai selesai!")
                else:
                    print("Nomor tugas tidak ditemukan.")

            except ValueError:
                print("Masukkan nomor berupa angka.")

        elif pilihan == "4":
            if not tasks:
                print("Belum ada tugas untuk dihapus.")
                continue

            for i, task in enumerate(tasks, start=1):
                print(f'{i}. {task["nama"]}')

            try:
                nomor = int(
                    input("Nomor tugas yang dihapus: ")
                )

                if 1 <= nomor <= len(tasks):
                    tugas = tasks.pop(nomor - 1)
                    save_tasks(tasks)
                    print(
                        f'Tugas "{tugas["nama"]}" berhasil dihapus!'
                    )
                else:
                    print("Nomor tugas tidak ditemukan.")

            except ValueError:
                print("Masukkan nomor berupa angka.")

        elif pilihan == "5":
            print("Terima kasih telah menggunakan TaskMate!")
            break

        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    main()
