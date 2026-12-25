from .models import MauHuanLuyen, Benh, TrieuChung
import json
from rest_framework import serializers
class ThemMauHuanLuyenSerializer(serializers.Serializer):
    benh_du_doan = serializers.CharField(max_length=200)
    danh_sach_trieu_chung = serializers.ListField(child=serializers.CharField(max_length=200),allow_empty=False)
    def validate_benh_du_doan(self, value):
        if not value.strip():
            raise serializers.ValidationError("Tên bệnh không được để trống.")
        benh = Benh.objects.filter(ten_benh=value.strip()).first()
        if not benh:
            raise serializers.ValidationError("Không tìm thấy bệnh trong bảng Benh.")
        return benh
    def validate_danh_sach_trieu_chung(self, value):
        ds_tc = []
        for tc in value:
            if not isinstance(tc, str) or not tc.strip():
                raise serializers.ValidationError("Mỗi triệu chứng phải là chuỗi hợp lệ và không được để trống.")
            ds_tc.append(tc.strip())
        hop_le = set(TrieuChung.objects.filter(ten_trieu_chung__in=ds_tc).values_list("ten_trieu_chung", flat=True))
        khong_ton_tai = [tc for tc in ds_tc if tc not in hop_le]
        if khong_ton_tai:
            raise serializers.ValidationError("Triệu chứng không tồn tại")
        return ds_tc
    def create(self, validated_data):
        benh = validated_data["benh_du_doan"]
        ds_tc = validated_data["danh_sach_trieu_chung"]
        return MauHuanLuyen.objects.create(
            benh_du_doan=benh,
            danh_sach_trieu_chung=json.dumps(ds_tc, ensure_ascii=False),
        )

class XoaMauHuanLuyenSerializer(serializers.Serializer):
    id =  serializers.IntegerField(min_value=1)
    def validate_id(self, value):
        if not MauHuanLuyen.objects.filter(id=value).exists():
            raise serializers.ValidationError(
                f"Không tìm thấy mẫu huấn luyện cần xóa."
            )
        return value