from django.contrib import admin
from .models import Kategori, Barang, TransaksiStok

@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ("id", "nama_kategori", "tanggal_dibuat")
    search_fields = ("nama_kategori",)

@admin.register(Barang)
class BarangAdmin(admin.ModelAdmin):
    list_display = ("kode_barang", "nama_barang", "kategori", "stok", "satuan", "stok_minimum")
    list_filter = ("kategori",)
    search_fields = ("kode_barang", "nama_barang")

@admin.register(TransaksiStok)
class TransaksiStokAdmin(admin.ModelAdmin):
    list_display = ("barang", "jenis_transaksi", "jumlah", "status", "diajukan_oleh", "tanggal_pengajuan")
    list_filter = ("jenis_transaksi", "status")
    search_fields = ("barang__nama_barang", "barang__kode_barang")
    readonly_fields = ("tanggal_pengajuan", "tanggal_persetujuan", "stok_sebelum", "stok_sesudah")
