# Phân tích và thiết kế: sổ quỹ Circle K

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 (2 cách xem) | Lựa chọn menu phụ `str` (`"1"`, `"2"`); nếu chọn `"2"` thì nhập `k` (`str` số nguyên dương) | - Cách `1`: in từng giao dịch kèm `số dư <tiền>` sau giao dịch đó, tính trong một lượt duyệt<br>- Cách `2`: in `Số giao dịch: <m>` và `<m>` giao dịch gần nhất (mới nhất trước) | - `k` không phải số nguyên dương: `Lỗi: Số giao dịch phải là số nguyên dương`<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |
| 2 | `kind_text` (`str`: `"THU"` hoặc `"CHI"`, không phân biệt hoa/thường), `amount_text` (`str` số nguyên dương) | Ghi vào cuối sổ với mã tự sinh `GDxxx` và in `Đã ghi <mã>. Số dư: <tiền>` | - Loại sai: `Lỗi: Loại giao dịch phải là THU hoặc CHI`<br>- Số tiền `0`, `-5`, `1.5`, chữ: `Lỗi: Số tiền phải là số nguyên dương`<br>- `CHI` vượt số dư: `Lỗi: Không đủ tiền trong quỹ: số dư <tiền>`, sổ giữ nguyên; `CHI` bằng đúng số dư thì hợp lệ (số dư về `0đ`) |
| 3 (2 báo cáo) | Lựa chọn menu phụ `str` (`"1"`, `"2"`) | - Cách `1`: in `Tổng thu: <tiền> \| Tổng chi: <tiền> \| Số dư: <tiền>`<br>- Cách `2`: in top `3` khoản `CHI` lớn nhất (lớn trước, bằng nhau giữ thứ tự trong sổ), không làm đổi sổ | - Chưa có khoản `CHI` nào: `Chưa có khoản chi nào.`<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |
| 4 | Không nhập thêm ở menu (sử dụng `SIZES = (20000, 40000, 80000)` qua hàm `benchmark`) | In bảng `n \| tính số dư (ms) \| getsizeof list sổ (byte)` kèm hệ số tăng khi `n` gấp đôi | - Sổ dài 40.000 giao dịch tính số dư từng dòng xong trong dưới 1 giây |
| Menu chính, menu phụ | Lựa chọn menu chính `str` (`"1"`-`"5"`), menu phụ `str` | - Chọn `"5"`: in `Chốt ca với số dư <tiền>. Tạm biệt!` và thoát vòng lặp | - Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |

## 2. Luồng chương trình

1. Khởi tạo `book = make_book()` với quỹ đầu ca `OPENING = 2000000`.
2. Vào vòng lặp chính trong `main()`:
   - Gọi `show_menu()` và đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: gọi `view_menu(book)` -> nếu chọn `"1"` thì gọi `running_balances(book)` tính số dư từng dòng trong một lượt rồi in; nếu chọn `"2"` thì kiểm tra `k` nguyên dương và in `k` giao dịch gần nhất theo chiều mới nhất trước.
   - Nếu `choice == "2"`: gọi `add_menu(book)` -> nhập loại và số tiền -> gọi `add_tx(book, kind_text, amount_text)`; nếu lỗi `ValueError` thì in `Lỗi: <thông báo>` và giữ nguyên `book`, nếu thành công thì in `Đã ghi <mã>. Số dư: <tiền>`.
   - Nếu `choice == "3"`: gọi `report_menu(book)` -> nếu chọn `"1"` thì gọi `totals(book)` và in tổng thu, tổng chi, số dư; nếu chọn `"2"` thì gọi `top_expenses(book, 3)` và in danh sách (hoặc `Chưa có khoản chi nào.`).
   - Nếu `choice == "4"`: gọi `benchmark_menu()` chạy `benchmark(SIZES)` và in bảng `n`, thời gian tính số dư (ms), và `sys.getsizeof(big_book)` (byte).
   - Nếu `choice == "5"`: in `Chốt ca với số dư <tiền>. Tạm biệt!` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Hai cách tính số dư từng dòng

| Cách | Số phép cộng với n giao dịch | Big-O | Ước tính với 40.000 |
|---|---|---|---|
| Cộng lại từ đầu cho mỗi dòng | $\sum_{i=1}^{n} (i - 1) = \frac{n(n - 1)}{2}$ phép cộng/trừ | Thời gian: $O(n^2)$<br>Bộ nhớ phụ: $O(n)$ (cho mảng kết quả) | Khoảng $40.000 \times 39.999 / 2 \approx 8 \times 10^8$ phép tính, tốn vài chục giây (dễ đứng hình) |
| Một lượt duyệt | $n$ phép cộng/trừ (mỗi giao dịch cập nhật một lần từ biến tích lũy) | Thời gian: $O(n)$<br>Bộ nhớ phụ: $O(n)$ (cho mảng kết quả trả về; riêng `balance` và `totals` tốn $O(1)$) | Khoảng $40.000$ phép tính, chạy xong trong vài mili-giây (< 0.02s, thoải mái dưới 1 giây) |

## 4. Số đo trên máy của bạn

Phiên bản Python: 3.10.16, máy đo: Linux x86_64 (môi trường thực thi).

| n | Tính số dư (ms) | getsizeof list sổ (byte) |
|---|---|---|
| 20.000 | 2.37 | 173016 |
| 40.000 | 8.22 (x3.5) | 351064 |
| 80.000 | 16.08 (x2.0) | 711960 |

Nhận xét:
- Khi `n` gấp đôi (từ `20.000` lên `40.000` và từ `40.000` lên `80.000`), thời gian tính số dư tăng xấp xỉ `2.0x` đến `3.5x` (tuyến tính theo $n$, khoảng `2.37 ms` -> `8.22 ms` -> `16.08 ms`), và `sys.getsizeof` của list sổ tăng xấp xỉ `2.0x` (`173.016` -> `351.064` -> `711.960` byte).
- `sys.getsizeof(list_so)` **không tính** kích thước bộ nhớ của các list con bên trong (hay chuỗi/số bên trong); nó chỉ trả về kích thước bản thân đối tượng `list` ngoài cùng (phần header và mảng con trỏ 8 byte/ô tham chiếu tới các phần tử).