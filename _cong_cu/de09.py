"""Đề 9 – QLST (siêu thị điện máy): khách hàng tìm kiếm mặt hàng; NV kho duyệt đơn + xuất kho."""
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "QLST",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV kho", 640)],
    mains=[("tim", "Tìm kiếm mặt hàng", "kh", 200), ("duyet", "Duyệt đơn và\nxuất kho", "nv", 700)],
    subs=[("ct", "Xem chi tiết\nmặt hàng", "tim", 200), ("dn", "Đăng nhập", "duyet", 470),
          ("don", "Chọn đơn chưa xuất", "duyet", 640), ("gh", "Chọn NV giao hàng", "duyet", 810),
          ("in", "In hóa đơn", "duyet", 980)],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("cus", 0, 1, "Customer", ["-fullName", "-phone", "-address", "-email"]),
     ("user", 1, 0, "User", ["-username", "-password", "-fullName", "-position"]),
     ("order", 1, 1, "Order", ["-orderDate", "-shippingAddress", "-status", "-exportDate", "-totalAmount"]),
     ("ship", 1, 2, "Shipper", ["-fullName", "-phone", "-area"]),
     ("item", 2, 0, "Item", ["-name", "-brand", "-price", "-quantity", "-warranty", "-description"]),
     ("oi", 2, 1, "OrderedItem", ["-quantity", "-price"])],
    [("cus", "order", "1", "*"), ("user", "order", "1", "*"), ("ship", "order", "1", "*"),
     ("order", "oi", "1", "*"), ("item", "oi", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Tìm kiếm mặt hàng", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 140), ("s", ":SearchItemFrm", 520), ("d", ":ItemDetailFrm", 900)],
     daos=[("id", ":ItemDAO", 520)],
     amsgs={"home": [("1: chọn menu Tìm mặt hàng", True)],
            "s": [("3: nhập tên mặt hàng, click Tìm", True), ("5: click một mặt hàng", True)],
            "d": [("7: hiện thông tin chi tiết", False)]},
     fmsgs=[("home", "s", [("2: SearchItemFrm()", True)]), ("s", "d", [("6: ItemDetailFrm(i)", True)])],
     dmsgs=[("s", "id", [("4: searchItem(key)", True)])])

comm(H / "h4-giao-tiep-2.png", "Duyệt đơn và xuất kho", "NV kho",
     forms=[("home", ":WarehouseHomeFrm", 140), ("po", ":PendingOrderFrm", 520), ("ap", ":ApproveOrderFrm", 940)],
     daos=[("od", ":OrderDAO", 730), ("sd", ":ShipperDAO", 1120)],
     amsgs={"home": [("1: chọn menu Duyệt đơn", True)],
            "po": [("4: chọn một đơn chưa xuất", True)],
            "ap": [("7: chọn NV giao hàng,\nclick Xác nhận xuất", True), ("9: in hóa đơn, thông báo thành công",
                                                                         False)]},
     fmsgs=[("home", "po", [("2: PendingOrderFrm(u)", True)]), ("po", "ap", [("5: ApproveOrderFrm(u, o)", True)])],
     dmsgs=[("po", "od", [("3: getPendingOrder()", True)]), ("ap", "od", [("8: exportOrder(o)", True)]),
            ("ap", "sd", [("6: getAllShipper()", True)])])

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "CustomerHomeFrm", ["-btnSearch: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("s", "SearchItemFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblItem: JTable"],
                  ["+SearchItemFrm()", AP]),
                 ("d", "ItemDetailFrm", ["-item: Item", "-lblName: JLabel", "-lblPrice: JLabel",
                                         "-lblDescription: JLabel"], ["+ItemDetailFrm(i: Item)"])],
          daos=[("id", "ItemDAO", ["+searchItem(key: String): Item[]"], "s")],
          ents=[("item", "Item", ["-id: int", "-name: String", "-brand: String", "-price: float", "-quantity: int",
                                  "-warranty: int", "-description: String"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "WarehouseHomeFrm", ["-user: User", "-btnApprove: JButton"],
                  ["+WarehouseHomeFrm(u: User)", AP]),
                 ("po", "PendingOrderFrm", ["-list: Order[]", "-tblOrder: JTable"], ["+PendingOrderFrm(u: User)", AP]),
                 ("ap", "ApproveOrderFrm", ["-order: Order", "-tblDetail: JTable", "-cbxShipper: JComboBox",
                                            "-btnExport: JButton"], ["+ApproveOrderFrm(u: User, o: Order)", AP])],
          daos=[("od", "OrderDAO", ["+getPendingOrder(): Order[]", "+exportOrder(o: Order): boolean"], "po"),
                ("sd", "ShipperDAO", ["+getAllShipper(): Shipper[]"], "ap")],
          extra_dao_links=[("ap", "od")],
          ents=[("order", "Order", ["-id: int", "-orderDate: Date", "-status: String", "-exportDate: Date",
                                    "-totalAmount: float", "-customer: Customer", "-shipper: Shipper", "-user: User",
                                    "-items: OrderedItem[]"]),
                ("oi", "OrderedItem", ["-id: int", "-item: Item", "-quantity: int", "-price: float"]),
                ("item", "Item", ["-id: int", "-name: String", "-price: float", "-quantity: int"]),
                ("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String", "-address: String"]),
                ("ship", "Shipper", ["-id: int", "-fullName: String", "-phone: String"])],
          ent_rels=[("order", "oi"), ("oi", "item"), ("order", "cus"), ("order", "ship")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "qlst",
                ["CustomerHomeFrm", "SearchItemFrm", "ItemDetailFrm", "WarehouseHomeFrm", "PendingOrderFrm",
                 "ApproveOrderFrm"],
                ["DAO", "ItemDAO", "OrderDAO", "ShipperDAO"],
                ["User", "Customer", "Item", "Order", "OrderedItem", "Shipper"])
deploy(H / "h8-trien-khai.png", "qlst", ["PC khách hàng", "PC nhân viên kho"], "qlst_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=9, system="QLST", title="Hệ thống quản lý siêu thị điện máy QLST",
    f1="Tìm kiếm mặt hàng", f2="Duyệt đơn và xuất kho",
    intro="Hai chức năng: (1) khách hàng **tìm kiếm mặt hàng**; (2) NV kho **duyệt đơn và xuất kho**. Thiết kế "
          "theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV kho. NV giao hàng chỉ nhận hàng và hóa đơn, không thao tác trên phần mềm "
            "nên không là tác nhân. «include»: các bước con bắt buộc.",
    scen1=dict(name="Tìm kiếm mặt hàng", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng vào trang web QLST."),
        ("Hậu điều kiện", "Khách xem được thông tin chi tiết mặt hàng."),
        ("Kịch bản chính", [
            "1. Khách Hoa chọn menu **Tìm mặt hàng**.",
            "2. Giao diện tìm kiếm hiện ra: ô tên mặt hàng, nút **Tìm**, bảng kết quả.",
            "3. Hoa nhập \"tủ lạnh\", bấm **Tìm**.",
            "4. Hệ thống hiện: Tủ lạnh Samsung 236 L – 6.490.000 đ; Tủ lạnh LG Inverter 335 L – 10.990.000 đ; "
            "Tủ lạnh mini Aqua 90 L – 2.590.000 đ.",
            "5. Hoa click Tủ lạnh LG Inverter 335 L.",
            "6. Hệ thống hiện chi tiết: tên, hãng LG, giá 10.990.000 đ, còn 7 chiếc, bảo hành 24 tháng, mô tả "
            "\"2 cửa, ngăn đá trên, tiết kiệm điện\".",
        ]),
        ("Ngoại lệ", ["4.1. Không có mặt hàng chứa từ khóa: hệ thống báo không tìm thấy."]),
    ]),
    scen2=dict(name="Duyệt đơn và xuất kho", rows=[
        ("Tác nhân", "NV kho"),
        ("Tiền điều kiện", "NV kho Nam đã đăng nhập; có đơn trực tuyến chưa xuất."),
        ("Hậu điều kiện", "Đơn chuyển trạng thái đã xuất, có NV giao hàng phụ trách; tồn kho giảm."),
        ("Kịch bản chính", [
            "1. Nam chọn menu **Duyệt đơn**.",
            "2. Hệ thống hiện danh sách đơn chưa xuất: DH1201 | Hoa | 11/12/2026 | 11.880.000 đ; DH1202 | Bình | "
            "12/12/2026 | 2.590.000 đ.",
            "3. Nam chọn đơn DH1201.",
            "4. Giao diện duyệt đơn hiện chi tiết: Tủ lạnh LG Inverter 335 L × 1 = 10.990.000 đ; Ấm siêu tốc "
            "Philips × 2 = 890.000 đ; tổng 11.880.000 đ; hộp chọn NV giao hàng; nút **Xác nhận xuất**.",
            "5. Nam chọn NV giao hàng Đức (khu vực Hà Đông), bấm **Xác nhận xuất**.",
            "6. Hệ thống cập nhật đơn \"đã xuất\", trừ tồn kho, in hóa đơn và báo thành công.",
            "7. Nam đóng gói hàng, giao hàng và hóa đơn cho Đức.",
        ]),
        ("Ngoại lệ", ["2.1. Không có đơn chưa xuất: hệ thống báo danh sách trống.",
                      "6.1. Một mặt hàng không đủ tồn kho: hệ thống báo, Nam không xuất được đơn này."]),
    ]),
    ent_bullets=[
        "Khách hàng → **Customer**; mặt hàng điện máy → **Item**; NV kho → **User**; NV giao hàng (không đăng nhập) → "
        "**Shipper**.",
        "Đơn hàng trực tuyến (cũng là hóa đơn khi in) → **Order**, có trạng thái chưa xuất/đã xuất.",
        "Một đơn có nhiều mặt hàng kèm số lượng, giá (quan hệ n-n) → **OrderedItem**.",
        "Ngày đặt, ngày xuất, trạng thái, tổng tiền, hãng, bảo hành → thuộc tính. Menu, kho → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV kho; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 12, "h4": 14},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
