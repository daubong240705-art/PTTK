"""Đề 31 – GaraMan: khách hàng đặt lịch hẹn trực tuyến; NV quản lí thống kê nhà cung cấp theo lượng hàng nhập.

Đặt lịch hẹn giống Đề 27 nên dùng lại hình 3, 5 của Đề 27; kịch bản 1 lấy từ de29.py.
"""
import sys
from pathlib import Path

from pttk_lib import class_grid, deploy, package_diagram
from thongke import DEPLOY, copy_figs, scen1_of, stat_figs, stat_scen
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)
copy_figs(ROOT, "Bai lam thu - De 27", [("h3-giao-tiep-dat-lich.png", "h3-giao-tiep-1.png"),
                                        ("h5-thiet-ke-dat-lich.png", "h5-thiet-ke-1.png")])

class_grid(
    H / "h2-lop-phan-tich.png",
    [("cus", 0, 0, "Customer", ["-fullName", "-phone", "-email"]),
     ("appt", 0, 1, "Appointment", ["-appointmentTime", "-status", "-note"]),
     ("user", 0, 2, "User", ["-username", "-password", "-fullName", "-position"]),
     ("sup", 1, 0, "Supplier", ["-name", "-address", "-phone", "-email"]),
     ("ib", 1, 1, "ImportBill", ["-importDate", "-totalAmount", "-note"]),
     ("isp", 2, 1, "ImportedSparePart", ["-quantity", "-price"]),
     ("sp", 2, 2, "SparePart", ["-name", "-unit", "-price", "-quantity"])],
    [("cus", "appt", "1", "*"), ("sup", "ib", "1", "*"), ("user", "ib", "1", "*"), ("ib", "isp", "1", "*"),
     ("sp", "isp", "1", "*")],
)

views, daos, models = stat_figs(
    H, system="GaraMan", actor1="Khách hàng",
    main1=("dat", "Đặt lịch hẹn\ntrực tuyến", "a1", 200),
    subs1=[("ngay", "Chọn ngày giờ", "dat", 120), ("info", "Nhập thông tin\ncá nhân", "dat", 280)],
    title="Thống kê nhà cung cấp theo lượng nhập", X="Supplier", var="ss",
    stat_attrs=["-totalQuantity: int", "-totalAmount: float"],
    x_attrs=["-id: int", "-name: String", "-address: String", "-phone: String"],
    L2=dict(frm="SupplierImportFrm", what="ImportBill", var="ib", dao="ImportBillDAO", m="getImportBillOfSupplier",
            click1="click một nhà cung cấp", click="click một lần nhập", tbl="tblImport",
            uc="Xem các lần nhập\ncủa nhà cung cấp"),
    L3=dict(frm="ImportBillDetailFrm", dao="ImportedSparePartDAO", m="getImportedSparePartOfBill",
            ret="ImportedSparePart[]", attrs=["-bill: ImportBill", "-tblDetail: JTable"],
            show="hiện hóa đơn nhập tương ứng", uc="Xem hóa đơn\nnhập tương ứng"),
    extra_ents=[("ib", "ImportBill", ["-id: int", "-importDate: Date", "-totalAmount: float", "-supplier: Supplier",
                                      "-list: ImportedSparePart[]"]),
                ("isp", "ImportedSparePart", ["-id: int", "-sparePart: SparePart", "-quantity: int", "-price: float"]),
                ("sp", "SparePart", ["-id: int", "-name: String", "-unit: String"])],
    extra_rels=[("ib", "x"), ("ib", "isp"), ("isp", "sp")])

package_diagram(H / "h7-goi.png", "garaman", ["CustomerHomeFrm", "BookAppointmentFrm", "CustomerInfoFrm"] + views,
                ["DAO", "AppointmentDAO", "CustomerDAO"] + daos, ["Customer", "Appointment", "User"] + models)
deploy(H / "h8-trien-khai.png", "garaman", ["PC khách hàng", "PC nhân viên quản lí"], "garaman_db (tbl...)")

spec = dict(
    de=31, system="GaraMan", title="Hệ thống quản lý gara ô tô GaraMan",
    f1="Đặt lịch hẹn trực tuyến", f2="Thống kê nhà cung cấp theo lượng hàng nhập",
    intro="Hai chức năng: (1) khách hàng **đặt lịch hẹn trực tuyến**; (2) NV quản lí **thống kê nhà cung cấp theo "
          "lượng hàng nhập**. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp "
          "thực thể.",
    uc_para="Tác nhân: Khách hàng, NV quản lí. «include»: các bước bắt buộc; «extend»: xem các lần nhập và hóa đơn "
            "nhập chỉ xảy ra khi NV click vào một dòng.",
    scen1=scen1_of("de29.py"),
    scen2=stat_scen(
        name="Thống kê nhà cung cấp theo lượng hàng nhập", person="Hà",
        sel="Thống kê nhà cung cấp theo lượng nhập", dates="01/10/2026 – 30/11/2026",
        table="xếp giảm dần theo tổng số lượng nhập: 1 | Toyota Hà Đông | 320 phụ tùng | 64.500.000 đ; 2 | Phụ tùng "
              "Mỹ Đình | 210 phụ tùng | 31.200.000 đ; 3 | Lốp Bridgestone HN | 80 phụ tùng | 96.000.000 đ.",
        click1="Toyota Hà Đông",
        l2="các lần nhập: HN0412 | 05/10/2026 | 70 phụ tùng | 9.000.000 đ; HN0438 | 22/10/2026 | 150 phụ tùng | "
           "31.000.000 đ; …",
        click2="lần nhập HN0412",
        l3="hóa đơn nhập: NV kho Hùng; Má phanh trước Vios 20 × 300.000 đ; Lọc dầu 50 × 60.000 đ; tổng 9.000.000 đ."),
    ent_bullets=[
        "Khách hàng → **Customer**; lịch hẹn → **Appointment**; NV → **User**; nhà cung cấp → **Supplier**; phụ "
        "tùng → **SparePart**.",
        "Hóa đơn nhập → **ImportBill**; mỗi dòng phụ tùng nhập kèm số lượng, đơn giá → **ImportedSparePart**.",
        "Tổng số lượng, tổng tiền nhập là số liệu tính từ hóa đơn nhập → ở pha thiết kế dùng lớp **SupplierStat** "
        "kế thừa Supplier, không lưu bảng riêng.",
        "Ngày giờ hẹn, ngày bắt đầu, kết thúc → thuộc tính/tham số. Báo cáo, menu → không phải lớp.",
    ],
    deploy_para=DEPLOY.format(a="khách hàng"),
    sizes={"h2": 10, "h3": 7, "h4": 12, "h5": 7, "h6": 15},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
