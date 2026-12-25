from django.urls import path
from . import views

urlpatterns = [
    path("auth/register/", views.register_view, name="register"),
    path("auth/login/", views.login_view, name="login"),

    path("benh/danhsach/", views.danh_sach_benh_view, name="danh_sach_benh"),
    path("benh/them/", views.them_benh_view,name = "them_benh"),
    path("benh/xoa/", views.xoa_benh_view,name = "xoa_benh"),
    path("benh/sua/", views.sua_benh_view, name="sua_benh"),
    path("benh/tim/", views.tim_benh_theo_ten_view, name="tim_benh_theo_ten"),

    path("tc/danhsach/", views.danh_sach_trieu_chung_view, name="danh_sach_trieu_chung"),
    path("tc/them/", views.them_trieu_chung_view, name="them_trieu_chung"),
    path("tc/xoa/", views.xoa_trieu_chung_view, name="xoa_trieu_chung"),
    path("tc/sua/", views.sua_trieu_chung_view, name="sua_trieu_chung"),

    path("dudoan/", views.du_doan_benh_view, name="du_doan_benh"),
    path("lichsu/", views.danh_sach_lich_su_view, name="danh_sach_lich_su"),
    path("lichsu/xoa/", views.xoa_lich_su_view, name="xoa_lich_su"),

    path("mauhuanluyen/them/", views.them_mau_huan_luyen_view, name="them_mau_huan_luyen"),
    path("mauhuanluyen/xoa/", views.xoa_mau_huan_luyen_view, name="xoa_mau_huan_luyen"),

]