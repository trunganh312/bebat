from rest_framework import viewsets
from rest_framework.response import Response
from .models import DynamicConstant
from .serializers import DynamicConstantSerializer

class DynamicConstantViewSet(viewsets.ModelViewSet):
    """
    API Quản lý Hằng số Động (Dynamic Constants).
    Frontend có thể gọi để lấy cấu hình thương hiệu, độ dày bạt, CTA, API keys...
    """
    queryset = DynamicConstant.objects.filter(is_active=True)
    serializer_class = DynamicConstantSerializer
    pagination_class = None
