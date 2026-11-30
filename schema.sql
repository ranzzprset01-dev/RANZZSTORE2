-- ====================================================================
-- SKEMA DATABASE APLIKASI KASIR & PENJUALAN (SUPABASE / POSTGRESQL)
-- Jalankan seluruh script ini di SQL Editor dashboard Supabase Anda.
-- ====================================================================

-- 1. Buat Tabel Users (Pengguna / Kasir)
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

-- 2. Buat Tabel Transaksi Penjualan
CREATE TABLE IF NOT EXISTS transaksi_penjualan (
    id_transaksi SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id) ON DELETE CASCADE,
    tanggal DATE NOT NULL,
    nama_pelanggan VARCHAR(100) NOT NULL,
    nama_barang VARCHAR(100) NOT NULL,
    kategori VARCHAR(50) NOT NULL,
    harga_satuan INT NOT NULL,
    jumlah INT NOT NULL,
    total_harga INT NOT NULL,
    metode_pembayaran VARCHAR(50) NOT NULL
);

-- Indexing opsional untuk mempercepat query berdasarkan user_id dan tanggal
CREATE INDEX IF NOT EXISTS idx_transaksi_user ON transaksi_penjualan(user_id);
CREATE INDEX IF NOT EXISTS idx_transaksi_tanggal ON transaksi_penjualan(tanggal);
