# Sistem Manajemen dan Reservasi Restoran - Laporan Akhir

## 1. Gambaran Umum Proyek

Proyek ini merupakan sistem backend terintegrasi penuh untuk Sistem Manajemen dan Reservasi Restoran yang menggunakan arsitektur Microservices. Sistem ini dikembangkan dari repositori dasar microservice RESTful menjadi sistem manajemen restoran yang tangguh dan skalabel. Arsitektur ini mengandalkan container Docker yang terisolasi, API RESTful, RabbitMQ untuk komunikasi asinkron, serta strategi GraphQL ganda (Manual dan Hasura).

## 2. Arsitektur Microservice

Sistem dibagi menjadi empat microservice yang berbeda, masing-masing berjalan dalam container sendiri dan memiliki database sendiri untuk memastikan isolasi dan decoupling secara penuh.

### 2.1 Layanan Pengguna & Autentikasi (Port 8000)

* **Database:** `user_db` (MySQL)
* **Fitur:** Menangani registrasi pengguna, autentikasi, dan manajemen peran (pelanggan dan admin).
* **Teknologi:** Laravel Sanctum menyediakan autentikasi berbasis token yang aman. Selain itu, Nuwave Lighthouse menyediakan endpoint GraphQL manual (`/graphql`) untuk melakukan query dan mutasi data pengguna.

### 2.2 Layanan Menu & Inventaris (Port 8001)

* **Database:** `menu_db` (MySQL)
* **Fitur:** Mengelola katalog makanan dan minuman restoran beserta harganya. Layanan ini menjadi sumber utama informasi ketersediaan stok.
* **Teknologi:** Laravel REST API. Layanan ini memiliki RabbitMQ Queue Worker yang mendengarkan antrean `order_stock_queue`.

### 2.3 Layanan Pesanan & Reservasi (Port 8002)

* **Database:** `order_db` (PostgreSQL)
* **Fitur:** Memproses pemesanan meja dan pesanan makanan. Ketika pesanan dibuat, layanan ini mengirimkan tugas ke RabbitMQ untuk mengurangi stok secara asinkron tanpa menghambat respons kepada klien.
* **Teknologi:** Laravel REST API. Layanan ini juga berfungsi sebagai sumber data untuk **Hasura GraphQL Engine** (berjalan pada Port 8080), yang secara otomatis menghasilkan API GraphQL untuk skema reservasi dan pesanan.

### 2.4 Layanan Notifikasi (Port 8003)

* **Database:** `notification_db` (MySQL)
* **Fitur:** Layanan latar belakang yang terisolasi untuk mensimulasikan pengiriman email atau notifikasi push.
* **Teknologi:** Berjalan secara eksklusif sebagai RabbitMQ Queue Worker yang mendengarkan `notification_queue`. Ketika pesanan atau reservasi dibuat, layanan ini memproses peristiwa notifikasi secara asinkron.

## 3. Alur Data: Pemrosesan Pesanan dan Stok Secara Asinkron

Untuk menunjukkan ketangguhan sistem, berikut adalah alur data saat pengguna melakukan pemesanan makanan:

1. **Permintaan Klien:** Klien mengirimkan permintaan `POST /api/orders` ke Layanan Pesanan & Reservasi (Port 8002) dengan item menu dan jumlah yang dipilih.

2. **Penyimpanan Data Sinkron:** Layanan Pesanan menyimpan data pesanan dan detail item pesanan ke database PostgreSQL (`order_db`) secara sinkron, sekaligus menghitung total pembayaran.

3. **Pengiriman Asinkron (RabbitMQ):** Segera setelah pesanan disimpan, Layanan Pesanan menerbitkan `OrderStockJob` ke antrean `order_stock_queue` di RabbitMQ. Layanan ini juga menerbitkan `NotificationJob` ke `notification_queue`. Klien langsung menerima respons `201 Created` tanpa harus menunggu pembaruan stok atau pengiriman email.

4. **Pemrosesan Queue Worker (Layanan Menu):** RabbitMQ Queue Worker yang berjalan di dalam Layanan Menu & Inventaris mengambil pesan dari `order_stock_queue`. Worker tersebut mencari item menu yang diminta di `menu_db` dan mengurangi nilai stok sesuai jumlah pesanan.

5. **Pemrosesan Queue Worker (Layanan Notifikasi):** Secara bersamaan, RabbitMQ Queue Worker pada Layanan Notifikasi mengambil pesan dari `notification_queue` dan memproses simulasi email konfirmasi serta mencatat log aktivitas.

## 4. Implementasi GraphQL Ganda

* **GraphQL Manual:** Layanan Pengguna mengimplementasikan skema GraphQL khusus menggunakan `nuwave/lighthouse`. Pendekatan ini menyediakan struktur data yang disesuaikan untuk kebutuhan antarmuka tertentu, seperti mengambil profil pengguna dengan aturan keamanan yang ketat.

* **GraphQL Hasura:** Container Hasura terpisah terhubung langsung ke database PostgreSQL `order_db`. Hasura secara instan menyediakan kemampuan CRUD yang lengkap, fitur penyaringan data, serta subscription untuk pesanan dan reservasi, sehingga mengurangi kebutuhan penulisan kode backend tambahan.

## 5. Deployment

Seluruh arsitektur dapat dijalankan menggunakan satu file `docker-compose.yml` dan dikelola melalui skrip `start-all.sh`, yang mengotomatisasi proses pembangunan container, migrasi database, pengisian data awal (seeding), serta inisialisasi queue worker.
