from rest_framework import serializers
from .models import NguoiDung
from django.contrib.auth.hashers import make_password

class RegisterSerializer(serializers.Serializer):
    ten_dang_nhap = serializers.CharField(max_length=100)
    mat_khau = serializers.CharField(write_only=True, min_length=4, max_length=255)
    ten_vai_tro = serializers.ChoiceField(choices=["User", "Admin"],required=False,default="User")
    def validate_ten_dang_nhap(self, value):
        if NguoiDung.objects.filter(ten_dang_nhap=value).exists():
            raise serializers.ValidationError("Tên đăng nhập đã tồn tại.")
        return value
    def create(self, validated_data):
        return NguoiDung.objects.create(
            ten_dang_nhap=validated_data["ten_dang_nhap"],
            mat_khau=make_password(validated_data["mat_khau"]),
            ten_vai_tro=validated_data.get("ten_vai_tro", "User"),
        )

class LoginSerializer(serializers.Serializer):
    ten_dang_nhap = serializers.CharField(max_length=100)
    mat_khau = serializers.CharField(write_only=True)
    def validate_ten_dang_nhap(self, value):
        if not value.strip():
            raise serializers.ValidationError("Vui lòng nhập tên đăng nhập.")
        return value.strip()
    def validate_mat_khau(self, value):
        if not value:
            raise serializers.ValidationError("Vui lòng nhập mật khẩu.")
        return value