from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group

class Command(BaseCommand):
    help = "Membuat grup Admin dan Petugas Gudang."

    def handle(self, *args, **options):
        for name in ["Admin", "Petugas Gudang"]:
            Group.objects.get_or_create(name=name)
        self.stdout.write(self.style.SUCCESS("Grup Admin dan Petugas Gudang berhasil disiapkan."))
