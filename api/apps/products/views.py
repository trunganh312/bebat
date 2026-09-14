from rest_framework import viewsets
from .models import Product, CustomerInquiry
from .serializers import ProductSerializer, CustomerInquirySerializer

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.filter(is_available=True)
    serializer_class = ProductSerializer
    pagination_class = None


class CustomerInquiryViewSet(viewsets.ModelViewSet):
    queryset = CustomerInquiry.objects.all()
    serializer_class = CustomerInquirySerializer
