# PHAN_TICH — Bài 11: Thiết bị dùng chung nhiều tài khoản

## 1. Phân tích Input/Output

Quy ước: `logins` là `list[tuple[str, str]]` gồm các cặp `(mã tài khoản, mã thiết bị)`; `limit` là `int`.

| Hàm | Đầu vào | Trả về (trường hợp thường) |
|---|---|---|
| `shared_devices(logins, limit)` | `logins`, `limit` | `dict[str, list[str]]`: thiết bị → các tài khoản khác nhau (theo thứ tự gặp lần đầu), chỉ thiết bị có ≥ `limit` tài khoản; thiết bị theo thứ tự xuất hiện đầu tiên |
| `suspicious_accounts(logins, limit)` | như trên | `list[str]`: mỗi tài khoản đáng ngờ đúng một lần, theo thứ tự trong kết quả `shared_devices` |
| `alert_lines(logins, limit)` | như trên | `list[str]`: một dòng mỗi thiết bị đáng ngờ, hoặc `["Không có thiết bị đáng ngờ"]` |

Từng bẫy:

| Bẫy | `shared_devices` | `suspicious_accounts` | `alert_lines` |
|---|---|---|---|
| 1. Đăng nhập lại | cặp đã có thì bỏ qua, tài khoản chỉ tính một lần | không trùng | số tài khoản trong dòng không bị thổi phồng |
| 2. Viết khác kiểu | `dev-a1`, ` DEV-A1 ` → `DEV-A1`; `kh006` → `KH006` | mã đã chuẩn hóa (in hoa) | mã đã chuẩn hóa |
| 3. Tài khoản ở nhiều thiết bị | xuất hiện ở cả hai list thiết bị | chỉ một lần | xuất hiện ở cả hai dòng (đúng, vì mỗi dòng là một thiết bị) |
| 4. `limit` ≤ 1 / nhật ký rỗng | `ValueError: Ngưỡng phải từ 2 trở lên`; nhật ký rỗng → `{}` | `ValueError`; rỗng → `[]` | `ValueError`; rỗng → `["Không có thiết bị đáng ngờ"]` |
| 5. Dữ liệu lớn | O(n) | O(n) | O(n) |

## 2. Thiết kế giải pháp

**Cấu trúc nhận biết "tài khoản này đã được tính trên thiết bị này chưa".** Dùng `set` các cặp `(tài khoản, thiết bị)`. Tra `pair in seen` là O(1) trung bình nhờ bảng băm. Song song đó, `dict accounts_of` (thiết bị → list tài khoản) giữ thứ tự: dict nhớ thứ tự chèn, nên thứ tự thiết bị và thứ tự tài khoản đều ổn định giữa các lần chạy, không phụ thuộc thứ tự của set.

**Vì sao khóa là tuple mà không phải list?** Phần tử của set phải hashable. Tuple bất biến nên băm được, còn list khả biến nên `{["KH1","A"]}` báo `TypeError: unhashable type: 'list'`. Tuple cũng đúng nghĩa "cặp cố định".

## 3. Chạy tay `shared_devices(logins, 3)`

Nhật ký kịch bản (sau chuẩn hóa) và các cấu trúc phụ sau mỗi lượt:

| # | Lượt đăng nhập | Cặp đã có trong `seen`? | `accounts_of` sau lượt |
|---|---|---|---|
| 1 | KH001, `dev-a1` → DEV-A1 | chưa → thêm | A1:[KH001] |
| 2 | KH002, DEV-B7 | chưa → thêm | A1:[KH001]; B7:[KH002] |
| 3 | KH003, DEV-A1 | chưa → thêm | A1:[KH001, KH003]; B7:[KH002] |
| 4 | KH001, DEV-A1 | **rồi → bỏ qua** | không đổi |
| 5 | KH004, `DEV-A1 ` → DEV-A1 | chưa → thêm | A1:[KH001, KH003, KH004]; B7:[KH002] |
| 6 | KH005, DEV-C3 | chưa → thêm | …; C3:[KH005] |
| 7 | KH002, DEV-C3 | chưa → thêm (KH002 đã ở B7, nhưng cặp mới) | …; C3:[KH005, KH002] |
| 8 | `kh006` → KH006, DEV-B7 | chưa → thêm | …; B7:[KH002, KH006] |
| 9 | KH005, DEV-B7 | chưa → thêm | …; B7:[KH002, KH006, KH005] |

Lọc `len ≥ 3`: còn `DEV-A1` (3) và `DEV-B7` (3); `DEV-C3` (2) bị loại. Với ngưỡng 2, `DEV-C3` cũng vào kết quả, nhưng KH005 và KH002 đã có từ B7 nên `suspicious_accounts` không thêm lại (Bẫy 3 ngay trong kịch bản).

## 4. So sánh hai cách kiểm tra đăng nhập lại

Thiết bị có m tài khoản:

| Cách | Mỗi lần kiểm tra | Tổng cho m tài khoản trên một thiết bị |
|---|---|---|
| `account in accounts_of[device]` (list) | O(m) (quét tuần tự) | O(m²) |
| `(account, device) in seen` (set các cặp) | O(1) trung bình | O(m) |

Với một thiết bị bị lạm dụng m = 10.000 tài khoản, cách list tốn cỡ 5·10⁷ phép so sánh, còn set chỉ cỡ 10⁴ lần tra. Set đổi thêm O(n) bộ nhớ để lấy tốc độ, và cái giá đó đáng.

## 5. Vì sao kiểm tra `limit` nằm ở đầu hàm?

- **Lỗi sớm, rõ ràng:** `limit` sai là lỗi của người gọi, nên báo ngay trước khi tốn công duyệt 400.000 lượt.
- **Nhất quán:** với nhật ký rỗng, vòng lặp không chạy. Nếu kiểm tra nằm sau vòng lặp hoặc trong nhánh, `shared_devices([], 1)` sẽ trả `{}` thay vì báo lỗi, tức ngưỡng sai bị lọt qua. Bẫy 4 đòi báo lỗi cả khi nhật ký rỗng.
- **An toàn dữ liệu:** `limit` = 1 sẽ liệt kê mọi thiết bị, và danh sách này dùng để khóa ưu đãi tự động của khách thật. Phải chặn từ cửa.

## 6. Bộ dữ liệu thử (tính tay trước, so với kết quả chạy thật)

| # | Bẫy | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | 1 | `[("KH1","D"),("KH1","D"),("KH2","D")]`, limit=2 | `{"D": ["KH1","KH2"]}` | `{'D': ['KH1', 'KH2']}` ✔ |
| 2 | 1 | cùng nhật ký, limit=3 (chỉ 2 tài khoản khác nhau) | `{}` | `{}` ✔ |
| 3 | 2 | `[("kh006","dev-a1"),(" KH006 ","DEV-A1"),("KH007"," DEV-A1 ")]`, limit=2 | `{"DEV-A1": ["KH006","KH007"]}` | `{'DEV-A1': ['KH006', 'KH007']}` ✔ |
| 4 | 3 | `suspicious_accounts([("KH1","A"),("KH2","A"),("KH1","B"),("KH3","B")], 2)` | `["KH1","KH2","KH3"]` | `['KH1', 'KH2', 'KH3']` ✔ |
| 5 | 4 | `shared_devices([("KH1","D")], 1)` | `ValueError: Ngưỡng phải từ 2 trở lên` | đúng thông báo ✔ |
| 6 | 4 | `alert_lines([], 0)` và `alert_lines([], -3)` | `ValueError` (ngưỡng sai, dù rỗng) | cả hai `ValueError` ✔ |
| 7 | 4 | nhật ký rỗng, limit=2 | `{}`, `[]`, `["Không có thiết bị đáng ngờ"]` | `{} [] ['Không có thiết bị đáng ngờ']` ✔ |
| 8 | 5 | 400.000 lượt, 50.000 thiết bị, limit=2 | < 3 giây | 0,458 s (49.853 thiết bị đáng ngờ) ✔ |

Dòng 8 đo trên Python 3.13, Xeon 2,3 GHz, dữ liệu ngẫu nhiên (seed 1).

## 7. Độ phức tạp

n = số lượt đăng nhập, d = số thiết bị, a = số tài khoản đáng ngờ.

| Hàm | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `shared_devices` | O(n) | O(n) | một vòng duyệt, mỗi lượt gồm chuẩn hóa, một lần tra/thêm set và một `setdefault` đều O(1) trung bình; lọc thiết bị O(d). `seen` và `accounts_of` tối đa n phần tử |
| `suspicious_accounts` | O(n) | O(n) | gọi `shared_devices` rồi duyệt tối đa n tài khoản; set `listed` kiểm tra trùng O(1) |
| `alert_lines` | O(n) | O(n) | gọi `shared_devices`, rồi dựng một dòng mỗi thiết bị bằng `join` (tổng chiều dài tỉ lệ số tài khoản) |
