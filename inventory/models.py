from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Kategori(models.Model):
    nama_kategori = models.CharField(max_length=100, unique=True)
    deskripsi = models.TextField(blank=True)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nama_kategori"]
        verbose_name_plural = "Kategori"

    def __str__(self):
        return self.nama_kategori


class Barang(models.Model):
    kode_barang = models.CharField(max_length=30, unique=True)
    nama_barang = models.CharField(max_length=200)
    kategori = models.ForeignKey(Kategori, on_delete=models.PROTECT, related_name="barang")
    satuan = models.CharField(max_length=40, default="pcs")
    stok = models.PositiveIntegerField(default=0)
    stok_minimum = models.PositiveIntegerField(default=5)
    deskripsi = models.TextField(blank=True)
    tanggal_dibuat = models.DateTimeField(auto_now_add=True)
    tanggal_diperbarui = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["nama_barang"]

    def __str__(self):
        return f"{self.kode_barang} - {self.nama_barang}"

    @property
    def stok_menipis(self):
        return self.stok <= self.stok_minimum


class TransaksiStok(models.Model):
    MASUK = "MASUK"
    KELUAR = "KELUAR"
    MENUNGGU = "MENUNGGU"
    DISETUJUI = "DISETUJUI"
    DITOLAK = "DITOLAK"

    JENIS_CHOICES = [(MASUK, "Barang Masuk"), (KELUAR, "Barang Keluar")]
    STATUS_CHOICES = [
        (MENUNGGU, "Menunggu Persetujuan"),
        (DISETUJUI, "Disetujui"),
        (DITOLAK, "Ditolak"),
    ]

    barang = models.ForeignKey(Barang, on_delete=models.PROTECT, related_name="transaksi")
    jenis_transaksi = models.CharField(max_length=10, choices=JENIS_CHOICES)
    jumlah = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default=MENUNGGU)
    catatan = models.TextField(blank=True)
    diajukan_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="transaksi_diajukan"
    )
    diproses_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="transaksi_diproses"
    )
    tanggal_pengajuan = models.DateTimeField(auto_now_add=True)
    tanggal_persetujuan = models.DateTimeField(null=True, blank=True)
    stok_sebelum = models.PositiveIntegerField(null=True, blank=True)
    stok_sesudah = models.PositiveIntegerField(null=True, blank=True)
    catatan_admin = models.TextField(blank=True)

    class Meta:
        ordering = ["-tanggal_pengajuan"]
        verbose_name = "Transaksi Stok"
        verbose_name_plural = "Transaksi Stok"

    def __str__(self):
        return f"{self.get_jenis_transaksi_display()} - {self.barang.nama_barang} ({self.jumlah})"
