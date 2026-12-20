from pathlib import Path
from rest_framework import serializers
from sklearn.ensemble import RandomForestClassifier
from django.utils import timezone
import numpy as np
import pandas as pd
from .models import LichSuDuDoan, Benh

class DuDoanBenhSerializer(serializers.Serializer):
    trieu_chung = serializers.ListField(child=serializers.CharField(max_length=200),allow_empty=False)
    def validate_trieu_chung(self, value):
        cleaned = []
        for tc in value:
            if not isinstance(tc, str) or not tc.strip():
                raise serializers.ValidationError("Mỗi triệu chứng phải là chuỗi hợp lệ và không được để trống.")
            cleaned.append(tc.strip())
        return cleaned

    def du_doan_benh(self):
        BASE_DIR = Path(__file__).resolve().parent.parent
        CSV_PATH = BASE_DIR / "Training.csv"

        ds_trieu_chung = self.validated_data["trieu_chung"]
        df = pd.read_csv(CSV_PATH)
        feature_cols = []
        for col in df.columns:
            if col != "prognosis":
                feature_cols.append(col)
        x = df[feature_cols]
        y = df["prognosis"]
        model = RandomForestClassifier(n_estimators=200,random_state=42,n_jobs=-1,)
        model.fit(x, y)
        vector_dau_vao = []
        for col in feature_cols:
            if(col in ds_trieu_chung):
                vector_dau_vao.append(1)
            else:
                vector_dau_vao.append(0)
        vector_dau_vao = np.array(vector_dau_vao).reshape(1,-1)

        xac_suat = model.predict_proba(vector_dau_vao)[0]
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
        benh_obj = Benh.objects.filter(ten_benh=ten_benh).first()
        if not benh_obj:
            return None
        thoi_gian = timezone.localtime()
        return LichSuDuDoan.objects.create(
            ten_dang_nhap=user,
            trieu_chung_da_nhap=trieu_chung,
            ten_benh_du_doan=benh_obj,
            thoi_gian=thoi_gian,
        )