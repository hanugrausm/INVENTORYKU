from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from .models import Barang, Kategori, TransaksiStok

User = get_user_model()

class StyledFormMixin:
    def apply_styles(self):
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = "form-control"
        return self

class KategoriForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Kategori
        fields = ["nama_kategori", "deskripsi"]
        widgets = {"deskripsi": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()

class BarangForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Barang
        fields = ["kode_barang", "nama_barang", "kategori", "satuan", "stok", "stok_minimum", "deskripsi"]
        widgets = {"deskripsi": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()
        self.fields["kategori"].queryset = Kategori.objects.all()
        # Stok awal dapat diisi saat barang dibuat; perubahan stok berikutnya melalui transaksi.
        if self.instance and self.instance.pk:
            self.fields["stok"].disabled = True

class TransaksiForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = TransaksiStok
        fields = ["barang", "jenis_transaksi", "jumlah", "catatan"]
        widgets = {"catatan": forms.Textarea(attrs={"rows": 3, "placeholder": "Keterangan pengajuan (opsional)"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()
        self.fields["barang"].queryset = Barang.objects.order_by("nama_barang")
        self.fields["jumlah"].widget.attrs.update({"min": 1})

class UserCreateForm(StyledFormMixin, forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label="Kata sandi")
    password_confirm = forms.CharField(widget=forms.PasswordInput, label="Ulangi kata sandi")
    role = forms.ChoiceField(choices=[("petugas", "Petugas Gudang"), ("admin", "Admin")])

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styles()

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("password") != cleaned.get("password_confirm"):
            self.add_error("password_confirm", "Konfirmasi kata sandi tidak sama.")
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            group_name = "Admin" if self.cleaned_data["role"] == "admin" else "Petugas Gudang"
            group, _ = Group.objects.get_or_create(name=group_name)
            user.groups.add(group)
            if group_name == "Admin":
                user.is_staff = True
                user.save(update_fields=["is_staff"])
        return user
