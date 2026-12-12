# Tổng hợp dạng đề INT1342 và bài giải mẫu

Mỗi đề gồm 1 chức năng đơn giản và 1 chức năng phức tạp. Bài giải mẫu là bản rút gọn: bỏ Câu 4, mỗi ý 1 hình (3a, 3b mỗi use case 1 hình).

Quy tắc 3b (slide 61 Chương 7): không để thực thể đứng riêng. Frm có thuộc tính thực thể (`-user: User`, `-order: Order`…) nối kết tập tới thực thể, thoi rỗng ở phía Frm; DAO nối liên kết thường tới thực thể của nó (BookingDAO — Booking).

| Dạng chức năng | Các đề trong ngân hàng | Bài giải mẫu |
|---|---|---|
| Tìm kiếm + xem chi tiết (đơn giản) | 1, 3, 5, 9, 11, 15, 17, 20–26, 28, 30, 34, 36 | có trong Đề 26, 30, 34, 15, 22, 1, 20, 5, 21, 9, 3, 11, 17, 23, 24, 25, 36 |
| Đăng ký thành viên/thẻ (đơn giản) | 2, 4, 6, 7, 10, 12, 14, 16, 32, 35 | Đề 2, 14, 16, 7, 6, 10, 12, 32, 35 |
| Thêm/sửa thông tin (đơn giản) | 8, 13, 18, 19, 33 | Đề 19 (sửa), 18 (thêm), 8 (sửa mặt hàng), 13 (thêm phim), 33 (thêm mặt hàng) |
| Giao dịch lặp: mượn, đặt hàng, bán vé, đặt món, nhận xe | 1, 8, 13, 14, 19, 27, 33 | Đề 27, 19, 14 (bán vé), 1 (cho mượn), 8 (giỏ hàng), 13 (mua vé trực tuyến), 33 (giỏ hàng) |
| Đặt chỗ chọn ngày giờ | 18, 27, 29, 31 | Đề 27, 29, 31 (lịch hẹn), 18 (đặt bàn) |
| Nhập hàng từ nhà cung cấp | 3, 7, 21, 26, 32 | Đề 26, 21 (nguyên liệu), 7 (siêu thị điện máy), 3 (tài liệu, quét mã), 32 (bách hóa) |
| Trả/thanh toán | 2, 20, 28 | Đề 2, 20 (thanh toán tại bàn), 28 (thanh toán sửa xe) |
| Thống kê 3 mức (danh sách → chi tiết → hóa đơn) | 4, 5, 6, 10, 11, 12, 16, 17, 23, 24, 25, 29, 30, 31, 35, 36, 37 | Đề 30 (khách hàng), 37 (NCC), 16 (phim), 4 (tài liệu theo lượt mượn), 29 (dịch vụ theo doanh thu), 5 (độc giả theo lượt mượn); NCC theo lượng nhập: 6, 11, 25, 31; khách hàng theo doanh thu: 12, 17 (2 mức), 24, 36; mặt hàng/món theo doanh thu: 10, 35 (2 mức), 23 |
| Tra cứu hóa đơn của mình (đơn giản) | 37 | Đề 37 |
| Duyệt đơn + xuất kho | 9, 34 | Đề 34, 9 (QLST, NV kho duyệt) |
| Lên lịch/combo | 15, 22 | Đề 15 (lịch chiếu), 22 (combo) |

Cả 37 đề đều đã có bài giải (thư mục `Bai lam thu - De XX`). Các đề thống kê 6, 10, 11, 12, 17, 23, 24, 25, 35, 36 dựng bằng `_cong_cu/cac_de_thongke.py` (bộ sinh chung `thongke.py`).

## Mẫu chung cần nhớ

- **Tìm kiếm**: HomeFrm → SearchXFrm (txtKey, btnSearch, tbl) → XDetailFrm; XDAO.searchX(key).
- **Đăng ký/sửa**: thêm 1 form nhập liệu; DAO có addX / updateX trả boolean.
- **Giao dịch lặp**: tìm đối tượng chính (khách, bàn đã đặt, phiếu mượn) → form giao dịch, lặp "tìm – chọn – nhập số lượng" (ghi dấu * trên thông điệp) → xác nhận → lưu lớp chi tiết (OrderedX, UsedX…).
- **Nhập hàng / trả**: chọn NCC hoặc bạn đọc → thêm từng dòng → phiếu/hóa đơn; lớp chi tiết là lớp liên kết n-n.
- **Thống kê 3 mức**: lớp XStat kế thừa X (thêm thuộc tính tổng); StatDAO trả danh sách theo khoảng thời gian; hai mức sau dùng extend.
- **Bán vé tại quầy**: tìm phim → chọn suất chiếu (getShowtimeOfMovie) → chọn ghế trống, lặp * (getFreeSeat) → nhập mã thẻ, extend (getCustomerByCard) → BillFrm → addBill; Ticket gắn Showtime + Seat, Bill chứa nhiều Ticket.
- **Đặt bàn/đặt chỗ**: chọn ngày giờ → getFreeTable(time, people) → chọn bàn → nhập thông tin khách → addBooking.
- **Combo**: form thêm combo lặp "tìm món – chọn – số lượng" → addCombo; ComboDish là lớp liên kết n-n.
- **Tra cứu hóa đơn**: khách đã đăng nhập → getOrderOfCustomer(c) → click một đơn → OrderDetailFrm hiện chi tiết + trạng thái.
- **Cho mượn**: quét thẻ → getReaderByCard → BorrowFrm lặp * quét mã tài liệu (getDocumentByCode) → BorrowSlipFrm → addBorrowSlip, in phiếu; BorrowedDocument là lớp liên kết.
- **Giỏ hàng**: OrderFrm lặp * tìm – chọn – thêm vào giỏ (Order giữ trong bộ nhớ) → CartFrm → addOrder.
- **Thanh toán tại bàn**: searchBooking(tên khách) → BillFrm lấy getOrderedDishOfBooking(b) → addBill.
- **Thanh toán sửa xe**: searchCustomer(tên) → BillFrm lấy getUnpaidRepairOrder(c) (DV + PT đã dùng; «extend» bổ sung) → addBill, in hóa đơn.
- **Mua vé trực tuyến**: getMovieNowShowing() → getShowtimeOfMovie(m) → getFreeSeat(s), lặp * → getCustomerByCard (extend) → PaymentFrm → addBill; Bill không có NV.
- **Thống kê theo lượt/doanh thu của đối tượng (tài liệu, dịch vụ)**: XStat kế thừa X → mức 2 lấy các phiếu/lần sửa chứa X (getBorrowSlipOfDocument, getRepairOrderOfService) → mức 3 xem phiếu/hóa đơn tương ứng.
- **Duyệt đơn**: getPendingOrder → chọn đơn → chọn người giao (getAll…) → exportOrder cập nhật trạng thái.
- **Lên lịch**: chọn ngày/khung giờ → getFreeRoom → chọn phim (extend "Thêm mới" nếu chưa có) → addShowtime.

## Công cụ

Thư mục `_cong_cu/`: `pttk_lib.py` (vẽ use case, lớp, giao tiếp, thiết kế, gói, triển khai), `wordlib.py` (dựng Word + PDF), `sheet.py` (soát trang PDF), `deXX.py` (mỗi đề một tệp). Chạy:

```
python -X utf8 _cong_cu/de34.py "C:/Users/ADMIN/OneDrive/Máy tính/PTTK/Bai lam thu - De 34"
```
