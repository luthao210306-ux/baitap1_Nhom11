# Đổi mật khẩu và Tìm lớp học phần

## Chuẩn bị
1. Tạo database `software_testing_lab_selenium`, import file SQL được phát.
2. Sửa `.env`: `DB_DATABASE=software_testing_lab_selenium`, rồi `php artisan serve`.
3. Cần Python 3.10+ và Google Chrome.

## Chạy (PowerShell, tại thư mục này)
    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m pytest -v

Để chạy TC_CS_04..06: import `setup_data.sql` vào database, sau đó

    $env:CS_SETUP="1"; .venv\Scripts\python -m pytest -v

Chạy xong import `cleanup_data.sql`.

Kết quả nằm trong `artifacts/`: file `ket_qua_*.csv` và ảnh từng test case.
TC_PW_18 kiểm tra thủ công trong phpMyAdmin.

## Việc quản trị repo (nhóm trưởng)
- [ ] Repo `baitap1_Nhom11`, mời 4 thành viên với quyền write.
- [ ] Chép nội dung `starter` vào repo; không commit `.env`, `vendor/`.
- [ ] Settings → Actions → General: cho phép actions, Read and write, cho phép tạo PR.
- [ ] Settings → General: bật squash merging và auto-merge.
- [ ] Ruleset cho `main`: bắt buộc PR và status check `regression`.
- [ ] Mỗi thành viên một nhánh; kiểm tra Actions chạy xanh/đỏ.
- [ ] Chụp kết quả FAIL trên máy trước khi chép `phase1`.
- [ ] Sau khi giảng viên xác nhận: chép `phase1`, `phase2`, chụp CI và nút Xuất phiếu.
