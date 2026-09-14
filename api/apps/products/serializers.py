from rest_framework import serializers
from .models import Product, CustomerInquiry

class ProductSerializer(serializers.ModelSerializer):
    category_display = serializers.CharField(source="get_category_display", read_only=True)

    class Meta:
        model = Product
        fields = ["id", "name", "code", "category", "category_display", "thickness", "dimensions", "volume_m3", "price", "description", "is_available", "created_at"]


class CustomerInquirySerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    product_name = serializers.CharField(source="product_interested.name", read_only=True)

    class Meta:
        model = CustomerInquiry
        fields = ["id", "customer_name", "phone_number", "province", "purpose", "product_interested", "product_name", "notes", "status", "status_display", "created_at"]
