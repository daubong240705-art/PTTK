"""Các đề dạng "chức năng đơn giản đã giải + thống kê": 6, 10, 11, 12, 17, 23, 24, 25, 35, 36.

Chạy:  python -X utf8 cac_de_thongke.py 6 10 11 …   (dựng vào "../Bai lam thu - De XX")
"""
import sys
from pathlib import Path

from thongke import build_stat_exam, stat_scen

BASE = Path(__file__).resolve().parent.parent
U = ["-username", "-password", "-fullName", "-position"]
CUS = ["-id: int", "-fullName: String", "-phone: String", "-address: String"]
REV = ["-totalOrder: int", "-totalRevenue: float"]
SUP_X = ["-id: int", "-name: String", "-address: String", "-phone: String"]


def sup_stat(D, unit, label):
    """Thống kê nhà cung cấp theo lượng nhập, 3 mức; D = lớp hàng nhập (Item, Document, Ingredient)."""
    ImD = "Imported" + D
    d = D[0].lower() + D[1:]
    return dict(
        X="Supplier", var="ss", stat_attrs=["-totalQuantity: int", "-totalAmount: float"], x_attrs=SUP_X,
        L2=dict(frm="SupplierImportFrm", what="ImportBill", var="ib", dao="ImportBillDAO",
                m="getImportBillOfSupplier", click1="click một nhà cung cấp", click="click một lần nhập",
                tbl="tblImport", uc="Xem các lần nhập\ncủa nhà cung cấp"),
        L3=dict(frm="ImportBillDetailFrm", dao=ImD + "DAO", m=f"get{ImD}OfBill", ret=ImD + "[]",
                attrs=["-bill: ImportBill", "-tblDetail: JTable"], show="hiện hóa đơn nhập tương ứng",
                uc="Xem hóa đơn\nnhập tương ứng"),
        extra_ents=[("ib", "ImportBill", ["-id: int", "-importDate: Date", "-totalAmount: float",
                                          "-supplier: Supplier", f"-list: {ImD}[]"]),
                    ("imd", ImD, ["-id: int", f"-{d}: {D}", "-quantity: int", "-price: float"]),
                    ("d", D, ["-id: int", "-name: String", unit])],
        extra_rels=[("ib", "x"), ("ib", "imd"), ("imd", "d")])


def sup_grid(D, d_attrs, first):
    """Lưới lớp phân tích cho đề có thống kê nhà cung cấp; first = các lớp của chức năng 1 (hàng 0)."""
    cls = list(first) + [
        ("user", 1, 0, "User", U), ("sup", 1, 1, "Supplier", ["-name", "-address", "-phone", "-email"]),
        ("ib", 2, 0, "ImportBill", ["-importDate", "-totalAmount", "-note"]),
        ("imd", 2, 1, "Imported" + D, ["-quantity", "-price"]), ("d", 2, 2, D, d_attrs)]
    rels = [("user", "ib", "1", "*"), ("sup", "ib", "1", "*"), ("ib", "imd", "1", "*"), ("d", "imd", "1", "*")]
    return cls, rels


SUP_BUL = ("Hóa đơn nhập → **ImportBill**; mỗi dòng {n} nhập kèm số lượng, đơn giá (quan hệ n-n giữa hóa đơn nhập "
           "và {n}) → **Imported{D}**.")
STAT_BUL = ("Tổng số lượng, tổng tiền là số liệu tính từ các {g} → ở pha thiết kế dùng lớp **{X}Stat** kế thừa {X}, "
            "không lưu bảng riêng.")


def order_ents(with_bill=False):
    e = [("o", "Order", ["-id: int", "-orderDate: Date", "-totalAmount: float", "-customer: Customer",
                         "-list: OrderedItem[]"]),
         ("oi", "OrderedItem", ["-id: int", "-item: Item", "-quantity: int", "-price: float"])]
    if with_bill:
        e.append(("bill", "Bill", ["-id: int", "-paymentDate: Date", "-totalAmount: float", "-order: Order"]))
    return e


def item_rev(brand):
    """Thống kê mặt hàng theo doanh thu, 2 mức (mặt hàng → các lần giao dịch)."""
    return dict(
        X="Item", var="ist", stat_attrs=["-totalQuantity: int", "-totalRevenue: float"],
        x_attrs=["-id: int", "-name: String", brand, "-price: float"],
        L2=dict(frm="ItemOrderFrm", what="Order", var="o", dao="OrderDAO", m="getOrderOfItem",
                click1="click một mặt hàng", tbl="tblOrder", uc="Xem các lần giao\ndịch của mặt hàng",
                show="hiện các lần giao dịch"),
        extra_ents=order_ents() + [("cus", "Customer", CUS)],
        extra_rels=[("o", "oi"), ("oi", "x"), ("o", "cus")])


def cus_rev(L2, L3=None, ents=(), rels=()):
    return dict(X="Customer", var="cs", stat_attrs=REV, x_attrs=CUS, L2=L2, L3=L3, extra_ents=ents,
                extra_rels=rels)


QLST_CUS = ("cus", 0, 0, "Customer", ["-fullName", "-phone", "-email", "-address", "-memberCode"])
QLST_ITEM = ["-name", "-brand", "-price", "-quantity", "-warranty"]
SHOP_ITEM = ["-name", "-unit", "-price", "-quantity", "-description"]


def order_grid(item_attrs, extra=(), bill=False):
    if bill:
        return ([("cus", 0, 0, "Customer", ["-fullName", "-phone", "-email", "-address"]),
                 ("order", 0, 1, "Order", ["-orderDate", "-shippingAddress", "-status", "-totalAmount"]),
                 ("bill", 0, 2, "Bill", ["-paymentDate", "-paymentType", "-totalAmount"]),
                 ("item", 1, 0, "Item", item_attrs), ("oi", 1, 1, "OrderedItem", ["-quantity", "-price"]),
                 ("user", 1, 2, "User", U)],
                [("cus", "order", "1", "*"), ("order", "bill", "1", "0..1"), ("user", "bill", "1", "*"),
                 ("order", "oi", "1", "*"), ("item", "oi", "1", "*")])
    cls = [("cus", 0, 0, "Customer", ["-fullName", "-phone", "-email", "-address"]),
           ("order", 0, 1, "Order", ["-orderDate", "-shippingAddress", "-status", "-totalAmount"]),
           ("user", 0, 2, "User", U),
           ("oi", 1, 1, "OrderedItem", ["-quantity", "-price"]), ("item", 1, 2, "Item", item_attrs)] + list(extra)
    rels = [("cus", "order", "1", "*"), ("order", "oi", "1", "*"), ("item", "oi", "1", "*")]
    if bill:
        cls.append(("bill", 1, 0, "Bill", ["-paymentDate", "-paymentType", "-totalAmount"]))
        rels += [("order", "bill", "1", "0..1"), ("user", "bill", "1", "*")]
    return cls, rels


REST_GRID = ([("cus", 0, 0, "Customer", ["-fullName", "-phone", "-email"]),
              ("bk", 0, 1, "Booking", ["-bookingTime", "-numberOfPeople", "-status"]),
              ("table", 0, 2, "Table", ["-name", "-capacity"]),
              ("bill", 1, 0, "Bill", ["-paymentDate", "-totalAmount", "-paymentType"]), ("user", 2, 0, "User", U),
              ("od", 1, 1, "OrderedDish", ["-quantity", "-price"]), ("dish", 1, 2, "Dish", ["-name", "-type", "-price"])],
             [("cus", "bk", "1", "*"), ("table", "bk", "1", "*"), ("user", "bill", "1", "*"), ("bk", "bill", "1", "0..1"),
              ("bk", "od", "1", "*"), ("dish", "od", "1", "*")])
REST_L3 = dict(frm="BillDetailFrm", dao="BillDAO", m="getBillOfBooking", ret="Bill",
               attrs=["-bill: Bill", "-tblDish: JTable"], show="hiện hóa đơn tương ứng", uc="Xem hóa đơn\ntương ứng")
REST_ENTS = [("bk", "Booking", ["-id: int", "-bookingTime: Date", "-customer: Customer", "-list: OrderedDish[]"]),
             ("od", "OrderedDish", ["-id: int", "-dish: Dish", "-quantity: int", "-price: float"]),
             ("bill", "Bill", ["-id: int", "-paymentDate: Date", "-totalAmount: float", "-booking: Booking"])]
REST_BUL = ("Đặt bàn / lượt gọi món → **Booking**; mỗi món gọi kèm số lượng, giá → **OrderedDish**; hóa đơn thanh "
            "toán → **Bill**.")
SHOP_L3 = dict(frm="BillDetailFrm", dao="BillDAO", m="getBillOfOrder", ret="Bill",
               attrs=["-bill: Bill", "-tblItem: JTable"], show="hiện hóa đơn chi tiết", uc="Xem hóa đơn\nchi tiết")

DE = {}

# ------------------------------------------------------------------ Đề 6: LibMan
DE[6] = dict(
    system="LibMan", uc1="dk_lib", f2="Thống kê nhà cung cấp theo số lượng tài liệu nhập",
    grid=(lambda g: (g[0], g[1] + [("reader", "card", "1", "1")]))(
        sup_grid("Document", ["-code", "-title", "-author", "-publisher", "-quantity"],
                 [("reader", 0, 0, "Reader", ["-fullName", "-birthDate", "-address", "-phone"]),
                  ("card", 0, 1, "Card", ["-cardCode", "-issueDate", "-expiryDate"])])),
    stat=sup_stat("Document", "-author: String", "tài liệu"),
    scen2=stat_scen(
        name="Thống kê nhà cung cấp theo số lượng tài liệu nhập", person="Hà",
        sel="Thống kê nhà cung cấp theo lượng nhập", dates="01/09/2026 – 30/11/2026",
        table="xếp giảm dần theo tổng số tài liệu nhập: 1 | NXB Giáo dục | 420 cuốn | 36.800.000 đ; 2 | Fahasa | 260 "
              "cuốn | 41.500.000 đ; 3 | NXB Khoa học Kỹ thuật | 90 cuốn | 15.300.000 đ.",
        click1="NXB Giáo dục",
        l2="các lần nhập: HN0915 | 05/09/2026 | 300 cuốn | 24.000.000 đ; HN1102 | 02/11/2026 | 120 cuốn | "
           "12.800.000 đ.",
        click2="lần nhập HN0915",
        l3="hóa đơn nhập: NV Hùng; Giải tích 1 – 150 × 75.000 đ; Vật lý đại cương – 150 × 85.000 đ; tổng "
           "24.000.000 đ."),
    ent_bullets=["Bạn đọc → **Reader**; thẻ bạn đọc → **Card**; NV → **User**; nhà cung cấp → **Supplier**; tài "
                 "liệu → **Document**.",
                 SUP_BUL.format(n="tài liệu", D="Document"), STAT_BUL.format(g="hóa đơn nhập", X="Supplier"),
                 "Họ tên, mã thẻ, tên tài liệu, số lượng, đơn giá, ngày nhập → thuộc tính. Báo cáo, menu → không phải "
                 "lớp."])

# ------------------------------------------------------------------ Đề 10, 35: thống kê mặt hàng theo doanh thu
def _item_rev_de(system, uc1, item_attrs, brand, data, scen1_rep=()):
    g = order_grid(item_attrs)
    if system == "QLST":
        g = ([QLST_CUS] + [c for c in g[0] if c[0] != "cus"], g[1])
    return dict(
        system=system, uc1=uc1, f2="Thống kê mặt hàng theo doanh thu", grid=g, stat=item_rev(brand),
        scen1_rep=scen1_rep,
        scen2=stat_scen(name="Thống kê mặt hàng theo doanh thu", person=data[0], sel="Thống kê mặt hàng theo doanh thu",
                        dates=data[1], table=data[2], click1=data[3], l2=data[4]),
        ent_bullets=["Khách hàng → **Customer**; NV → **User**; mặt hàng → **Item**.",
                     "Đơn hàng → **Order**; mỗi mặt hàng trong đơn kèm số lượng, đơn giá (quan hệ n-n giữa đơn và "
                     "mặt hàng) → **OrderedItem**.",
                     STAT_BUL.format(g="đơn hàng", X="Item").replace("Tổng số lượng, tổng tiền",
                                                                     "Tổng số lượng bán, tổng doanh thu"),
                     "Họ tên, tên hàng, đơn giá, ngày đặt → thuộc tính. Báo cáo, menu → không phải lớp."])


DE[10] = _item_rev_de("QLST", "dk_qlst", QLST_ITEM, "-brand: String", (
    "Minh", "01/11/2026 – 30/11/2026",
    "xếp giảm dần theo doanh thu: 1 | Tủ lạnh Samsung 236 L | 18 chiếc | 133.200.000 đ; 2 | Máy giặt LG 9 kg | 15 "
    "chiếc | 112.500.000 đ; 3 | Tivi Sony 55 inch | 6 chiếc | 95.400.000 đ.",
    "Tủ lạnh Samsung 236 L",
    "các lần giao dịch: ĐH1103 | 03/11/2026 | Nguyễn Văn An | 1 chiếc | 7.400.000 đ; ĐH1121 | 12/11/2026 | Công ty "
    "Hoàng Long | 5 chiếc | 37.000.000 đ; …"))
DE[35] = _item_rev_de("ShopMan", "dk_qlst", SHOP_ITEM, "-unit: String", (
    "Minh", "01/11/2026 – 30/11/2026",
    "xếp giảm dần theo doanh thu: 1 | Gạo ST25 túi 5 kg | 420 túi | 79.800.000 đ; 2 | Dầu ăn Neptune 1 L | 610 chai "
    "| 32.940.000 đ; 3 | Sữa Vinamilk thùng 48 hộp | 80 thùng | 30.400.000 đ.",
    "Gạo ST25 túi 5 kg",
    "các lần giao dịch: ĐH2051 | 02/11/2026 | Trần Thị Mai | 2 túi | 380.000 đ; ĐH2077 | 04/11/2026 | Lê Quang Huy | "
    "4 túi | 760.000 đ; …"), scen1_rep=[("trang web QLST", "trang web ShopMan")])

# ------------------------------------------------------------------ Đề 11: QLST thống kê NCC
DE[11] = dict(
    system="QLST", uc1="tim_item", f2="Thống kê nhà cung cấp theo lượng hàng nhập",
    grid=sup_grid("Item", QLST_ITEM, [("cus", 0, 0, "Customer", ["-fullName", "-phone", "-email", "-address"])]),
    stat=sup_stat("Item", "-brand: String", "mặt hàng"),
    scen2=stat_scen(
        name="Thống kê nhà cung cấp theo lượng hàng nhập", person="Minh",
        sel="Thống kê nhà cung cấp theo lượng nhập", dates="01/10/2026 – 30/11/2026",
        table="xếp giảm dần theo tổng số lượng nhập: 1 | Phân phối Samsung miền Bắc | 85 chiếc | 512.000.000 đ; 2 | "
              "LG Electronics VN | 60 chiếc | 398.000.000 đ; 3 | Sony Việt Nam | 22 chiếc | 286.000.000 đ.",
        click1="Phân phối Samsung miền Bắc",
        l2="các lần nhập: HN1007 | 07/10/2026 | 40 chiếc | 236.000.000 đ; HN1112 | 12/11/2026 | 45 chiếc | "
           "276.000.000 đ.",
        click2="lần nhập HN1007",
        l3="hóa đơn nhập: NV kho Nam; Tủ lạnh Samsung 236 L – 25 × 5.240.000 đ; Máy giặt Samsung 9 kg – 15 × "
           "7.000.000 đ; tổng 236.000.000 đ."),
    ent_bullets=["Khách hàng → **Customer**; NV → **User**; nhà cung cấp → **Supplier**; mặt hàng điện máy → **Item**.",
                 SUP_BUL.format(n="mặt hàng", D="Item"), STAT_BUL.format(g="hóa đơn nhập", X="Supplier"),
                 "Tên hàng, hãng, số lượng, đơn giá, ngày nhập → thuộc tính. Báo cáo, menu → không phải lớp."])

# ------------------------------------------------------------------ Đề 12: QLST thống kê khách hàng (2 mức)
_g12 = order_grid(QLST_ITEM)
DE[12] = dict(
    system="QLST", uc1="dk_qlst", f2="Thống kê khách hàng theo doanh thu",
    grid=([QLST_CUS] + [c for c in _g12[0] if c[0] != "cus"], _g12[1]),
    stat=cus_rev(dict(frm="CustomerOrderFrm", what="Order", var="o", dao="OrderDAO", m="getOrderOfCustomer",
                      click1="click một khách hàng", tbl="tblOrder", uc="Xem các lần giao\ndịch của khách hàng",
                      show="hiện các lần giao dịch"),
                 ents=order_ents() + [("item", "Item", ["-id: int", "-name: String", "-brand: String"])],
                 rels=[("o", "x"), ("o", "oi"), ("oi", "item")]),
    scen2=stat_scen(
        name="Thống kê khách hàng theo doanh thu", person="Minh", sel="Thống kê khách hàng theo doanh thu",
        dates="01/07/2026 – 30/11/2026",
        table="xếp giảm dần theo doanh thu: 1 | Công ty Hoàng Long | 4 đơn | 186.000.000 đ; 2 | Nguyễn Văn An | 3 đơn "
              "| 54.300.000 đ; 3 | Phạm Thu Trang | 2 đơn | 31.900.000 đ.",
        click1="Công ty Hoàng Long",
        l2="các lần giao dịch: ĐH0712 | 12/07/2026 | 10 điều hòa Daikin | 98.000.000 đ; ĐH1121 | 12/11/2026 | 5 tủ "
           "lạnh Samsung | 37.000.000 đ; …"),
    ent_bullets=["Khách hàng → **Customer**; NV → **User**; mặt hàng → **Item**.",
                 "Đơn hàng → **Order**; mỗi mặt hàng trong đơn kèm số lượng, đơn giá → **OrderedItem**.",
                 STAT_BUL.format(g="đơn hàng", X="Customer").replace("Tổng số lượng, tổng tiền",
                                                                     "Số đơn, tổng doanh thu"),
                 "Họ tên, mã thành viên, ngày đặt, tổng tiền → thuộc tính. Báo cáo, menu → không phải lớp."])

# ------------------------------------------------------------------ Đề 17: CineMan thống kê khách hàng (2 mức)
DE[17] = dict(
    system="CineMan", uc1="tim_phim", f2="Thống kê khách hàng theo doanh thu",
    grid=([("movie", 0, 0, "Movie", ["-title", "-genre", "-director", "-duration"]),
           ("st", 0, 1, "Showtime", ["-showDate", "-startTime", "-ticketPrice"]),
           ("room", 0, 2, "Room", ["-name", "-capacity"]),
           ("ticket", 1, 1, "Ticket", ["-price", "-status"]), ("seat", 1, 2, "Seat", ["-row", "-number"]),
           ("cus", 2, 0, "Customer", ["-fullName", "-phone", "-cardCode", "-point"]),
           ("bill", 2, 1, "Bill", ["-paymentDate", "-totalAmount"]), ("user", 2, 2, "User", U)],
          [("movie", "st", "1", "*"), ("room", "st", "1", "*"), ("st", "ticket", "1", "*"),
           ("room", "seat", "1", "*"), ("seat", "ticket", "1", "*"), ("ticket", "bill", "*", "1"),
           ("cus", "bill", "0..1", "*"), ("user", "bill", "1", "*")]),
    stat=cus_rev(dict(frm="CustomerBillFrm", what="Bill", var="b", dao="BillDAO", m="getBillOfCustomer",
                      click1="click một khách hàng", tbl="tblBill", uc="Xem các lần giao\ndịch của khách hàng",
                      show="hiện các lần mua vé"),
                 ents=[("bill", "Bill", ["-id: int", "-paymentDate: Date", "-totalAmount: float",
                                         "-customer: Customer", "-tickets: Ticket[]"]),
                       ("t", "Ticket", ["-id: int", "-showtime: Showtime", "-price: float"]),
                       ("sh", "Showtime", ["-id: int", "-showDate: Date", "-movie: Movie"])],
                 rels=[("bill", "x"), ("bill", "t"), ("t", "sh")]),
    scen2=stat_scen(
        name="Thống kê khách hàng theo doanh thu", person="Lan", sel="Thống kê khách hàng theo doanh thu",
        dates="01/10/2026 – 30/11/2026",
        table="xếp giảm dần theo doanh thu: 1 | Đỗ Minh Quân (TV0215) | 14 lần | 2.380.000 đ; 2 | Vũ Thảo Linh "
              "(TV0874) | 9 lần | 1.620.000 đ; 3 | Ngô Bảo Ngọc (TV1032) | 6 lần | 960.000 đ.",
        click1="Đỗ Minh Quân",
        l2="các lần mua vé: HĐ7731 | 04/10/2026 | Dune 3 – 19:30 | 2 vé | 240.000 đ; HĐ7902 | 11/10/2026 | Lật mặt "
           "8 – 20:00 | 4 vé | 400.000 đ; …"),
    ent_bullets=["Phim → **Movie**; suất chiếu → **Showtime**; phòng, ghế → **Room**, **Seat**; khách hàng → "
                 "**Customer**; NV → **User**.",
                 "Vé → **Ticket** (một suất, một ghế); hóa đơn gồm nhiều vé → **Bill**.",
                 STAT_BUL.format(g="hóa đơn", X="Customer").replace("Tổng số lượng, tổng tiền",
                                                                    "Số lần mua, tổng doanh thu"),
                 "Tên phim, ngày giờ chiếu, giá vé → thuộc tính. Báo cáo, menu → không phải lớp."])

# ------------------------------------------------------------------ Đề 23, 24: RestMan (3 mức)
DE[23] = dict(
    system="RestMan", uc1="tim_mon", f2="Thống kê món ăn theo doanh thu", grid=REST_GRID,
    stat=dict(X="Dish", var="ds", stat_attrs=["-totalQuantity: int", "-totalRevenue: float"],
              x_attrs=["-id: int", "-name: String", "-type: String", "-price: float"],
              L2=dict(frm="DishBookingFrm", what="Booking", var="bk", dao="BookingDAO", m="getBookingOfDish",
                      click1="click một món", click="click một lần gọi", tbl="tblBooking",
                      uc="Xem các lần\nmón được gọi"),
              L3=REST_L3, extra_ents=REST_ENTS, extra_rels=[("bill", "bk"), ("bk", "od"), ("od", "x")]),
    scen2=stat_scen(
        name="Thống kê món ăn theo doanh thu", person="Tuấn", sel="Thống kê món ăn theo doanh thu",
        dates="01/11/2026 – 30/11/2026",
        table="xếp giảm dần theo doanh thu: 1 | Lẩu thái hải sản | 96 nồi | 33.600.000 đ; 2 | Gà nướng mật ong | 140 "
              "con | 28.000.000 đ; 3 | Bò lúc lắc | 210 đĩa | 25.200.000 đ.",
        click1="Lẩu thái hải sản",
        l2="các lần được gọi: 02/11/2026 19:10 | bàn 5 | 2 nồi; 02/11/2026 20:05 | bàn 12 | 1 nồi; …",
        click2="lần gọi ngày 02/11/2026 19:10, bàn 5",
        l3="hóa đơn HĐ3318: Lẩu thái hải sản 2 × 350.000 đ; Bia Hà Nội 10 × 20.000 đ; Rau muống xào 1 × 60.000 đ; "
           "tổng 960.000 đ."),
    ent_bullets=["Món ăn → **Dish**; khách hàng → **Customer**; bàn → **Table**; NV → **User**.", REST_BUL,
                 STAT_BUL.format(g="lần gọi món", X="Dish").replace("Tổng số lượng, tổng tiền",
                                                                    "Tổng số lượng gọi, tổng doanh thu"),
                 "Tên món, giá, số lượng, ngày giờ → thuộc tính. Báo cáo, menu → không phải lớp."])

DE[24] = dict(
    system="RestMan", uc1="tim_mon", f2="Thống kê khách hàng theo doanh thu", grid=REST_GRID,
    stat=cus_rev(dict(frm="CustomerBookingFrm", what="Booking", var="bk", dao="BookingDAO",
                      m="getBookingOfCustomer", click1="click một khách hàng", click="click một lần gọi",
                      tbl="tblBooking", uc="Xem các lần gọi\ncủa khách hàng"),
                 REST_L3, ents=REST_ENTS + [("dish", "Dish", ["-id: int", "-name: String", "-price: float"])],
                 rels=[("bk", "x"), ("bill", "bk"), ("bk", "od"), ("od", "dish")]),
    scen2=stat_scen(
        name="Thống kê khách hàng theo doanh thu", person="Tuấn", sel="Thống kê khách hàng theo doanh thu",
        dates="01/09/2026 – 30/11/2026",
        table="xếp giảm dần theo doanh thu: 1 | Công ty Minh Phát | 5 lần | 18.400.000 đ; 2 | Lê Thị Hằng | 7 lần | "
              "6.300.000 đ; 3 | Trần Quốc Việt | 4 lần | 4.150.000 đ.",
        click1="Công ty Minh Phát",
        l2="các lần gọi: 12/09/2026 | bàn VIP 2 | 3.900.000 đ; 25/10/2026 | bàn VIP 1 | 5.200.000 đ; …",
        click2="lần gọi ngày 12/09/2026",
        l3="hóa đơn HĐ2207: Lẩu thái hải sản 4 × 350.000 đ; Gà nướng mật ong 3 × 200.000 đ; Bia Hà Nội 60 × 20.000 "
           "đ; …; tổng 3.900.000 đ."),
    ent_bullets=["Khách hàng → **Customer**; món ăn → **Dish**; bàn → **Table**; NV → **User**.", REST_BUL,
                 STAT_BUL.format(g="lần gọi món", X="Customer").replace("Tổng số lượng, tổng tiền",
                                                                        "Số lần gọi, tổng doanh thu"),
                 "Họ tên, tên món, giá, ngày giờ → thuộc tính. Báo cáo, menu → không phải lớp."])

# ------------------------------------------------------------------ Đề 25: RestMan thống kê NCC
DE[25] = dict(
    system="RestMan", uc1="tim_mon", f2="Thống kê nhà cung cấp theo lượng hàng nhập",
    grid=sup_grid("Ingredient", ["-name", "-unit", "-price", "-quantity"],
                  [("dish", 0, 0, "Dish", ["-name", "-type", "-price", "-description"])]),
    stat=sup_stat("Ingredient", "-unit: String", "nguyên liệu"),
    scen2=stat_scen(
        name="Thống kê nhà cung cấp theo lượng hàng nhập", person="Tuấn",
        sel="Thống kê nhà cung cấp theo lượng nhập", dates="01/10/2026 – 30/11/2026",
        table="xếp giảm dần theo tổng lượng nhập: 1 | Hải sản Hạ Long | 380 kg | 95.000.000 đ; 2 | Rau sạch Đà Lạt | "
              "350 kg | 10.500.000 đ; 3 | Thịt sạch CP | 210 kg | 33.600.000 đ.",
        click1="Hải sản Hạ Long",
        l2="các lần nhập: HN1004 | 04/10/2026 | 90 kg | 22.500.000 đ; HN1018 | 18/10/2026 | 100 kg | 25.000.000 đ; …",
        click2="lần nhập HN1004",
        l3="hóa đơn nhập: NV kho Dũng; Tôm sú 40 kg × 300.000 đ; Mực ống 50 kg × 210.000 đ; tổng 22.500.000 đ."),
    ent_bullets=["Món ăn → **Dish**; NV → **User**; nhà cung cấp → **Supplier**; nguyên liệu → **Ingredient**.",
                 SUP_BUL.format(n="nguyên liệu", D="Ingredient"), STAT_BUL.format(g="hóa đơn nhập", X="Supplier"),
                 "Tên nguyên liệu, đơn vị, số lượng, đơn giá → thuộc tính. Báo cáo, menu → không phải lớp."])

# ------------------------------------------------------------------ Đề 36: ShopMan thống kê khách hàng (3 mức)
DE[36] = dict(
    system="ShopMan", uc1="tim_shop", f2="Thống kê khách hàng theo doanh thu", grid=order_grid(SHOP_ITEM, bill=True),
    stat=cus_rev(dict(frm="CustomerOrderFrm", what="Order", var="o", dao="OrderDAO", m="getOrderOfCustomer",
                      click1="click một khách hàng", click="click một lần mua", tbl="tblOrder",
                      uc="Xem các lần mua\ncủa khách hàng"),
                 SHOP_L3, ents=order_ents(True) + [("item", "Item", ["-id: int", "-name: String", "-unit: String"])],
                 rels=[("o", "x"), ("o", "oi"), ("oi", "item"), ("bill", "o")]),
    scen2=stat_scen(
        name="Thống kê khách hàng theo doanh thu", person="Hà", sel="Thống kê khách hàng theo doanh thu",
        dates="01/10/2026 – 30/11/2026",
        table="xếp giảm dần theo doanh thu: 1 | Trần Thị Mai | 9 đơn | 7.850.000 đ; 2 | Lê Quang Huy | 6 đơn | "
              "5.120.000 đ; 3 | Phạm Văn Đức | 4 đơn | 2.640.000 đ.",
        click1="Trần Thị Mai",
        l2="các lần mua: ĐH2051 | 02/11/2026 | 1.240.000 đ; ĐH2140 | 15/11/2026 | 860.000 đ; …",
        click2="lần mua ĐH2051",
        l3="hóa đơn chi tiết: Gạo ST25 2 túi × 190.000 đ; Dầu ăn Neptune 4 chai × 54.000 đ; Sữa Vinamilk 1 thùng × "
           "380.000 đ; …; tổng 1.240.000 đ."),
    ent_bullets=["Khách hàng → **Customer**; NV → **User**; mặt hàng → **Item**.",
                 "Đơn hàng → **Order**; mỗi mặt hàng trong đơn kèm số lượng, đơn giá → **OrderedItem**; hóa đơn của "
                 "đơn → **Bill**.",
                 STAT_BUL.format(g="đơn hàng", X="Customer").replace("Tổng số lượng, tổng tiền",
                                                                     "Số đơn, tổng doanh thu"),
                 "Họ tên, tên hàng, đơn giá, ngày mua → thuộc tính. Báo cáo, menu → không phải lớp."])

if __name__ == "__main__":
    for n in map(int, sys.argv[1:]):
        build_stat_exam(BASE / f"Bai lam thu - De {n:02d}", de=n, **DE[n])
