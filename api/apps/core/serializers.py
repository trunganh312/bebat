from rest_framework import serializers
from .models import DynamicConstant, BrandProfile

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


class BrandProfileSerializer(serializers.ModelSerializer):
    tone_of_voice_display = serializers.CharField(source="get_tone_of_voice_display", read_only=True)
    hook_style_display = serializers.CharField(source="get_hook_style_display", read_only=True)
    effective_system_prompt = serializers.CharField(source="get_effective_system_prompt", read_only=True)

    class Meta:
        model = BrandProfile
        fields = "__all__"
