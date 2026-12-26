import json

from rest_framework import serializers
from sklearn.ensemble import RandomForestClassifier

from .models import Benh, LichSuDuDoan, MauHuanLuyen, TrieuChung


class DuDoanBenhSerializer(serializers.Serializer):
    trieu_chung = serializers.ListField(child=serializers.CharField(max_length=200), allow_empty=False)
    def validate_trieu_chung(self, value):
        ds_hop_le = set(TrieuChung.objects.values_list("ten_trieu_chung", flat=True))
        ds_ko_hl = [tc for tc in value if tc not in ds_hop_le]
        if ds_ko_hl:
            raise serializers.ValidationError(
                "Có triệu chứng không tồn tại"
            )
        return value

    def du_doan_benh(self):
        ds_cot = list(
            TrieuChung.objects.order_by("ten_trieu_chung")
            .values_list("ten_trieu_chung", flat=True)
        )
        x, y = [], []
        for mau in MauHuanLuyen.objects.all():
            ds_mau = json.loads(mau.danh_sach_trieu_chung)
            x.append([1 if cot in ds_mau else 0 for cot in ds_cot])
            y.append(mau.benh_du_doan_id)
        if not x:
            raise serializers.ValidationError("Chưa có dữ liệu huấn luyện.")

        mo_hinh = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
        mo_hinh.fit(x, y)

        ds_nhap = self.validated_data["trieu_chung"]
        vector = [1 if cot in ds_nhap else 0 for cot in ds_cot]
        xac_suat = mo_hinh.predict_proba([vector])[0]
        vi_tri = xac_suat.argmax()

        return {
            "ten_benh": str(mo_hinh.classes_[vi_tri]),
            "ti_le": round(float(xac_suat[vi_tri]) * 100, 2),
        }

    def luu_lich_su_du_doan(self, user, ket_qua):
        LichSuDuDoan.objects.create(
            ten_dang_nhap=user,
            trieu_chung_da_nhap=", ".join(self.validated_data["trieu_chung"]),
            ten_benh_du_doan=Benh.objects.get(ten_benh=ket_qua["ten_benh"]),
        )