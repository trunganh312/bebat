from django.db.models import Q
from rest_framework import viewsets
from .models import Product, ProductLine, CustomerInquiry
from .serializers import ProductSerializer, ProductLineSerializer, CustomerInquirySerializer
from apps.core.models import get_request_profile

class ProductViewSet(viewsets.ModelViewSet):
    """Quản lý sản phẩm được cô lập 100% theo từng Môi Trường / Shop."""
    serializer_class = ProductSerializer
    pagination_class = None

    def get_queryset(self):
        profile = get_request_profile(self.request)
        if profile and profile.is_default_template:
            qs = Product.objects.filter(Q(profile=profile) | Q(profile__isnull=True), is_available=True)
        else:
            qs = Product.objects.filter(is_available=True, profile=profile)
        line_id = self.request.query_params.get("line", "").strip()
        return qs.filter(line_id=line_id) if line_id else qs

    def perform_create(self, serializer):
        profile = get_request_profile(self.request)
        serializer.save(profile=profile)


class ProductLineViewSet(viewsets.ModelViewSet):
    """Dòng sản phẩm theo chất liệu (Bạt PVC, Bạt HDPE...) của từng Shop."""
    serializer_class = ProductLineSerializer
    pagination_class = None

    def get_queryset(self):
        profile = get_request_profile(self.request)
        return ProductLine.objects.filter(profile=profile)

    def perform_create(self, serializer):
        profile = get_request_profile(self.request)
        serializer.save(profile=profile)


class CustomerInquiryViewSet(viewsets.ModelViewSet):
    queryset = CustomerInquiry.objects.all()
    serializer_class = CustomerInquirySerializer
