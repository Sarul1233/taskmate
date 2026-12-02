# TaskMate — Aplikasi Manajemen Tugas

TaskMate adalah aplikasi manajemen tugas berbasis web menggunakan Python, Flask, HTML, CSS, dan Docker.

## Fitur
- Login dan logout pengguna
- Menambah, memperbarui, dan menghapus tugas
- Pencarian dan penyaringan tugas
- REST API berbasis JSON
- Penyimpanan tugas dalam format JSON
- Dashboard dengan tema gelap

## Teknologi
- Python
- Flask
- HTML dan CSS
- REST API dan JSON
- Docker
- Git

## Konsep OOP
TaskMate menggunakan class Task dan PriorityTask untuk merepresentasikan tugas dan menerapkan pewarisan.

## Menjalankan Aplikasi

Siapkan file .env yang berisi konfigurasi:
- TASKMATE_SECRET_KEY
- TASKMATE_ADMIN_USER
- TASKMATE_ADMIN_PASSWORD

Jangan mengunggah file .env ke repository publik.

Bangun image Docker:

    docker build -t taskmate .

Jalankan container:

    docker run -d --name taskmate-web -p 5000:5000 --env-file .env -v "$(pwd)/data:/app/data" taskmate

Buka aplikasi di http://localhost:5000

## Pengembang
Muhamad Sayarul
