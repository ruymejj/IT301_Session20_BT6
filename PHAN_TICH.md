# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

Mỗi hành khách là một tuple `(mã, tên, hạng thẻ, điểm, giờ check-in)`. Danh sách chờ là `list` theo thứ tự đăng ký.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách ưu tiên | Không có | Mỗi dòng `k. mã tên \| hạng \| điểm điểm \| giờ`, theo thứ tự ưu tiên; danh sách gốc không đổi | Danh sách trống: `Danh sách chờ đang trống` |
| 2. Thêm hành khách chờ | mã, tên, hạng, điểm, giờ (đều là `str`) | `Đã thêm <mã>`; thêm vào cuối danh sách | `Lỗi:` theo thứ tự kiểm tra ở bảng dưới |
| 3. Cấp ghế Thương gia | số ghế k (`str`, đổi sang `int`) | `Được nâng hạng:`, k dòng hành khách, rồi `Còn <n> hành khách chờ` | `Lỗi: Số ghế phải từ 1 đến <n>`; danh sách trống: `Lỗi: Danh sách chờ đang trống` (không hỏi số ghế) |
| 4. Thoát | Không có | `Tạm biệt!` | Lựa chọn khác 1-4: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Kiểm tra khi thêm hành khách (gặp lỗi đầu tiên thì dừng, không thêm gì):

| Thứ tự | Trường | Hợp lệ | Ví dụ sai | Thông báo |
|---|---|---|---|---|
| 1 | Mã | `VN` + 4 chữ số (chấp nhận `vn1008`, lưu `VN1008`) | `VJ1009` | `Mã hành khách phải có dạng VN và 4 chữ số` |
| 2 | Trùng mã | Chưa có trong danh sách | `VN1002` | `Hành khách đã trong danh sách chờ: VN1002` |
| 3 | Tên | Khác rỗng sau khi bỏ khoảng trắng | `"   "` | `Tên hành khách không được để trống` |
| 4 | Hạng | Thuộc `TIERS`, không phân biệt hoa thường | `Kim cương` | `Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường` |
| 5 | Điểm | Số nguyên 0 đến 10000000 | `1.5`, `-1` | `Điểm tích lũy phải là số nguyên từ 0 đến 10000000` |
| 6 | Giờ | `HH:MM`, từ 00:00 đến 23:59 | `24:00`, `6:30` | `Giờ check-in phải có dạng HH:MM` |

Các bẫy dữ liệu:

| Bẫy | Input | Output đúng |
|---|---|---|
| 1. Hạng thẻ là chữ | `Bạc` và `Bạch kim` | `Bạch kim` đứng trước (tra số 0 và 3) |
| 2. Bằng nhau nhiều tầng | `VN1004`, `VN1002`: cùng Vàng, 88000 điểm | `VN1004` (06:30) trước `VN1002` (06:55); trùng cả giờ thì mã nhỏ trước |
| 3. Tiêu chí tăng và giảm lẫn lộn | Điểm giảm dần, giờ và mã tăng dần | Chỉ đổi dấu điểm, không dùng `reverse=True` |
| 4. Cấp ghế | k = `0`, `9` (khi có 8 người), `x`, rỗng | `Lỗi: Số ghế phải từ 1 đến 8`, danh sách không đổi |
| 5. Chuyến lớn | 30.000 hành khách | Xếp xong trong 2 giây bằng một lần `sorted` |

## 2. Luồng chương trình

```
waitlist = make_waitlist()
lặp:
    in menu, đọc lựa chọn
    nếu lựa chọn == "4": thoát vòng lặp
    nếu lựa chọn không thuộc {"1", "2", "3"}: báo không hợp lệ, lặp lại
    thử:
        "1": nếu waitlist trống: báo trống
             ngược lại: in priority_list(waitlist)
        "2": đọc mã, tên, hạng, điểm, giờ
             add_passenger(...) rồi in "Đã thêm <mã>"
        "3": nếu waitlist không trống: đọc số ghế
             upgrade(...) rồi in người được cấp và số người còn lại
    bắt ValueError: in "Lỗi: <thông báo>"
in "Tạm biệt!"
```

Hàm trong `nang_hang.py` chỉ xử lý dữ liệu và `raise ValueError`; `input()`, `print()` nằm hết ở `main.py`. Nhấn Ctrl+D hoặc Ctrl+C thì chương trình thoát, không in Traceback.

Các bước của `upgrade`:

1. Danh sách trống thì báo lỗi.
2. Đổi số ghế sang `int`, kiểm tra 1 ≤ k ≤ n.
3. Lấy k người đầu của `priority_list(waitlist)`.
4. Đưa mã của họ vào một `set`.
5. Gán `waitlist[:]` bằng những người có mã không thuộc `set`. Người còn lại giữ thứ tự đăng ký.

## 3. Khóa tuple, chạy tay

```python
key = lambda row: (TIER_RANK[row[2]], -row[3], row[4], row[0])
```

Python so hai tuple từ trái sang phải. Phần đầu khác nhau thì quyết định ngay, bằng nhau mới xét phần kế tiếp:

1. Số thứ tự hạng: nhỏ trước (Bạch kim = 0, ..., Thường = 4).
2. Điểm đổi dấu: nhỏ trước, tức điểm thật cao trước.
3. Giờ `HH:MM`: so chuỗi. Vì luôn đủ 2 chữ số nên thứ tự chuỗi trùng thứ tự thời gian.
4. Mã: nhỏ trước.

Khóa của 7 hành khách mẫu (theo thứ tự đăng ký):

| Mã | Khóa |
|---|---|
| VN1001 | `(3, -52000, "06:40", "VN1001")` |
| VN1002 | `(1, -88000, "06:55", "VN1002")` |
| VN1003 | `(0, -150000, "07:20", "VN1003")` |
| VN1004 | `(1, -88000, "06:30", "VN1004")` |
| VN1005 | `(2, -61000, "06:10", "VN1005")` |
| VN1006 | `(4, 0, "06:05", "VN1006")` |
| VN1007 | `(1, -120000, "07:05", "VN1007")` |

So từng phần:

- Phần 1 xếp thành các nhóm: VN1003 (0); VN1002, VN1004, VN1007 (1); VN1005 (2); VN1001 (3); VN1006 (4).
- Trong nhóm Vàng, phần 2: `-120000 < -88000` nên VN1007 đứng đầu nhóm.
- VN1002 và VN1004 bằng phần 1 và 2, phần 3: `"06:30" < "06:55"` nên VN1004 trước VN1002.

Kết quả: **VN1003, VN1007, VN1004, VN1002, VN1005, VN1001, VN1006**.

## 4. Hai cách làm sai và kết quả sai

**Cách 1: so tên hạng thẻ như chuỗi.** Khóa `(row[2], -row[3], row[4], row[0])`. Python so chuỗi theo mã ký tự, cho thứ tự `Bạc < Bạch kim < Thường < Titan < Vàng`.

Kết quả sai: **VN1001, VN1003, VN1006, VN1005, VN1007, VN1004, VN1002**. Khách Bạc (VN1001) đứng trên khách Bạch kim (VN1003), khách Thường (VN1006) đứng trên cả ba khách Vàng.

**Cách 2: khóa `(hạng, điểm, giờ)` kèm `reverse=True`.** `reverse=True` đảo cả ba tiêu chí, trong khi chỉ điểm cần giảm dần.

- Nếu "hạng" là số thứ tự `TIER_RANK`: **VN1006, VN1001, VN1005, VN1007, VN1002, VN1004, VN1003**. Khách Thường lên đầu, khách Bạch kim xuống cuối, VN1002 (06:55) đứng trước VN1004 (06:30).
- Nếu "hạng" là tên hạng (như bản thử nghiệm): **VN1007, VN1002, VN1004, VN1005, VN1006, VN1003, VN1001**. Thứ tự hạng thành Vàng, Titan, Thường, Bạch kim, Bạc; giờ check-in vẫn bị đảo (VN1002 trước VN1004).

## 5. Big-O

Với n là số hành khách đang chờ, k là số ghế:

| Hàm | Thời gian | Bộ nhớ thêm | Giải thích |
|---|---|---|---|
| `priority_list` | O(n log n) | O(n) | Tạo n khóa mất O(n), `sorted` mất O(n log n) |
| `upgrade` | O(n log n) | O(n) | Xếp O(n log n), tạo `set` mã O(k), lọc danh sách O(n) vì tra `set` trung bình O(1) |

Nếu lưu người được cấp ghế trong `list` rồi kiểm tra `in`, bước lọc thành O(n·k), xấu nhất O(n²).

`TIER_RANK[tier]` là O(1) trung bình vì `dict` là bảng băm: Python băm tên hạng để tính thẳng vị trí cần tìm, không duyệt lần lượt. Ở đây bảng chỉ có 5 hạng nên chi phí không phụ thuộc số hành khách.
