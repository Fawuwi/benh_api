from django.db import models

# Create your models here.
class NguoiDung(models.Model):
    ten_dang_nhap = models.CharField(primary_key=True, max_length=100, db_column="ten_dang_nhap")
    mat_khau = models.CharField(max_length=255, db_column="mat_khau")
    ten_vai_tro = models.CharField(max_length=50, default="User", db_column="ten_vai_tro")
    class Meta:
        managed = False
        db_table = "NguoiDung"

class Benh(models.Model):
    ten_benh = models.CharField(primary_key=True, max_length=200, db_column="ten_benh")
    mo_ta = models.TextField(blank=True, null=True, db_column="mo_ta")
    loi_khuyen = models.TextField(blank=True, null=True, db_column="loi_khuyen")
    chi_phi_kham = models.IntegerField(default=200000, db_column="chi_phi_kham")
    class Meta:
        managed = False
        db_table = "Benh"

class TrieuChung(models.Model):
    ten_trieu_chung = models.CharField(primary_key=True, max_length=200, db_column="ten_trieu_chung")
    do_nghiem_trong = models.IntegerField(default=1, db_column="do_nghiem_trong")
    class Meta:
        managed = False
        db_table = "TrieuChung"

class Benh_TrieuChung(models.Model):
    ten_benh = models.ForeignKey(Benh, on_delete=models.DO_NOTHING, db_column="ten_benh", to_field="ten_benh")
    ten_trieu_chung = models.ForeignKey(TrieuChung, on_delete=models.DO_NOTHING, db_column="ten_trieu_chung", to_field="ten_trieu_chung")
    tan_suat = models.FloatField(default=0.0, db_column="tan_suat")
    class Meta:
        managed = False
        db_table = "Benh_TrieuChung"

class LichSuDuDoan(models.Model):
    id = models.AutoField(primary_key=True, db_column="id")
    ten_dang_nhap = models.ForeignKey(NguoiDung, on_delete=models.DO_NOTHING, db_column="ten_dang_nhap", to_field="ten_dang_nhap")
    trieu_chung_da_nhap = models.TextField(db_column="trieu_chung_da_nhap")
    ten_benh_du_doan = models.ForeignKey(Benh, on_delete=models.DO_NOTHING, db_column="ten_benh_du_doan", to_field="ten_benh")
    thoi_gian = models.DateTimeField(auto_now_add=True, db_column="thoi_gian")
    class Meta:
        managed = False
        db_table = "LichSuDuDoan"