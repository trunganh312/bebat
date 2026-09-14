from rest_framework import serializers
from .models import DynamicConstant

class DynamicConstantSerializer(serializers.ModelSerializer):
    group_display = serializers.CharField(source="get_group_display", read_only=True)
    data_type_display = serializers.CharField(source="get_data_type_display", read_only=True)

    class Meta:
        model = DynamicConstant
        fields = [
            "id", "key", "value", "group", "group_display",
            "data_type", "data_type_display", "description",
            "is_active", "created_at", "updated_at"
        ]
