import csv
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Sum, Count, Q, F, ProtectedError
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .decorators import role_required, is_admin_user
from .forms import BarangForm, KategoriForm, TransaksiForm, UserCreateForm
from .models import Barang, Kategori, TransaksiStok
from .services import proses_transaksi

User = get_user_model()


@login_required
def dashboard(request):
    is_admin = is_admin_user(request.user)
    transaksi_qs = TransaksiStok.objects.select_related("barang", "diajukan_oleh")
    if not is_admin:
        transaksi_qs = transaksi_qs.filter(diajukan_oleh=request.user)

    stok_kritis_qs = Barang.objects.filter(stok__lte=F("stok_minimum"))
    context = {
        "total_barang": Barang.objects.count(),
        "total_stok": Barang.objects.aggregate(total=Sum("stok"))["total"] or 0,
        "total_kategori": Kategori.objects.count(),
        "stok_menipis": stok_kritis_qs.count(),
        "menunggu": transaksi_qs.filter(status=TransaksiStok.MENUNGGU).count(),
        "barang_perlu_perhatian": stok_kritis_qs[:5],
        "transaksi_terbaru": transaksi_qs[:7],
        "is_admin": is_admin,
    }
    return render(request, "dashboard/index.html", context)


@role_required("admin", "petugas")
def barang_list(request):
    q = request.GET.get("q", "").strip()
    barang = Barang.objects.select_related("kategori")
    if q:
        barang = barang.filter(
            Q(kode_barang__icontains=q)
            | Q(nama_barang__icontains=q)
            | Q(kategori__nama_kategori__icontains=q)
        )
    return render(request, "barang/list.html", {"barang_list": barang, "q": q})


@role_required("admin")
def barang_create(request):
    form = BarangForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Barang berhasil ditambahkan.")
        return redirect("barang_list")
    return render(request, "barang/form.html", {"form": form, "title": "Tambah Barang"})


@role_required("admin")
def barang_update(request, pk):
    obj = get_object_or_404(Barang, pk=pk)
    form = BarangForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Data barang berhasil diperbarui.")
        return redirect("barang_list")
    return render(request, "barang/form.html", {"form": form, "title": "Edit Barang"})


@role_required("admin")
def barang_delete(request, pk):
    obj = get_object_or_404(Barang, pk=pk)
    if request.method == "POST":
        try:
            obj.delete()
            messages.success(request, "Barang berhasil dihapus.")
        except ProtectedError:
            messages.error(
                request,
                "Barang tidak dapat dihapus karena sudah memiliki riwayat transaksi.",
            )
        return redirect("barang_list")
    return render(request, "confirm_delete.html", {"object": obj, "title": "Hapus Barang"})


@role_required("admin", "petugas")
def kategori_list(request):
    q = request.GET.get("q", "").strip()
    kategori = Kategori.objects.annotate(jumlah_barang=Count("barang"))
    if q:
        kategori = kategori.filter(nama_kategori__icontains=q)
    return render(request, "kategori/list.html", {"kategori_list": kategori, "q": q})


@role_required("admin")
def kategori_create(request):
    form = KategoriForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Kategori berhasil ditambahkan.")
        return redirect("kategori_list")
    return render(request, "kategori/form.html", {"form": form, "title": "Tambah Kategori"})


@role_required("admin")
def kategori_update(request, pk):
    obj = get_object_or_404(Kategori, pk=pk)
    form = KategoriForm(request.POST or None, instance=obj)
    if form.is_valid():
        form.save()
        messages.success(request, "Kategori berhasil diperbarui.")
        return redirect("kategori_list")
    return render(request, "kategori/form.html", {"form": form, "title": "Edit Kategori"})


@role_required("admin")
def kategori_delete(request, pk):
    obj = get_object_or_404(Kategori, pk=pk)
    if request.method == "POST":
        try:
            obj.delete()
            messages.success(request, "Kategori berhasil dihapus.")
        except ProtectedError:
            messages.error(
                request,
                "Kategori tidak dapat dihapus karena masih digunakan oleh barang.",
            )
        return redirect("kategori_list")
    return render(request, "confirm_delete.html", {"object": obj, "title": "Hapus Kategori"})


@login_required
def transaksi_list(request):
    qs = TransaksiStok.objects.select_related("barang", "diajukan_oleh", "diproses_oleh")
    if not is_admin_user(request.user):
        qs = qs.filter(diajukan_oleh=request.user)
    status = request.GET.get("status", "")
    if status in dict(TransaksiStok.STATUS_CHOICES):
        qs = qs.filter(status=status)
    return render(request, "transaksi/list.html", {"transaksi_list": qs, "status_filter": status})


@login_required
def transaksi_create(request):
    form = TransaksiForm(request.POST or None)
    if form.is_valid():
        transaksi = form.save(commit=False)
        transaksi.diajukan_oleh = request.user
        transaksi.status = TransaksiStok.MENUNGGU
        transaksi.save()
        messages.success(
            request,
            "Pengajuan berhasil dibuat dan menunggu persetujuan admin. Stok belum berubah.",
        )
        return redirect("transaksi_list")
    return render(request, "transaksi/form.html", {"form": form, "title": "Ajukan Transaksi Stok"})


@role_required("admin")
def transaksi_review(request, pk):
    transaksi = get_object_or_404(
        TransaksiStok.objects.select_related("barang", "diajukan_oleh"), pk=pk
    )
    if request.method == "POST":
        keputusan = request.POST.get("keputusan")
        catatan = request.POST.get("catatan_admin", "").strip()
        try:
            proses_transaksi(transaksi.pk, request.user, keputusan, catatan)
            messages.success(request, "Transaksi berhasil diproses.")
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
        return redirect("transaksi_list")
    return render(request, "transaksi/review.html", {"transaksi": transaksi})


@role_required("admin")
def transaksi_approve_all(request):
    if request.method != "POST":
        return redirect("transaksi_list")

    pengajuan = (
        TransaksiStok.objects.filter(status=TransaksiStok.MENUNGGU)
        .select_related("barang")
        .order_by("tanggal_pengajuan", "pk")
    )

    berhasil = 0
    gagal = 0
    detail_gagal = []

    for transaksi in pengajuan:
        try:
            proses_transaksi(
                transaksi.pk,
                request.user,
                "setujui",
                "Disetujui melalui fitur Setujui Semua Pengajuan.",
            )
            berhasil += 1
        except ValidationError as exc:
            gagal += 1
            detail_gagal.append(
                f"{transaksi.barang.nama_barang}: {' '.join(exc.messages)}"
            )

    if berhasil:
        messages.success(request, f"{berhasil} pengajuan berhasil disetujui.")

    if gagal:
        messages.warning(
            request,
            f"{gagal} pengajuan tidak dapat disetujui karena "
            "terdapat masalah stok atau status transaksi.",
        )
        for detail in detail_gagal[:5]:
            messages.error(request, detail)

    if berhasil == 0 and gagal == 0:
        messages.info(request, "Tidak ada pengajuan yang menunggu persetujuan.")

    return redirect("transaksi_list")


@role_required("admin")
def laporan(request):
    transaksi = TransaksiStok.objects.filter(
        status=TransaksiStok.DISETUJUI
    ).select_related("barang", "diajukan_oleh", "diproses_oleh")
    masuk = (
        transaksi.filter(jenis_transaksi=TransaksiStok.MASUK).aggregate(total=Sum("jumlah"))["total"]
        or 0
    )
    keluar = (
        transaksi.filter(jenis_transaksi=TransaksiStok.KELUAR).aggregate(total=Sum("jumlah"))["total"]
        or 0
    )
    return render(
        request,
        "laporan/index.html",
        {"transaksi_list": transaksi[:100], "total_masuk": masuk, "total_keluar": keluar},
    )


@role_required("admin")
def laporan_csv(request):
    transaksi = TransaksiStok.objects.filter(
        status=TransaksiStok.DISETUJUI
    ).select_related("barang", "diajukan_oleh", "diproses_oleh")
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="laporan-inventory.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(
        [
            "Tanggal",
            "Kode Barang",
            "Nama Barang",
            "Jenis",
            "Jumlah",
            "Stok Sebelum",
            "Stok Sesudah",
            "Pengaju",
            "Penyetuju",
        ]
    )
    for t in transaksi:
        writer.writerow(
            [
                timezone.localtime(t.tanggal_pengajuan).strftime("%d-%m-%Y %H:%M"),
                t.barang.kode_barang,
                t.barang.nama_barang,
                t.get_jenis_transaksi_display(),
                t.jumlah,
                t.stok_sebelum,
                t.stok_sesudah,
                t.diajukan_oleh.username,
                t.diproses_oleh.username if t.diproses_oleh else "",
            ]
        )
    return response


@role_required("admin")
def user_list(request):
    users = User.objects.prefetch_related("groups").order_by("username")
    return render(request, "users/list.html", {"users": users})


@role_required("admin")
def user_create(request):
    form = UserCreateForm(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Pengguna berhasil dibuat.")
        return redirect("user_list")
    return render(request, "users/form.html", {"form": form, "title": "Tambah Pengguna"})


@role_required("admin")
def user_toggle(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        if user == request.user:
            messages.error(request, "Anda tidak dapat menonaktifkan akun sendiri.")
        else:
            user.is_active = not user.is_active
            user.save(update_fields=["is_active"])
            messages.success(request, "Status pengguna berhasil diperbarui.")
    return redirect("user_list")


@login_required
def profil(request):
    return render(request, "users/profile.html")