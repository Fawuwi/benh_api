from rest_framework import serializers
from .models import TrieuChung

class ThemTrieuChungSerializer(serializers.Serializer):
    ten_trieu_chung = serializers.CharField(max_length=200)
    do_nghiem_trong = serializers.IntegerField(min_value=1, default=1)
    def validate_ten_trieu_chung(self, value):
        if not value.strip():
            raise serializers.ValidationError("Tên triệu chứng không được để trống.")
        if TrieuChung.objects.filter(ten_trieu_chung=value.strip()).exists():
            raise serializers.ValidationError("Triệu chứng đã tồn tại.")
        return value.strip()
    def create(self, validated_data):
        return TrieuChung.objects.create(
            ten_trieu_chung=validated_data['ten_trieu_chung'],
            do_nghiem_trong=validated_data['do_nghiem_trong']
        )

class XoaTrieuChungSerializer(serializers.Serializer):
    ten_trieu_chung = serializers.CharField(max_length=200)
    def validate_ten_trieu_chung(self, value):
        if not value.strip():
            raise serializers.ValidationError("Tên triệu chứng không được để trống.")
        if not TrieuChung.objects.filter(ten_trieu_chung=value.strip()).exists():
            raise serializers.ValidationError("Không tìm thấy triệu chứng cần xóa.")
        return value.strip()

class SuaTrieuChungSerializer(serializers.Serializer):
    ten_trieu_chung = serializers.CharField(max_length=200)
    do_nghiem_trong = serializers.IntegerField(min_value=1)
    def validate_ten_trieu_chung(self, value):
        if not value.strip():
            raise serializers.ValidationError("Tên triệu chứng không được để trống.")
        if not TrieuChung.objects.filter(ten_trieu_chung=value.strip()).exists():
            raise serializers.ValidationError("Không tìm thấy triệu chứng cần cập nhật.")
        return value.strip()
    def update(self, instance, validated_data):
        instance.do_nghiem_trong = validated_data["do_nghiem_trong"]
        instance.save()
        return instance

