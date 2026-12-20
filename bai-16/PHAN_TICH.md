# PHAN_TICH — Bài 16: Điểm trung bình đánh giá tài xế

## 1. Phân tích Input/Output

`ratings`: `list[tuple[str, Any]]` gồm `(mã tài xế, số sao)`. `drivers`: `list[str]`. `threshold`: số thực.

| Hàm | Trả về (trường hợp thường) |
|---|---|
| `averages_v1/v2(ratings, drivers)` | `dict[str, tuple[float|None, int]]`: mã đã chuẩn hóa → (trung bình làm tròn 2 chữ số, số đánh giá hợp lệ), theo thứ tự `drivers` |
| `warning_lines(ratings, drivers, threshold)` | `list[str]`: mỗi tài xế có ≥ 3 đánh giá hợp lệ và trung bình < `threshold` một dòng `TX1002: 3.33 sao (3 đánh giá) - cần nhắc nhở`; không có ai thì `["Không có tài xế cần nhắc nhở"]` |

| Bẫy | Hành vi |
|---|---|
| 1. Số sao sai (0, 6, 4.5, `"5"`) | `is_valid_stars` trả False → bỏ qua, không vào tổng lẫn số đánh giá. Lưu ý: hàm có sẵn dùng `isinstance(stars, int)` nên `True` (là `int`) vẫn được tính là 1 sao; bài giữ nguyên hàm có sẵn |
| 2. Chưa có đánh giá hợp lệ | `(None, 0)`, không chia cho 0 (kiểm tra `count` trước), không bị cảnh báo vì `count < 3` |
| 3. Ít đánh giá (1–2) | có trong `averages_*` nhưng `warning_lines` bỏ qua vì chưa đủ 3 |
| 4. Viết khác kiểu / ngoài danh sách | `tx1001`, ` TX1001 ` → `TX1001`; tài xế không có trong `drivers` bị bỏ, không ảnh hưởng ai |
| 5. Tuần lớn | `warning_lines` dùng giải pháp O(n + k) |

## 2. Hai giải pháp

### Giải pháp 1 — Vét cạn theo tài xế (`averages_v1`)
Với từng tài xế trong `drivers`, duyệt lại toàn bộ danh sách đánh giá, cộng tổng và đếm những đánh giá hợp lệ khớp mã. Đơn giản, đúng ngay, nhưng đọc lại dữ liệu k lần.

```
for mỗi tài xế d trong drivers:
    tổng ← 0; đếm ← 0
    for mỗi (mã, sao) trong ratings:
        nếu sao hợp lệ và chuẩn_hóa(mã) = d: tổng += sao; đếm += 1
    kết quả[d] ← (round(tổng/đếm, 2), đếm) nếu đếm > 0, ngược lại (None, 0)
```

Minh họa với 12 đánh giá ở ví dụ: TX1001 → (14, 3) → 4,67; TX1002 → (10, 3) → 3,33; TX1003 → (11, 3) → 3,67; TX1004 → (0, 0) → `(None, 0)`.

### Giải pháp 2 — Một lượt, dict tổng/đếm (`averages_v2`)
Khởi tạo dict `mã → [tổng, đếm]` cho mọi tài xế cần xét (giữ thứ tự `drivers`), rồi duyệt đánh giá đúng một lần: đánh giá hợp lệ của tài xế có trong dict thì cộng ngay vào mục tương ứng (tra dict O(1)). Cuối cùng chia ra trung bình.

```
tổng_đếm ← dict {chuẩn_hóa(d): [0, 0] for d in drivers}
for mỗi (mã, sao) trong ratings:
    nếu sao hợp lệ và chuẩn_hóa(mã) có trong tổng_đếm:
        tổng_đếm[mã][0] += sao; tổng_đếm[mã][1] += 1
kết quả ← {d: (round(t/c, 2), c) nếu c > 0, ngược lại (None, 0)}
```

## 3. Chạy tay 12 đánh giá của kịch bản

Danh sách (sau chuẩn hóa): ① TX1001·5 ② TX1002·3 ③ TX1001·4 (`tx1001 `) ④ TX1003·4 ⑤ TX1002·4 ⑥ TX1002·3 ⑦ TX1003·**6** (sai) ⑧ TX1003·3 ⑨ TX1002·**0** (sai) ⑩ TX1009·5 (ngoài danh sách) ⑪ TX1003·4 ⑫ TX1001·5.

**Giải pháp 1 — sau mỗi tài xế** (4 lượt duyệt qua cả 12 đánh giá = 48 lần xét):

| Tài xế | Đánh giá được tính | (tổng, đếm) | Trung bình |
|---|---|---|---|
| TX1001 | ①③⑫ | (14, 3) | 4,67 |
| TX1002 | ②⑤⑥ (⑨ bị loại) | (10, 3) | 3,33 |
| TX1003 | ④⑧⑪ (⑦ bị loại) | (11, 3) | 3,67 |
| TX1004 | không có | (0, 0) | None |

**Giải pháp 2 — sau mỗi đánh giá** (1 lượt duyệt qua danh sách đánh giá):

| Bước | 1001 | 1002 | 1003 | Ghi chú |
|---|---|---|---|---|
| ① | (5,1) | (0,0) | (0,0) | |
| ② | (5,1) | (3,1) | (0,0) | |
| ③ | (9,2) | (3,1) | (0,0) | |
| ④ | (9,2) | (3,1) | (4,1) | |
| ⑤ | (9,2) | (7,2) | (4,1) | |
| ⑥ | (9,2) | (10,3) | (4,1) | |
| ⑦ | (9,2) | (10,3) | (4,1) | sao = 6, bỏ qua |
| ⑧ | (9,2) | (10,3) | (7,2) | |
| ⑨ | (9,2) | (10,3) | (7,2) | sao = 0, bỏ qua |
| ⑩ | (9,2) | (10,3) | (7,2) | TX1009 không có trong dict, bỏ qua |
| ⑪ | (9,2) | (10,3) | (11,3) | |
| ⑫ | (14,3) | (10,3) | (11,3) | |

TX1004 giữ (0, 0) → `(None, 0)`. Hai giải pháp cho cùng kết quả. Với `threshold = 3,8`: TX1002 (3,33) và TX1003 (3,67) bị nhắc; TX1001 (4,67) thì không.

## 4. Đo thời gian

Môi trường: Python 3.13.18, Linux x86_64, Intel Xeon 2,3 GHz (2 nhân, máy ảo đám mây). Dữ liệu ngẫu nhiên, k = n/10 tài xế, sao 1–5. `timeit.repeat` lấy giá trị nhỏ nhất (v1 n = 40.000 chỉ đo một lần vì quá lâu). Đếm phép so sánh bằng biến đếm: v1 tốn đúng n·k lần xét một đánh giá; v2 tốn n lần tra dict.

| n | k | v1 (giây) | v2 (giây) | v1 / v2 | Số lần xét v1 (n·k) | Số lần tra v2 |
|---|---|---|---|---|---|---|
| 10.000 | 1.000 | 0,972 | 0,0019 | ≈ 515× | 10.000.000 | 10.000 |
| 20.000 | 2.000 | 3,886 | 0,0039 | ≈ 993× | 40.000.000 | 20.000 |
| 40.000 | 4.000 | 15,657 | 0,0084 | ≈ 1860× | 160.000.000 | 40.000 |

Nhân đôi n thì k cũng nhân đôi, nên v1 tăng ≈ 4 lần (bậc hai) còn v2 tăng ≈ 2 lần (tuyến tính). Khớp với Big-O. Tuần thật (n = 200.000, k = 20.000) v1 cần n·k = 4·10⁹ lần xét, ngoại suy từ số đo ở trên khoảng 6–7 phút, còn `warning_lines` chạy dưới 2 giây (test trong bài: dưới 2 giây).

## 5. Bảng so sánh 5 tiêu chí

| Tiêu chí | Giải pháp 1 (vét cạn) | Giải pháp 2 (dict một lượt) |
|---|---|---|
| Thời gian | O(n·k) | O(n + k) |
| Bộ nhớ phụ | O(k) (chỉ dict kết quả) | O(k) (dict tổng/đếm rồi dict kết quả) |
| Kết quả đo (n = 40.000) | 15,7 s | 0,008 s |
| Dễ đọc / bảo trì | rất dễ: logic từng tài xế độc lập, dễ đối chiếu bằng mắt | dễ: dict tra cứu quen thuộc; cần hiểu "đánh giá ngoài danh sách thì bỏ" |
| Phù hợp bối cảnh | không: tuần thật 200.000 đánh giá × 20.000 tài xế | có: đáp ứng giới hạn 2 giây |

## 6. Lựa chọn

`warning_lines` dùng **giải pháp 2**. Lý do dựa trên bảng: ở quy mô thật của bài (n = 200.000, k = 20.000) giải pháp 1 cần ~4·10⁹ lần xét, tức khoảng 6–7 phút theo số đo ở mục 4, không thể đạt giới hạn 2 giây. Giải pháp 2 chỉ đọc dữ liệu một lần, đo thực tế cho tỉ lệ nhanh hơn hàng nghìn lần và còn rộng hơn khi dữ liệu lớn dần. Hai giải pháp tốn bộ nhớ cùng bậc O(k) và độ khó đọc tương đương, nên không có điểm gì bù lại cho sự chậm của giải pháp 1. Giải pháp 1 vẫn được giữ làm "đáp án tham chiếu" chậm nhưng hiển nhiên đúng; test so sánh hai giải pháp trên 200 bộ dữ liệu ngẫu nhiên để bắt lỗi của giải pháp 2.

## 7. Độ phức tạp từng hàm

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize`, `is_valid_stars` | O(L) theo độ dài mã (xem như O(1)) / O(1) | O(1) |
| `averages_v1` | O(n·k) | O(k) |
| `averages_v2` | O(n + k) | O(k) |
| `warning_lines` | O(n + k) | O(k) |
