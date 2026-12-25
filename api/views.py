from django.db.models import Model
from django.shortcuts import render
# Create your views here.
from django.contrib.auth.hashers import check_password
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.utils import timezone

from .tai_khoan import RegisterSerializer, LoginSerializer
from .benh import ThemBenhSerializer,XoaBenhSerializer,SuaBenhSerializer,TimBenhTheoTenSerializer
from .trieuchung import ThemTrieuChungSerializer, XoaTrieuChungSerializer, SuaTrieuChungSerializer
from .dudoan import DuDoanBenhSerializer
from .lichsududoan import XoaLichSuSerializer
from .mauhuanluyen import ThemMauHuanLuyenSerializer, XoaMauHuanLuyenSerializer
from .phanquyen import XacThuc, IsAdmin, IsUser

from .models import NguoiDung, Benh, TrieuChung, LichSuDuDoan, MauHuanLuyen


# TAI KHOAN
@api_view(["POST"])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(
            {
                "thong_bao": "Đăng ký tài khoản thành công.",
                "ten_dang_nhap": user.ten_dang_nhap,
                "ten_vai_tro": user.ten_vai_tro,
            },
            status=status.HTTP_201_CREATED,
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    tk = serializer.validated_data["ten_dang_nhap"]
    mk = serializer.validated_data["mat_khau"]
    user = NguoiDung.objects.filter(ten_dang_nhap=tk).first()
    if not user or not (check_password(mk, user.mat_khau) or mk == user.mat_khau):
        return Response(
            {"loi": "Sai tên đăng nhập hoặc mật khẩu."},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    return Response(
        {
            "thong_bao": "Đăng nhập thành công.",
            "ten_dang_nhap": user.ten_dang_nhap,
            "ten_vai_tro": user.ten_vai_tro,
        },
        status=status.HTTP_200_OK,
    )

# BENH
@api_view(["GET"])
@permission_classes([IsUser | IsAdmin])
def danh_sach_benh_view(request):
    data = Benh.objects.all()
    kq = []
    for b in data:
        kq.append({
            "ten_benh": b.ten_benh,
            "mo_ta": b.mo_ta,
            "loi_khuyen": b.loi_khuyen,
            "chi_phi_kham": b.chi_phi_kham
        })
    return Response(kq, status=status.HTTP_200_OK)

@api_view(["POST"])
@permission_classes([IsAdmin])
def them_benh_view(request):
    serializer = ThemBenhSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    benh = serializer.save()
    return Response(
        {
            "thong_bao": "Thêm bệnh thành công.",
            "ten_benh": benh.ten_benh,
            "mo_ta": benh.mo_ta,
            "loi_khuyen": benh.loi_khuyen,
            "chi_phi_kham": benh.chi_phi_kham,
        },
        status=status.HTTP_201_CREATED,
    )

@api_view(["DELETE"])
@permission_classes([IsAdmin])
def xoa_benh_view(request):
    serializer = XoaBenhSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    ten_can_xoa = serializer.validated_data["ten_benh"]
    Benh.objects.filter(ten_benh=ten_can_xoa).delete()
    return Response(
        {
            "thong_bao": "Xóa bệnh thành công.",
            "ten_benh": ten_can_xoa,
        },
        status=status.HTTP_200_OK,
    )

@api_view(["PUT", "PATCH"])
@permission_classes([IsAdmin])
def sua_benh_view(request):
    serializer = SuaBenhSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    ten_benh = serializer.validated_data["ten_benh"]
    benh = Benh.objects.get(ten_benh=ten_benh)
    benh_da_sua = serializer.update(benh, serializer.validated_data)
    return Response(
        {
            "thong_bao": "Cập nhật thông tin bệnh thành công.",
            "ten_benh": benh_da_sua.ten_benh,
            "mo_ta": benh_da_sua.mo_ta,
            "loi_khuyen": benh_da_sua.loi_khuyen,
            "chi_phi_kham": benh_da_sua.chi_phi_kham,
        },
        status=status.HTTP_200_OK,
    )

@api_view(["GET"])
@permission_classes([IsUser | IsAdmin])
def tim_benh_theo_ten_view(request):
    serializer = TimBenhTheoTenSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    benh_can_tim = serializer.validated_data["ten_benh"]
    benh = Benh.objects.filter(ten_benh=benh_can_tim).first()
    if not benh:
        return Response(
            {"loi": "Không tìm thấy bệnh cần tìm."},
            status=status.HTTP_404_NOT_FOUND,
        )
    return Response(
        {
            "ten_benh": benh.ten_benh,
            "mo_ta": benh.mo_ta,
            "loi_khuyen": benh.loi_khuyen,
            "chi_phi_kham": benh.chi_phi_kham,
        },
        status=status.HTTP_200_OK,
    )

#Trieu Chung
@api_view(["GET"])
@permission_classes([IsUser | IsAdmin])
def danh_sach_trieu_chung_view(request):
    data = TrieuChung.objects.all()
    kq = []
    for tc in data:
        kq.append({
            "ten_trieu_chung": tc.ten_trieu_chung,
            "do_nghiem_trong": tc.do_nghiem_trong
        })
    return Response(kq, status=status.HTTP_200_OK)

@api_view(["POST"])
@permission_classes([IsAdmin])
def them_trieu_chung_view(request):
    serializer = ThemTrieuChungSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    tc = serializer.save()
    return Response(
        {
            "thong_bao": "Thêm triệu chứng thành công.",
            "ten_trieu_chung": tc.ten_trieu_chung,
            "do_nghiem_trong": tc.do_nghiem_trong,
        },
        status=status.HTTP_201_CREATED,
    )

@api_view(["DELETE"])
@permission_classes([IsAdmin])
def xoa_trieu_chung_view(request):
    serializer = XoaTrieuChungSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    ten_can_xoa = serializer.validated_data["ten_trieu_chung"]
    TrieuChung.objects.filter(ten_trieu_chung=ten_can_xoa).delete()
    return Response(
        {
            "thong_bao": "Xóa triệu chứng thành công.",
            "ten_trieu_chung": ten_can_xoa,
        },
        status=status.HTTP_200_OK,
    )

@api_view(["PUT", "PATCH"])
@permission_classes([IsAdmin])
def sua_trieu_chung_view(request):
    serializer = SuaTrieuChungSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    ten_tc = serializer.validated_data["ten_trieu_chung"]
    tc = TrieuChung.objects.get(ten_trieu_chung=ten_tc)
    tc_da_sua = serializer.update(tc, serializer.validated_data)

    return Response(
        {
            "thong_bao": "Cập nhật triệu chứng thành công.",
            "ten_trieu_chung": tc_da_sua.ten_trieu_chung,
            "do_nghiem_trong": tc_da_sua.do_nghiem_trong,
        },
        status=status.HTTP_200_OK,
    )

#Du Doan + Luu Lich Su
@api_view(["POST"])
@permission_classes([IsUser])
def du_doan_benh_view(request):
    serializer = DuDoanBenhSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    ket_qua = serializer.du_doan_benh()
    lich_su = serializer.luu_lich_su_du_doan(request.user, ket_qua)
    return Response(ket_qua, status=status.HTTP_200_OK)

#Lich Su Du Doan
@api_view(["GET"])
@permission_classes([IsUser | IsAdmin])
def danh_sach_lich_su_view(request):
    user = request.user
    kq = []
    if(user.ten_vai_tro == "Admin"):
        data = LichSuDuDoan.objects.all().order_by("id")
        for ls in data:
            kq.append({
                "id": ls.id,
                "ten_dang_nhap": ls.ten_dang_nhap.ten_dang_nhap,
                "trieu_chung_da_nhap": ls.trieu_chung_da_nhap,
                "ten_benh_du_doan": ls.ten_benh_du_doan.ten_benh,
                "thoi_gian": ls.thoi_gian,
            })
    else:
        data = LichSuDuDoan.objects.filter(ten_dang_nhap=user.ten_dang_nhap).order_by("id")
        id = 1
        for ls in data:
            kq.append({
                "id": id,
                "trieu_chung_da_nhap": ls.trieu_chung_da_nhap,
                "ten_benh_du_doan": ls.ten_benh_du_doan.ten_benh,
                "thoi_gian": ls.thoi_gian,
            })
            id += 1
    return Response(kq, status=status.HTTP_200_OK)

@api_view(["DELETE"])
@permission_classes([IsAdmin])
def xoa_lich_su_view(request, lich_su_id=None):
    serializer = XoaLichSuSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    id_can_xoa = serializer.validated_data["id"]
    LichSuDuDoan.objects.filter(id=id_can_xoa).delete()
    return Response(
        {
            "thong_bao": "Xóa lịch sử thành công.",
            "id": id_can_xoa,
        },
        status=status.HTTP_200_OK,
    )

#MauHuanLuyen
@api_view(["POST"])
@permission_classes([IsAdmin])
def them_mau_huan_luyen_view(request):
    serializer = ThemMauHuanLuyenSerializer(data=request.data)
    if serializer.is_valid():
        mau = serializer.save()
        return Response(
            {
                "thong_bao": "Thêm mẫu huấn luyện thành công.",
                "id": mau.id,
                "benh_du_doan": mau.benh_du_doan.ten_benh,
                "danh_sach_trieu_chung": mau.danh_sach_trieu_chung,
            },
            status=status.HTTP_201_CREATED,
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(["DELETE"])
@permission_classes([IsAdmin])
def xoa_mau_huan_luyen_view(request):
    serializer = XoaMauHuanLuyenSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    id_can_xoa = serializer.validated_data["id"]
    MauHuanLuyen.objects.filter(id=id_can_xoa).delete()
    return Response(
        {
            "thong_bao": "Xóa mẫu huấn luyện thành công.",
            "id": id_can_xoa,
        },
        status=status.HTTP_200_OK,
    )