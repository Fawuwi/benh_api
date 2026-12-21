import json
from django.utils import timezone
import numpy as np
from rest_framework import serializers
from sklearn.ensemble import RandomForestClassifier

from .models import Benh, LichSuDuDoan, MauHuanLuyen, TrieuChung

def tao_day_trieu_chung(ds_trieu_chung):
    danh_sach_cot = list(
        TrieuChung.objects.order_by("ten_trieu_chung").values_list(
            "ten_trieu_chung", flat=True
        )
    )
    cot_id = {}
    vi_tri = 0
    for cot in danh_sach_cot:
        cot_id[cot] = vi_tri
        vi_tri += 1

    n_cot = len(danh_sach_cot)
    x, y = [], []
    for benh, ds_tc in MauHuanLuyen.objects.values_list(
        "benh_du_doan_id", "danh_sach_trieu_chung"
    ):
        if not benh:
            continue

        if isinstance(ds_tc, list):
            ds_tc_parsed = ds_tc
        elif isinstance(ds_tc, str) and ds_tc.strip():
            try:
                parsed = json.loads(ds_tc)
                ds_tc_parsed = parsed if isinstance(parsed, list) else []
            except json.JSONDecodeError:
                ds_tc_parsed = []
        else:
            ds_tc_parsed = []

        vec = [0] * n_cot
        for tc in ds_tc_parsed:
            if tc in cot_id:
                vec[cot_id[tc]] = 1
        x.append(vec)
        y.append(benh)

    vec_dau_vao = [0] * n_cot
    for tc in ds_trieu_chung:
        if tc in cot_id:
            vec_dau_vao[cot_id[tc]] = 1

    x_arr = (
        np.empty((0, n_cot), dtype=np.float32)
        if not x
        else np.array(x, dtype=np.float32)
    )
    return x_arr, np.array(y), np.array([vec_dau_vao], dtype=np.float32)


class DuDoanBenhSerializer(serializers.Serializer):
    trieu_chung = serializers.ListField(
        child=serializers.CharField(max_length=200),
        allow_empty=False,
    )

    def validate_trieu_chung(self, value):
        cleaned = []
        for tc in value:
            if not isinstance(tc, str) or not tc.strip():
                raise serializers.ValidationError(
                    "Mỗi triệu chứng phải là chuỗi hợp lệ và không được để trống."
                )
            cleaned.append(tc.strip())
        return cleaned

    def du_doan_benh(self):
        ds_trieu_chung = self.validated_data["trieu_chung"]

        x, y, vec_dau_vao = tao_day_trieu_chung(ds_trieu_chung)
        if x.shape[1] == 0:
            raise serializers.ValidationError(
                "Bảng TrieuChung chưa có dữ liệu."
            )
        if len(x) == 0 or len(np.unique(y)) == 0:
            raise serializers.ValidationError(
                "Bảng MauHuanLuyen chưa có dữ liệu huấn luyện hợp lệ."
            )

        model = RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            n_jobs=-1,
        )
        model.fit(x, y)

        xac_suat = model.predict_proba(vec_dau_vao)[0]
        chi_so_tot_nhat = int(np.argmax(xac_suat))
        ten_benh = str(model.classes_[chi_so_tot_nhat])
        ti_le = round(float(xac_suat[chi_so_tot_nhat]) * 100, 2)

        return {
            "ten_benh": ten_benh,
            "ti_le": ti_le,
        }

    def luu_lich_su_du_doan(self, user, ket_qua):
        if not user or not getattr(user, "ten_dang_nhap", None):
            return None

        ds_trieu_chung = self.validated_data.get("trieu_chung", [])
        trieu_chung = ", ".join(ds_trieu_chung)
        ten_benh = ket_qua["ten_benh"]
        benh_obj = (
            Benh.objects.filter(ten_benh=ten_benh).first()
            or Benh.objects.filter(ten_benh__iexact=ten_benh).first()
        )
        if not benh_obj:
            return None
        thoi_gian = timezone.localtime()
        return LichSuDuDoan.objects.create(
            ten_dang_nhap=user,
            trieu_chung_da_nhap=trieu_chung,
            ten_benh_du_doan=benh_obj,
            thoi_gian=thoi_gian,
        )