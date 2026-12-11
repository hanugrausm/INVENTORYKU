from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("barang/", views.barang_list, name="barang_list"),
    path("barang/tambah/", views.barang_create, name="barang_create"),
    path("barang/<int:pk>/edit/", views.barang_update, name="barang_update"),
    path("barang/<int:pk>/hapus/", views.barang_delete, name="barang_delete"),
    path("kategori/", views.kategori_list, name="kategori_list"),
    path("kategori/tambah/", views.kategori_create, name="kategori_create"),
    path("kategori/<int:pk>/edit/", views.kategori_update, name="kategori_update"),
    path("kategori/<int:pk>/hapus/", views.kategori_delete, name="kategori_delete"),
    path("transaksi/", views.transaksi_list, name="transaksi_list"),
path("transaksi/ajukan/", views.transaksi_create, name="transaksi_create"),
path("transaksi/setujui-semua/", views.transaksi_approve_all, name="transaksi_approve_all"),
path("transaksi/<int:pk>/review/", views.transaksi_review, name="transaksi_review"),
    path("laporan/", views.laporan, name="laporan"),
    path("laporan/export/", views.laporan_csv, name="laporan_csv"),
    path("pengguna/", views.user_list, name="user_list"),
    path("pengguna/tambah/", views.user_create, name="user_create"),
    path("pengguna/<int:pk>/status/", views.user_toggle, name="user_toggle"),
    path("profil/", views.profil, name="profil"),
]
