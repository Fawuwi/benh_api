from .models import LichSuDuDoan
from rest_framework import serializers

class XoaLichSuSerializer(serializers.Serializer):
    id = serializers.IntegerField(min_value=1)
    def validate_id(self, value):
        if not LichSuDuDoan.objects.filter(id=value).exists():
            raise serializers.ValidationError("Không tìm thấy lịch sử dự đoán cần xóa.")
        return value