# Phân tích và thiết kế: kỳ dòng tiền thấp nhất Techcombank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem dòng tiền từng ngày | Không nhập (chọn 1: str) | "Dòng tiền ròng (triệu đồng): +12, -5, ..." và "Có <n> ngày" | Danh sách gốc không bị sửa sau mọi thao tác |
| 2. Chọn giải pháp | Lựa chọn menu phụ "1" hoặc "2" (str) | "Đang dùng giải pháp <1 hoặc 2>" | Nhập khác "1", "2" -> "Lỗi: Giải pháp phải là 1 hoặc 2" (giữ nguyên giải pháp hiện tại) |
| 3. Tìm kỳ thấp nhất | Số ngày k (str, nguyên 1..n) | "Kỳ k ngày: ngày s đến e, dòng tiền ròng `tổng có dấu` triệu" (bằng nhau chọn kỳ sớm nhất) | k ngoài 1..n hoặc không phải số nguyên -> "Lỗi: Số ngày phải là số nguyên từ 1 đến n"; hàm nghiệp vụ trả None nếu k <= 0, k > n hoặc list rỗng |
| 4. Tìm cho nhiều độ dài kỳ | Chuỗi dạng "3; 5; 7" (str) | In lần lượt từng dòng kết quả cho mỗi độ dài k | Rỗng -> "Lỗi: Chưa nhập số ngày nào"; số thứ m sai -> "Lỗi: Số thứ <m>: Số ngày phải là số nguyên từ 1 đến <n>" |
| 5. Đo so sánh hai giải pháp | Không nhập (chọn 5: str) | Bảng "n \| giải pháp 1 (ms) \| giải pháp 2 (ms)" cho n = 2000, 4000, 8000 (k = n // 4) | Không có dữ liệu nhập từ người dùng |
| 6. Thoát | Chọn 6 (str) | In lời chào tạm biệt và thoát vòng lặp | Nhập menu khác 1-6 -> "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6." |

## 2. Luồng chương trình

```text
1. Khởi tạo dữ liệu mẫu: flows = make_flows() (15 ngày); mặc định solution = "2", finder = choose("2")
2. Lặp vô hạn:
   a. In menu chính (show_menu) và đọc lựa chọn (1-6)
   b. Nếu chọn 6 -> in "Tạm biệt!" và thoát vòng lặp
   c. Trong khối try ... except ValueError as err:
      - Chọn 1: in chuỗi dòng tiền có dấu (+ / -) và "Có <len(flows)> ngày"
      - Chọn 2: in menu phụ (1: Cộng lại từng kỳ, 2: Cửa sổ trượt), đọc which -> finder = choose(which), cập nhật solution -> in "Đang dùng giải pháp <solution>"
      - Chọn 3: đọc k -> k = check_days(text, len(flows)) -> start, total = finder(flows, k) -> show_period(k, start, total)
      - Chọn 4: đọc chuỗi nhiều kỳ -> rows = scan_many(finder, flows, text) -> in từng kỳ bằng show_period
      - Chọn 5: in tiêu đề và gọi benchmark() -> in "n=<n> | <ms1:.1f> | <ms2:.2f>"
      - Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6."
   d. Nếu phát sinh ValueError -> in "Lỗi: <err>" và quay lại menu (không dừng chương trình)
```

## 3. Hai giải pháp: ý tưởng, hình, mã giả

**Giải pháp 1 (worst_period_v1 — Cộng lại từng kỳ k ngày):**
- **Ý tưởng**: Với mỗi chỉ số bắt đầu i từ 0 đến n - k, cộng lại toàn bộ k phần tử flows[i..i+k-1]; cập nhật kỷ lục khi tổng nhỏ hơn nghiêm ngặt (<) để nếu bằng nhau thì giữ kỳ sớm nhất.
- **Hình trên 15 ngày mẫu với k = 3**: Tính lần lượt 13 tổng riêng biệt [1..3]=-1, [2..4]=+7, ..., [6..8]=-41, ..., [13..15]=+1 -> chọn (ngày 6, -41).
- **Mã giả**:
```text
ham worst_period_v1(flows, k):
    neu k <= 0 hoac k > len(flows): tra ve None
    best_day = 1; best_sum = sum(flows[0..k-1])
    voi i tu 1 den len(flows) - k:
        s = sum(flows[i..i+k-1])
        neu s < best_sum: best_sum = s; best_day = i + 1
    tra ve (best_day, best_sum)
```

**Giải pháp 2 (worst_period_v2 — Cửa sổ trượt kích thước cố định k):**
- **Ý tưởng**: Tính tổng kỳ đầu tiên flows[0..k-1] làm cả cur và kỷ lục ban đầu best_sum; sau đó dịch đầu phải right từ k đến n - 1, mỗi bước chỉ cộng thêm flows[right] và trừ đi flows[right - k] trong O(1).
- **Kỷ lục ban đầu là gì và vì sao không được là 0**: Kỷ lục ban đầu phải là **tổng kỳ đầu tiên sum(flows[:k])** (tương ứng ngày 1). Không được lấy 0 vì nếu mọi kỳ đều dương (ví dụ [4, 9, 6], k = 2 có các tổng 13 và 15), điều kiện cur < 0 sẽ không bao giờ đúng và trả sai kết quả là 0 thay vì 13.
- **Công thức đổi vị trí right (đếm từ 0) sang ngày bắt đầu (đếm từ 1)**: Cửa sổ kết thúc tại chỉ số right có chỉ số bắt đầu là right - k + 1 (đếm từ 0), nên ngày bắt đầu (đếm từ 1) là **start = right - k + 2**.
- **Mã giả**:
```text
ham worst_period_v2(flows, k):
    neu k <= 0 hoac k > len(flows): tra ve None
    cur = sum(flows[0..k-1]); best_sum = cur; best_day = 1
    voi right tu k den len(flows) - 1:
        cur = cur + flows[right] - flows[right - k]
        neu cur < best_sum:
            best_sum = cur; best_day = right - k + 2
    tra ve (best_day, best_sum)
```

## 4. Chạy tay giải pháp 2 với kỳ 3 ngày

Dữ liệu 8 ngày đầu: ngày 1:+12, ngày 2:-5, ngày 3:-8, ngày 4:+20, ngày 5:-3, ngày 6:-15, ngày 7:-9, ngày 8:-17.

| Kỳ | Ngày thêm vào | Ngày bỏ ra | Tổng | Kỷ lục |
|---|---|---|---|---|
| Kỳ 1 (ngày 1–3) | Khởi tạo: ngày 1 (+12), 2 (-5), 3 (-8) | Không có | -1 | (ngày 1, -1) |
| Kỳ 2 (ngày 2–4) | Ngày 4 (+20) | Ngày 1 (+12) | +7 | (ngày 1, -1) |
| Kỳ 3 (ngày 3–5) | Ngày 5 (-3) | Ngày 2 (-5) | +9 | (ngày 1, -1) |
| Kỳ 4 (ngày 4–6) | Ngày 6 (-15) | Ngày 3 (-8) | +2 | (ngày 1, -1) |
| Kỳ 5 (ngày 5–7) | Ngày 7 (-9) | Ngày 4 (+20) | -27 | (ngày 5, -27) |
| Kỳ 6 (ngày 6–8) | Ngày 8 (-17) | Ngày 5 (-3) | -41 | (ngày 6, -41) |

## 5. Số âm và cửa sổ trượt

- **Cửa sổ trượt cố định kích thước k vẫn ĐÚNG hoàn toàn khi dữ liệu có số âm.**
- **Lý do**: Phép cập nhật cur_mới = cur_cũ + flows[right] - flows[right - k] là đẳng thức đại số đúng với mọi số nguyên/thực (dương, 0 hay âm), và vòng lặp xét đủ tất cả n - k + 1 cửa sổ liên tiếp mà không bỏ qua cửa sổ nào. (Chỉ cửa sổ trượt co giãn thay đổi kích thước mới bị ảnh hưởng bởi số âm do mất tính đơn điệu.)

## 6. So sánh 5 tiêu chí và số đo

Bảng đo chức năng 5 (n ngày ngẫu nhiên -50..50, kỳ k = n // 4, hạt giống 22):

| n | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---|---|---|
| n=2000 | 5.5 | 0.09 |
| n=4000 | 17.8 | 0.17 |
| n=8000 | 77.4 | 0.34 |

| Tiêu chí | Giải pháp 1 (Cộng lại từng kỳ) | Giải pháp 2 (Cửa sổ trượt) |
|---|---|---|
| Tốc độ (Big-O & kết quả đo) | O((n - k + 1) * k) = O(n²) khi k ~ n/4; n=8000 mất 77.4 ms (tăng ~4 lần khi n gấp đôi) | O(n) không phụ thuộc k; n=8000 chỉ mất 0.34 ms (tăng 2 lần khi n gấp đôi, nhanh hơn ~228 lần) |
| Bộ nhớ phụ | O(1) (hoặc O(k) nếu dùng lát cắt flows[i:i+k]) | O(1) (chỉ dùng biến cur, best_sum, best_day) |
| Độ dễ đọc | Rất trực quan, dễ viết | Ngắn gọn, dễ đọc |
| Dễ bảo trì | Không mở rộng được cho lịch sử dài | Dễ bảo trì, cần giữ đúng công thức start = right - k + 2 |
| Phù hợp bối cảnh | Không phù hợp: 300.000 ngày với k = 100.000 tốn hàng tỷ phép cộng | Rất phù hợp cho Techcombank, 300.000 ngày xong trong ~0.05 giây |

Phiên bản Python, máy đo: Python 3.15.3, Windows 11.

## 7. Lựa chọn

Chọn **Giải pháp 2 (worst_period_v2 — cửa sổ trượt)** làm mặc định vì chỉ tốn O(n) thời gian và O(1) bộ nhớ phụ, nhanh hơn Giải pháp 1 hơn 200 lần ở n = 8.000 và đáp ứng dễ dàng lịch sử 300.000 ngày với kỳ 100.000 ngày trong dưới 2 giây.
