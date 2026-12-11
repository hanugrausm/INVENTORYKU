from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from .models import Barang, TransaksiStok

@transaction.atomic
def proses_transaksi(transaksi_id, admin, keputusan, catatan_admin=""):
    transaksi = TransaksiStok.objects.select_for_update().select_related("barang").get(pk=transaksi_id)

    if transaksi.status != TransaksiStok.MENUNGGU:
        raise ValidationError("Transaksi ini sudah pernah diproses.")

    barang = Barang.objects.select_for_update().get(pk=transaksi.barang_id)
    stok_awal = barang.stok

    if keputusan == "setujui":
        if transaksi.jenis_transaksi == TransaksiStok.KELUAR and transaksi.jumlah > stok_awal:
            raise ValidationError(
                f"Stok tidak mencukupi. Stok tersedia {stok_awal}, sedangkan pengajuan {transaksi.jumlah}."
            )
        if transaksi.jenis_transaksi == TransaksiStok.MASUK:
            barang.stok = stok_awal + transaksi.jumlah
        else:
            barang.stok = stok_awal - transaksi.jumlah
        barang.save(update_fields=["stok", "tanggal_diperbarui"])
        transaksi.status = TransaksiStok.DISETUJUI
        transaksi.stok_sebelum = stok_awal
        transaksi.stok_sesudah = barang.stok
    elif keputusan == "tolak":
        transaksi.status = TransaksiStok.DITOLAK
    else:
        raise ValidationError("Keputusan tidak valid.")

    transaksi.diproses_oleh = admin
    transaksi.tanggal_persetujuan = timezone.now()
    transaksi.catatan_admin = catatan_admin
    transaksi.save()
    return transaksi
