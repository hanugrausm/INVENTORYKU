from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from inventory.models import Barang, Kategori, TransaksiStok
from inventory.services import proses_transaksi


class Command(BaseCommand):
    help = "Mengisi database dengan contoh kategori, barang, stok, transaksi, dan laporan. Aman dijalankan berulang kali."

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        admin = User.objects.filter(is_superuser=True, is_active=True).order_by("id").first()
        if not admin:
            admin = User.objects.filter(groups__name="Admin", is_active=True).distinct().first()
        if not admin:
            raise CommandError("Buat akun admin terlebih dahulu dengan: python manage.py createsuperuser")

        Group.objects.get_or_create(name="Petugas Gudang")
        petugas, created = User.objects.get_or_create(
            username="petugas_demo",
            defaults={
                "first_name": "Petugas",
                "last_name": "Gudang Demo",
                "email": "petugas.demo@example.com",
                "is_active": True,
            },
        )
        if created:
            petugas.set_password("PetugasDemo2026!")
            petugas.save(update_fields=["password"])
        petugas.groups.add(Group.objects.get(name="Petugas Gudang"))

        category_data = {
            "ATK": "Alat tulis dan kebutuhan administrasi kantor.",
            "Elektronik": "Perangkat elektronik dan perlengkapan komputer.",
            "Kebersihan": "Peralatan dan bahan kebersihan ruangan.",
            "Perlengkapan Kantor": "Perlengkapan operasional kantor sehari-hari.",
            "Perkakas": "Peralatan perbaikan dan pemeliharaan.",
        }
        categories = {}
        for name, description in category_data.items():
            categories[name], _ = Kategori.objects.get_or_create(
                nama_kategori=name, defaults={"deskripsi": description}
            )

        products = [
            ("ATK-001", "Pulpen Hitam", "ATK", "pcs", 120, 20),
            ("ATK-002", "Buku Tulis A5", "ATK", "pcs", 85, 15),
            ("ATK-003", "Kertas A4 80 GSM", "ATK", "rim", 32, 8),
            ("ATK-004", "Spidol Board Marker", "ATK", "pcs", 45, 10),
            ("ELK-001", "Keyboard USB", "Elektronik", "unit", 18, 5),
            ("ELK-002", "Mouse USB", "Elektronik", "unit", 24, 5),
            ("ELK-003", "Kabel HDMI 2 Meter", "Elektronik", "pcs", 14, 4),
            ("ELK-004", "Flashdisk 32 GB", "Elektronik", "pcs", 20, 5),
            ("KBR-001", "Cairan Pembersih Lantai", "Kebersihan", "botol", 28, 6),
            ("KBR-002", "Tisu Gulung", "Kebersihan", "pak", 50, 10),
            ("KBR-003", "Sabun Cuci Tangan", "Kebersihan", "botol", 22, 5),
            ("PKT-001", "Map Arsip Plastik", "Perlengkapan Kantor", "pcs", 75, 15),
            ("PKT-002", "Lakban Bening", "Perlengkapan Kantor", "roll", 36, 8),
            ("PRK-001", "Obeng Set", "Perkakas", "set", 9, 3),
            ("PRK-002", "Tang Kombinasi", "Perkakas", "pcs", 7, 3),
        ]
        goods = {}
        for code, name, category, unit, stock, minimum in products:
            goods[code], _ = Barang.objects.get_or_create(
                kode_barang=code,
                defaults={
                    "nama_barang": name,
                    "kategori": categories[category],
                    "satuan": unit,
                    "stok": stock,
                    "stok_minimum": minimum,
                    "deskripsi": "Data contoh untuk demonstrasi aplikasi INVENTORYKU.",
                },
            )

        # Transaksi contoh disimpan melalui alur persetujuan yang sama dengan aplikasi.
        history = [
            ("ATK-001", TransaksiStok.MASUK, 30, "Penerimaan stok alat tulis"),
            ("ATK-001", TransaksiStok.KELUAR, 12, "Distribusi alat tulis ke bagian administrasi"),
            ("ATK-003", TransaksiStok.MASUK, 10, "Restok kertas printer"),
            ("ATK-003", TransaksiStok.KELUAR, 5, "Pemakaian kertas untuk operasional"),
            ("ELK-001", TransaksiStok.MASUK, 5, "Pengadaan keyboard tambahan"),
            ("ELK-002", TransaksiStok.KELUAR, 3, "Penggantian mouse ruang kerja"),
            ("KBR-001", TransaksiStok.MASUK, 8, "Penerimaan perlengkapan kebersihan"),
            ("KBR-002", TransaksiStok.KELUAR, 10, "Distribusi tisu ke setiap ruangan"),
            ("PKT-001", TransaksiStok.MASUK, 20, "Penerimaan map arsip"),
            ("PRK-001", TransaksiStok.KELUAR, 2, "Peminjaman obeng untuk perawatan"),
        ]
        created_history = 0
        for index, (code, kind, quantity, note) in enumerate(history, start=1):
            marker = f"[DEMO-SEED-{index:02d}]"
            if TransaksiStok.objects.filter(catatan__contains=marker).exists():
                continue
            item = goods[code]
            trx = TransaksiStok.objects.create(
                barang=item,
                jenis_transaksi=kind,
                jumlah=quantity,
                status=TransaksiStok.MENUNGGU,
                catatan=f"{marker} {note}",
                diajukan_oleh=petugas,
            )
            proses_transaksi(trx.pk, admin, "setujui", "Transaksi contoh disetujui untuk demonstrasi.")
            created_history += 1

        pending_marker = "[DEMO-SEED-PENDING]"
        if not TransaksiStok.objects.filter(catatan__contains=pending_marker).exists():
            TransaksiStok.objects.create(
                barang=goods["ELK-004"],
                jenis_transaksi=TransaksiStok.MASUK,
                jumlah=10,
                status=TransaksiStok.MENUNGGU,
                catatan=f"{pending_marker} Contoh pengajuan barang masuk yang menunggu persetujuan admin.",
                diajukan_oleh=petugas,
            )

        rejected_marker = "[DEMO-SEED-REJECTED]"
        if not TransaksiStok.objects.filter(catatan__contains=rejected_marker).exists():
            trx = TransaksiStok.objects.create(
                barang=goods["PRK-002"],
                jenis_transaksi=TransaksiStok.KELUAR,
                jumlah=1,
                status=TransaksiStok.MENUNGGU,
                catatan=f"{rejected_marker} Contoh pengajuan yang ditolak untuk demonstrasi riwayat.",
                diajukan_oleh=petugas,
            )
            proses_transaksi(trx.pk, admin, "tolak", "Contoh penolakan transaksi.")

        self.stdout.write(self.style.SUCCESS(
            "Data demo siap: 5 kategori, 15 barang, "
            f"{created_history} transaksi disetujui baru, 1 menunggu, dan 1 ditolak."
        ))
        self.stdout.write("Akun petugas demo: username petugas_demo | password PetugasDemo2026!")
        self.stdout.write("Gunakan akun admin/superuser yang sudah Anda buat untuk memeriksa laporan dan menyetujui transaksi.")
