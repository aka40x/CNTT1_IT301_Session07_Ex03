# PHÂN TÍCH — PHARMACITY ORDER CLEANUP CLI

Mỗi đơn là `[mã, trạng thái, số tiền]`, trạng thái `"MOI"` hoặc `"HUY"`, số tiền là `int` dương.

## 1. Input / Output và luồng chương trình

| Chức năng | Input | Output thường | Bẫy / nhập sai |
|---|---|---|---|
| 1. Xem danh sách | không | in mỗi đơn một dòng `mã \| trạng thái \| số tiền` | Danh sách rỗng: in `Danh sách trống.`, không lỗi |
| 2. Nhận đơn | mã (`str`), số tiền (`str`) | thêm `[mã, "MOI", tiền]` cuối list; `Đã nhận đơn PC2001.` | Mã sai dạng: `Mã đơn không hợp lệ. Mã gồm PC và 4 chữ số.`; tiền không phải số nguyên dương: `Số tiền phải là số nguyên dương.` (list không đổi) |
| 3. Hủy đơn | mã (`str`, không phân biệt hoa thường) | mọi đơn mã đó đang MOI → HUY; `Đã hủy <k> đơn.` | Mã sai dạng: thông báo như trên; không có đơn hoặc đã hủy hết: `Không có đơn nào đang MOI với mã này.` |
| 4.1 Bỏ đơn hủy | `orders` | `Đã bỏ <k> đơn hủy. Còn <n> đơn.`; giữ thứ tự | Rỗng hoặc không có đơn hủy: k = 0, không lỗi; toàn hủy: list rỗng |
| 4.2 Gộp đơn trùng | `orders` | `Đã gộp <k> đơn trùng. Còn <n> đơn.`; giữ đơn đầu mỗi nhóm | `A,B,A` không gộp gì (k = 0); rỗng hoặc 1 đơn: k = 0 |
| 4.3 Đảo thứ tự | `orders` | `Đã đảo thứ tự danh sách.` | Rỗng hoặc 1 đơn: giữ nguyên, không lỗi |
| Menu phụ sai | chuỗi bất kỳ | `Thao tác không hợp lệ. Vui lòng chọn từ 1 đến 3.` | Quay về menu chính |
| Menu chính sai | chuỗi bất kỳ | `Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5.` | Hiện lại menu |
| 5. Thoát | không | `Tạm biệt!`, kết thúc | Hết dữ liệu nhập (EOF) cũng thoát êm |

Hàm nghiệp vụ (`compact`, `drop_cancelled`, `merge_duplicates`, `reverse_in_place`, `cancel_order`, `add_order`) nằm trong `don_thuoc.py`, **không** `input()`/`print()`. `main.py` lo nhập/xuất.

Luồng chương trình (mã giả):

```
orders = make_orders()
lặp:
    in menu chính; đọc lựa chọn
    1 -> in danh sách
    2 -> hỏi mã; sai dạng -> báo lỗi, quay lại; hỏi tiền; không hợp lệ -> báo lỗi; ngược lại thêm đơn
    3 -> hỏi mã; sai dạng -> báo lỗi; hủy; k = 0 -> báo không có, ngược lại báo k
    4 -> in menu phụ; 1/2/3 gọi hàm dọn tương ứng và in kết quả; khác -> báo lỗi
    5 -> thoát
    khác -> báo lỗi, lặp lại
```

Mọi nhánh lỗi chỉ in thông báo rồi quay về menu chính nên chương trình không dừng vì lỗi.

## 2. Chạy tay `compact` trên 9 đơn mẫu

Dữ liệu: `PC1001 MOI, PC1002 HUY, PC1003 MOI, PC1003 MOI, PC1003 MOI, PC1004 HUY, PC1005 MOI, PC1005 MOI, PC1006 MOI`.
Quy ước: `*` = đơn HUY; `write` và `lần gán` là giá trị **sau** bước.

| read | Đơn đọc | MOI? | write | Lần gán | List sau bước |
|---|---|---|---|---|---|
| 0 | PC1001 | có | 1 | 1 | 1001, 1002\*, 1003, 1003, 1003, 1004\*, 1005, 1005, 1006 |
| 1 | PC1002\* | không | 1 | 1 | không đổi |
| 2 | PC1003 | có | 2 | 2 | 1001, 1003, 1003, 1003, 1003, 1004\*, 1005, 1005, 1006 |
| 3 | PC1003 | có | 3 | 3 | không đổi (ghi chính nó) |
| 4 | PC1003 | có | 4 | 4 | không đổi |
| 5 | PC1004\* | không | 4 | 4 | không đổi |
| 6 | PC1005 | có | 5 | 5 | 1001, 1003, 1003, 1003, 1005, 1004\*, 1005, 1005, 1006 |
| 7 | PC1005 | có | 6 | 6 | 1001, 1003, 1003, 1003, 1005, 1005, 1005, 1005, 1006 |
| 8 | PC1006 | có | 7 | 7 | 1001, 1003, 1003, 1003, 1005, 1005, 1006, 1005, 1006 |

Kết quả: `write = 7`, **7 lần gán**; 7 ô đầu là các đơn MOI đúng thứ tự. `drop_cancelled` cắt đuôi `del orders[7:]` → còn 7 đơn, bỏ 9 − 7 = **2 đơn hủy**.

Kịch bản màn hình mẫu: gộp trùng (xóa 2 đơn PC1003 và 1 đơn PC1005 = 3 đơn, còn 6) → hủy PC1005 (1 đơn) → bỏ đơn hủy (PC1002, PC1004, PC1005 = 3 đơn, còn 3 đơn). Khớp với đề.

## 3. So sánh `remove` trong vòng lặp và dồn tại chỗ

| | `remove` trong vòng lặp | Dồn tại chỗ (`compact` + `del`) |
|---|---|---|
| Số phần tử bị dịch (9 đơn mẫu, 2 đơn hủy) | `remove` PC1002 dịch 7 phần tử sau, `remove` PC1004 dịch 3 → **10** (chưa kể mỗi lần phải tìm lại từ đầu) | **0** dịch; chỉ 7 lần gán, mỗi đơn giữ ghi đúng một lần |
| Mỗi đơn hủy tốn | O(n): tìm + dồn phần sau | O(1) |
| Tổng, n đơn, h đơn hủy | O(n · h) → xấu nhất O(n²) | O(n) |
| Bộ nhớ phụ | O(1) | O(1) |
| 200.000 đơn, 100.000 hủy | khoảng 10⁹–10¹⁰ thao tác dịch: treo | khoảng 200.000 bước đọc: ~0,01 giây trong thử nghiệm |

(Bản `remove` còn dễ sai: xóa phần tử khi đang duyệt theo chỉ số làm nhảy qua đơn hủy đứng liền nhau.)

**Vì sao `del orders[k:]` ở cuối chỉ chạy một lần là chấp nhận được?** Sau khi dồn, các đơn cần giữ đã nằm ở `[0, k)`, phần sau chỉ là rác. Xóa cả đuôi một lần chỉ tốn O(n − k) (phía sau đuôi không còn gì để dịch), nhỏ hơn hoặc bằng O(n). Vòng dồn đã tốn Θ(n) nên tổng vẫn O(n). Điều làm chậm bản cũ là xóa **từng** phần tử giữa list (mỗi lần dịch phần sau), không phải việc cắt đuôi một lần.

## 4. Thiết kế các hàm khác

- `merge_duplicates`: hai chỉ số; đơn đầu luôn giữ (`write = 1`); với mỗi `read ≥ 1`, nếu mã khác mã đơn vừa ghi (`orders[write − 1]`) thì ghi vào `write` rồi `write += 1`; cuối cùng cắt đuôi. Chỉ so sánh với đơn **liền trước đã giữ** nên `A,B,A` không gộp. O(n), bộ nhớ phụ O(1).
- `reverse_in_place`: `left = 0`, `right = n − 1`; hoán đổi rồi tiến vào giữa đến khi `left ≥ right`. Rỗng hoặc 1 đơn: vòng không chạy. O(n), bộ nhớ phụ O(1). Không dùng `reverse()`, `[::-1]`, `reversed()`.
- `cancel_order`: duyệt một lượt, đổi `MOI` → `HUY` cho mọi đơn cùng mã, trả về số đơn đã đổi; đơn đã hủy không bị đếm lại.

## 5. Bộ dữ liệu thử và kết quả

| # | Bẫy | Đầu vào | Mong đợi (tính tay) | Kết quả chạy |
|---|---|---|---|---|
| 1 | 1 | 9 đơn mẫu, bỏ đơn hủy | bỏ 2, còn 7, thứ tự giữ nguyên | khớp |
| 2 | 2 | `A,B,A`, gộp | gộp 0, còn 3 | khớp |
| 3 | 2 | 9 đơn mẫu, gộp | gộp 3, còn 6 | khớp |
| 4 | 3 | list rỗng; list 1 đơn: gộp, bỏ hủy, đảo | không lỗi, k = 0, list giữ nguyên | khớp |
| 5 | 3 | đảo 2 và 5 đơn | đảo đúng, vẫn là cùng một list | khớp |
| 6 | 4 | 200.000 đơn, 100.000 hủy, bỏ đơn hủy | bỏ 100.000, còn 100.000, dưới 2 giây | khớp, khoảng 0,01 s |
| 7 | 5 | menu chạy với dữ liệu sai (`ABC`, `PC12`, `-5`, `abc`, `PC9999`, menu `9`) | đúng thông báo ở mục 1, chương trình vẫn chạy tiếp | khớp |

`python kiem_tra.py` đạt 7/7 mục.

## 6. Độ phức tạp tổng hợp

| Thao tác | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `compact`, `drop_cancelled`, `merge_duplicates`, `reverse_in_place`, `cancel_order` | O(n) | O(1) |
| Bản cũ (`remove` trong vòng lặp) | O(n²) | O(1) |
| Nhận đơn (`append`) | O(1) | O(1) |