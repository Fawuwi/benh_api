from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import BasePermission
from .models import NguoiDung

class XacThuc(BaseAuthentication):
    def authenticate(self, request):
        username = request.headers.get("X-Username")
        if not username:
            return None
        try:
            user = NguoiDung.objects.get(ten_dang_nhap=username)
        except NguoiDung.DoesNotExist:
            raise AuthenticationFailed("Tài khoản không tồn tại.")
        return (user, None)

class IsUser(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and getattr(request.user, "ten_dang_nhap", None))
class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and getattr(request.user, "ten_vai_tro", "").lower() == "admin"
        )