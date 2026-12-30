from django.core.management.base import BaseCommand

from apps.core.models import BrandProfile
from apps.products.models import Product, ProductLine
from apps.videos.models import VideoRaw, VideoRendered


class Command(BaseCommand):
    """Tạo dòng sản phẩm cho các shop và gán toàn bộ sản phẩm/video chưa có dòng vào dòng đó."""

    help = "Ví dụ: manage.py assign_product_line --profile <uuid> --name 'Bạt PVC'"

    def add_arguments(self, parser):
        parser.add_argument("--profile", required=True, help="ID shop (BrandProfile)")
        parser.add_argument("--name", required=True, help="Tên dòng, VD: Bạt PVC")

    def handle(self, *args, **opts):
        profile = BrandProfile.objects.get(pk=opts["profile"])
        line, created = ProductLine.objects.get_or_create(profile=profile, name=opts["name"])
        n_p = Product.objects.filter(profile=profile, line__isnull=True).update(line=line)
        n_r = VideoRaw.objects.filter(profile=profile, line__isnull=True).update(line=line)
        n_v = VideoRendered.objects.filter(profile=profile, line__isnull=True).update(line=line)
        self.stdout.write(f"{profile.name}: dòng '{line.name}' ({'mới' if created else 'đã có'}) — sản phẩm {n_p}, clip gốc {n_r}, video thành phẩm {n_v}")
