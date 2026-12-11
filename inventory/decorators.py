from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect

def role_required(*roles):
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def wrapped(request, *args, **kwargs):
            user = request.user
            is_admin = user.is_superuser or user.groups.filter(name="Admin").exists()
            is_petugas = user.groups.filter(name="Petugas Gudang").exists()
            allowed = ("admin" in roles and is_admin) or ("petugas" in roles and is_petugas)
            if not allowed:
                messages.error(request, "Anda tidak memiliki izin untuk mengakses halaman tersebut.")
                return redirect("dashboard")
            return view_func(request, *args, **kwargs)
        return wrapped
    return decorator

def is_admin_user(user):
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name="Admin").exists())

def is_petugas_user(user):
    return user.is_authenticated and user.groups.filter(name="Petugas Gudang").exists()
