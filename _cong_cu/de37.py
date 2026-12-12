"""Đề 37 – ShopMan: khách hàng tra cứu thông tin hóa đơn; NV quản lí thống kê NCC theo lượng hàng nhập."""
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "ShopMan",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV quản lí", 640)],
    mains=[("tc", "Tra cứu thông tin\nhóa đơn", "kh", 200),
           ("tk", "Thống kê NCC theo\nlượng hàng nhập", "nv", 700)],
    subs=[("ct", "Xem chi tiết và\ntrạng thái hóa đơn", "tc", 200), ("dn", "Đăng nhập", ("tc", "tk"), 470),
          ("tg", "Chọn khoảng thời\ngian thống kê", "tk", 660),
          ("lan", "Xem các lần nhập\ncủa NCC", "tk", 860, "extend")],
    extends=[("hd", "Xem hóa đơn nhập", "lan")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("cus", 0, 0, "Customer", ["-fullName", "-phone", "-address"]),
     ("order", 0, 1, "Order", ["-orderDate", "-status", "-totalAmount"]),
     ("item", 1, 0, "Item", ["-name", "-unit", "-price", "-quantity"]),
     ("oi", 1, 1, "OrderedItem", ["-quantity", "-price"]),
     ("ii", 2, 0, "ImportedItem", ["-quantity", "-price"]),
     ("ib", 2, 1, "ImportBill", ["-importDate", "-totalAmount"]),
     ("sup", 2, 2, "Supplier", ["-name", "-address", "-phone", "-email"]),
     ("user", 3, 1, "User", ["-username", "-password", "-fullName", "-position"])],
    [("cus", "order", "1", "*"), ("order", "oi", "1", "*"), ("item", "oi", "1", "*"), ("item", "ii", "1", "*"),
     ("ib", "ii", "1", "*"), ("sup", "ib", "1", "*"), ("user", "ib", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Tra cứu thông tin hóa đơn", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 140), ("ol", ":OrderListFrm", 520), ("od", ":OrderDetailFrm", 900)],
     daos=[("odao", ":OrderDAO", 520)],
     amsgs={"home": [("1: chọn menu Theo dõi hóa đơn", True)],
            "ol": [("4: click một hóa đơn", True)],
            "od": [("6: hiện chi tiết và trạng thái", False)]},
     fmsgs=[("home", "ol", [("2: OrderListFrm(c)", True)]), ("ol", "od", [("5: OrderDetailFrm(o)", True)])],
     dmsgs=[("ol", "odao", [("3: getOrderOfCustomer(c)", True)])])

comm(H / "h4-giao-tiep-2.png", "Thống kê NCC theo lượng hàng nhập", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("sel", ":SelectStatFrm", 400), ("ss", ":SupplierStatFrm", 720),
            ("si", ":SupplierImportFrm", 1040), ("bd", ":ImportBillDetailFrm", 1340)],
     daos=[("ssd", ":SupplierStatDAO", 720), ("ibd", ":ImportBillDAO", 1040), ("iid", ":ImportedItemDAO", 1340)],
     amsgs={"home": [("1: chọn menu Xem báo cáo", True)],
            "sel": [("3: chọn TK NCC theo lượng nhập", True)],
            "ss": [("5: chọn ngày bắt đầu, kết thúc,\nclick Thống kê", True), ("7: click một NCC", True)],
            "si": [("10: click một lần nhập", True)],
            "bd": [("13: hiện hóa đơn nhập", False)]},
     fmsgs=[("home", "sel", [("2: SelectStatFrm(u)", True)]), ("sel", "ss", [("4: SupplierStatFrm(u)", True)]),
            ("ss", "si", [("8: SupplierImportFrm(u, ss, start, end)", True)]),
            ("si", "bd", [("11: ImportBillDetailFrm(u, ib)", True)])],
     dmsgs=[("ss", "ssd", [("6: getSupplierStat(start, end)", True)]),
            ("si", "ibd", [("9: getImportBillOfSupplier(\nss, start, end)", True)]),
            ("bd", "iid", [("12: getImportedItemOfBill(ib)", True)])])

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "CustomerHomeFrm", ["-customer: Customer", "-btnTrack: JButton"],
                  ["+CustomerHomeFrm(c: Customer)", AP]),
                 ("ol", "OrderListFrm", ["-list: Order[]", "-tblOrder: JTable"],
                  ["+OrderListFrm(c: Customer)", AP]),
                 ("od", "OrderDetailFrm", ["-order: Order", "-lblStatus: JLabel", "-tblItem: JTable",
                                           "-lblTotal: JLabel"], ["+OrderDetailFrm(o: Order)"])],
          daos=[("odao", "OrderDAO", ["+getOrderOfCustomer(c: Customer):", "    Order[]"], "ol")],
          ents=[("order", "Order", ["-id: int", "-orderDate: Date", "-status: String", "-totalAmount: float",
                                    "-customer: Customer", "-items: OrderedItem[]"]),
                ("oi", "OrderedItem", ["-id: int", "-item: Item", "-quantity: int", "-price: float"]),
                ("item", "Item", ["-id: int", "-name: String", "-unit: String"]),
                ("cus", "Customer", ["-id: int", "-fullName: String", "-address: String"])],
          ent_rels=[("order", "oi"), ("oi", "item"), ("order", "cus")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnReport: JButton"], ["+ManagerHomeFrm(u: User)", AP]),
                 ("sel", "SelectStatFrm", ["-btnSupplierStat: JButton"], ["+SelectStatFrm(u: User)", AP]),
                 ("ss", "SupplierStatFrm", ["-txtStart: JTextField", "-txtEnd: JTextField", "-btnStat: JButton",
                                            "-tblStat: JTable", "-list: SupplierStat[]"],
                  ["+SupplierStatFrm(u: User)", AP]),
                 ("si", "SupplierImportFrm", ["-stat: SupplierStat", "-tblImport: JTable", "-list: ImportBill[]"],
                  ["+SupplierImportFrm(u: User,", "    ss: SupplierStat, start: Date,", "    end: Date)", AP]),
                 ("bd", "ImportBillDetailFrm", ["-bill: ImportBill", "-tblItem: JTable"],
                  ["+ImportBillDetailFrm(u: User,", "    ib: ImportBill)"])],
          daos=[("ssd", "SupplierStatDAO", ["+getSupplierStat(start: Date,", "    end: Date): SupplierStat[]"], "ss"),
                ("ibd", "ImportBillDAO", ["+getImportBillOfSupplier(", "    s: Supplier, start: Date,",
                                          "    end: Date): ImportBill[]"], "si"),
                ("iid", "ImportedItemDAO", ["+getImportedItemOfBill(", "    ib: ImportBill): ImportedItem[]"], "bd")],
          ents=[("sst", "SupplierStat", ["-totalQuantity: int", "-totalAmount: float"]),
                ("sup", "Supplier", ["-id: int", "-name: String", "-address: String", "-phone: String"]),
                ("ib", "ImportBill", ["-id: int", "-importDate: Date", "-totalAmount: float", "-supplier: Supplier",
                                      "-user: User", "-items: ImportedItem[]"]),
                ("ii", "ImportedItem", ["-id: int", "-item: Item", "-quantity: int", "-price: float"]),
                ("item", "Item", ["-id: int", "-name: String", "-unit: String"])],
          ent_rels=[("sst", "sup", "gen"), ("ib", "sup"), ("ib", "ii"), ("ii", "item")],
          note="SupplierStat kế thừa Supplier, chứa số liệu thống kê (không lưu bảng riêng). Thoi rỗng ở lớp chứa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "shopman",
                ["CustomerHomeFrm", "OrderListFrm", "OrderDetailFrm", "ManagerHomeFrm", "SelectStatFrm",
                 "SupplierStatFrm", "SupplierImportFrm", "ImportBillDetailFrm"],
                ["DAO", "OrderDAO", "SupplierStatDAO", "ImportBillDAO", "ImportedItemDAO"],
                ["User", "Customer", "Item", "Order", "OrderedItem", "Supplier", "SupplierStat", "ImportBill",
                 "ImportedItem"])
deploy(H / "h8-trien-khai.png", "shopman", ["PC khách hàng", "PC nhân viên quản lí"], "shopman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=37, system="ShopMan", title="Hệ thống bán hàng bách hóa trực tuyến ShopMan",
    f1="Tra cứu thông tin hóa đơn", f2="Thống kê nhà cung cấp theo lượng hàng nhập",
    intro="Hai chức năng: (1) khách hàng **tra cứu thông tin hóa đơn**; (2) NV quản lí **thống kê nhà cung cấp theo "
          "lượng hàng nhập**. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp "
          "thực thể.",
    uc_para="Tác nhân: Khách hàng, NV quản lí; cả hai phải đăng nhập (dùng chung ca Đăng nhập). «include»: các bước "
            "bắt buộc; «extend»: xem các lần nhập và xem hóa đơn nhập chỉ xảy ra khi NV click vào một dòng.",
    scen1=dict(name="Tra cứu thông tin hóa đơn", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách Hoa đã đăng nhập, có đơn đặt hàng trực tuyến."),
        ("Hậu điều kiện", "Hoa xem được chi tiết và trạng thái hóa đơn."),
        ("Kịch bản chính", [
            "1. Hoa chọn menu **Theo dõi hóa đơn**.",
            "2. Hệ thống hiện danh sách hóa đơn đang đặt: DH1201 | 11/12/2026 | 245.000 đ | đã xuất; DH1230 | "
            "12/12/2026 | 98.000 đ | chờ duyệt.",
            "3. Hoa click DH1201.",
            "4. Hệ thống hiện chi tiết: Sữa tươi TH 1 L × 5 = 175.000 đ; Bánh mì sandwich × 2 = 70.000 đ; tổng "
            "245.000 đ; trạng thái \"đã xuất, đang giao\", NV giao hàng Đức.",
        ]),
        ("Ngoại lệ", ["2.1. Hoa chưa có hóa đơn nào: hệ thống báo danh sách trống."]),
    ]),
    scen2=dict(name="Thống kê nhà cung cấp theo lượng hàng nhập", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Hà đã đăng nhập."),
        ("Hậu điều kiện", "Hà xem được thống kê và hóa đơn nhập chi tiết."),
        ("Kịch bản chính", [
            "1. Hà chọn menu **Xem báo cáo**, rồi chọn **Thống kê NCC theo lượng hàng nhập**.",
            "2. Giao diện thống kê hiện ra: ô ngày bắt đầu, ngày kết thúc, nút **Thống kê**, bảng kết quả.",
            "3. Hà nhập 01/10/2026 – 30/11/2026, bấm **Thống kê**.",
            "4. Hệ thống hiện bảng xếp giảm dần theo lượng nhập: 1 | Vinamilk | 2.400 sp | 62.400.000 đ; "
            "2 | Kinh Đô | 1.150 sp | 28.750.000 đ; 3 | Hảo Hảo | 900 sp | 4.050.000 đ.",
            "5. Hà click Vinamilk.",
            "6. Hệ thống hiện 3 lần nhập: 03/10 (800 sp), 01/11 (1.000 sp), 25/11 (600 sp).",
            "7. Hà click lần 01/11.",
            "8. Hệ thống hiện hóa đơn nhập: Sữa tươi 1 L × 600 × 26.000 đ; Sữa chua × 400 × 6.000 đ; tổng "
            "18.000.000 đ; NV kho nhập: Nam.",
        ]),
        ("Ngoại lệ", ["4.1. Không có lần nhập nào trong khoảng thời gian: hệ thống báo, Hà chọn lại."]),
    ]),
    ent_bullets=[
        "Khách hàng → **Customer**; mặt hàng → **Item**; NV → **User**; nhà cung cấp → **Supplier**.",
        "Hóa đơn bán (đơn trực tuyến, có trạng thái) → **Order**; mặt hàng trong đơn kèm số lượng, giá → "
        "**OrderedItem**.",
        "Hóa đơn nhập → **ImportBill**; mặt hàng nhập kèm số lượng, giá nhập → **ImportedItem**.",
        "Tổng lượng nhập, tổng tiền là số liệu tính được → ở pha thiết kế dùng lớp **SupplierStat** kế thừa "
        "Supplier. Báo cáo, menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 8, "h4": 21, "h6": 21},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
