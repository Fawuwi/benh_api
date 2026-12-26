from rest_framework import serializers
from .models import Benh, MauHuanLuyen, LichSuDuDoan

class ThemBenhSerializer(serializers.Serializer):
    ten_benh = serializers.CharField(max_length=200)
    mo_ta = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    loi_khuyen = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    chi_phi_kham = serializers.IntegerField(min_value=0, required=False, default=0)
    def validate_ten_benh(self, value):
        if not value.strip():
            raise serializers.ValidationError("Tên bệnh không được để trống.")
        if Benh.objects.filter(ten_benh=value.strip()).exists():
            raise serializers.ValidationError("Tên bệnh đã tồn tại.")
        return value.strip()
    def create(self, validated_data):
        return Benh.objects.create(
            ten_benh=validated_data["ten_benh"],
            mo_ta=validated_data.get("mo_ta"),
            loi_khuyen=validated_data.get("loi_khuyen"),
            chi_phi_kham=validated_data.get("chi_phi_kham", 0)
        )
class XoaBenhSerializer(serializers.Serializer):
    ten_benh = serializers.CharField(max_length=200)
    def validate_ten_benh(self, value):
        if not value.strip():
            raise serializers.ValidationError("Tên bệnh không được để trống.")
        if not Benh.objects.filter(ten_benh=value.strip()).exists():
            raise serializers.ValidationError("Không tìm thấy bệnh cần xóa.")
        if (MauHuanLuyen.objects.filter(benh_du_doan=value.strip()).exists()
                or LichSuDuDoan.objects.filter(ten_benh_du_doan=value.strip()).exists()):
            raise serializers.ValidationError("Bệnh đang có trong mẫu huấn luyện hoặc lịch sử dự đoán.")
        return value.strip()

class SuaBenhSerializer(serializers.Serializer):
    ten_benh = serializers.CharField(max_length=200)
    mo_ta = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    loi_khuyen = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    chi_phi_kham = serializers.IntegerField(min_value=0, required=False)
    def validate_ten_benh(self, value):
        if not value.strip():
            raise serializers.ValidationError("Tên bệnh không được để trống.")
        if not Benh.objects.filter(ten_benh=value.strip()).exists():
            raise serializers.ValidationError("Không tìm thấy bệnh cần cập nhật.")
        return value.strip()
    def update(self, instance, validated_data):
        if "mo_ta" in validated_data:
            instance.mo_ta = validated_data["mo_ta"]
        if "loi_khuyen" in validated_data:
            instance.loi_khuyen = validated_data["loi_khuyen"]
        if "chi_phi_kham" in validated_data:
            instance.chi_phi_kham = validated_data["chi_phi_kham"]
        instance.save()
        return instance

class TimBenhTheoTenSerializer(serializers.Serializer):
    ten_benh = serializers.CharField(max_length=200)
    def validate_ten_benh(self, value):
        if not value.strip():
            raise serializers.ValidationError("Tên bệnh không được để trống.")
        if not Benh.objects.filter(ten_benh=value.strip()).exists():
            raise serializers.ValidationError("Không tìm thấy bệnh cần tìm.")
        return value.strip()
