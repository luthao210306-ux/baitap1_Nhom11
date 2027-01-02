"""Cấu hình chung. Đổi bằng biến môi trường, không cần sửa code."""
import os

BASE_URL = os.getenv("BASE_URL", "http://127.0.0.1:8001")

SV_USERNAME = os.getenv("SV_USERNAME", "")
SV_PASSWORD = os.getenv("SV_PASSWORD", "")
SV_EMAIL = os.getenv("SV_EMAIL", "")
# Tài khoản riêng cho test nhập sai mật khẩu (sai 5 lần liên tiếp sẽ bị khóa 15 phút)
SV_USERNAME_SAI = os.getenv("SV_USERNAME_SAI", "sv002")

REMEMBER_PREFIX = "remember_"
CAPTURE = os.getenv("CAPTURE") == "1"    # 1 = chụp ảnh mọi test case
