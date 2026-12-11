from django.test import TestCase
from django.contrib.auth.models import User, Group
from django.core.exceptions import ValidationError
from .models import Kategori, Barang, TransaksiStok
from .services import proses_transaksi

class ApprovalFlowTests(TestCase):
    def setUp(self):
        admin_group, _ = Group.objects.get_or_create(name="Admin")
        petugas_group, _ = Group.objects.get_or_create(name="Petugas Gudang")
        self.admin = User.objects.create_user("admin-test", password="StrongPass123!")
        self.admin.groups.add(admin_group)
        self.petugas = User.objects.create_user("petugas-test", password="StrongPass123!")
        self.petugas.groups.add(petugas_group)
        kategori = Kategori.objects.create(nama_kategori="Elektronik")
        self.barang = Barang.objects.create(
            kode_barang="BRG-001", nama_barang="Mouse", kategori=kategori,
            satuan="pcs", stok=10, stok_minimum=2
        )

    def test_stock_changes_only_after_approval(self):
        trx = TransaksiStok.objects.create(
            barang=self.barang, jenis_transaksi="KELUAR", jumlah=3,
            diajukan_oleh=self.petugas
        )
        self.barang.refresh_from_db()
        self.assertEqual(self.barang.stok, 10)
        proses_transaksi(trx.pk, self.admin, "setujui")
        self.barang.refresh_from_db()
        trx.refresh_from_db()
        self.assertEqual(self.barang.stok, 7)
        self.assertEqual(trx.status, "DISETUJUI")

    def test_cannot_process_twice(self):
        trx = TransaksiStok.objects.create(
            barang=self.barang, jenis_transaksi="MASUK", jumlah=5,
            diajukan_oleh=self.petugas
        )
        proses_transaksi(trx.pk, self.admin, "setujui")
        with self.assertRaises(ValidationError):
            proses_transaksi(trx.pk, self.admin, "setujui")
        self.barang.refresh_from_db()
        self.assertEqual(self.barang.stok, 15)

    def test_reject_does_not_change_stock(self):
        trx = TransaksiStok.objects.create(
            barang=self.barang, jenis_transaksi="MASUK", jumlah=5,
            diajukan_oleh=self.petugas
        )
        proses_transaksi(trx.pk, self.admin, "tolak", "Data tidak sesuai")
        self.barang.refresh_from_db()
        self.assertEqual(self.barang.stok, 10)
