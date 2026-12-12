"""Vẽ lại Hình 5, 6 (Câu 3b) của Đề 27 bằng pttk_lib.design_uc: nối thực thể với form và DAO như slide Chương 7.

Chạy: python -X utf8 thiet_ke_moi.py "<thư mục Bai lam thu - De 27>/hinh"
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_cong_cu"))
from pttk_lib import AP, design_uc  # noqa: E402

H = Path(sys.argv[1])
USER = ("user", "User", ["-id: int", "-fullName: String", "-position: String"])
CUS = ("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String", "-email: String"])

design_uc(H / "h5-thiet-ke-dat-lich.png",
          forms=[("home", "CustomerHomeFrm", ["-btnBook: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("book", "BookAppointmentFrm", ["-txtDate: JTextField", "-cbxTime: JComboBox", "-btnNext: JButton"],
                  ["+BookAppointmentFrm()", AP]),
                 ("info", "CustomerInfoFrm", ["-time: Date", "-txtName: JTextField", "-txtPhone: JTextField",
                                              "-btnConfirm: JButton"], ["+CustomerInfoFrm(time: Date)", AP])],
          daos=[("adao", "AppointmentDAO", ["+getBookedTime(date: Date):", "    List<Date>",
                                            "+addAppointment(a: Appointment):", "    boolean"], "book"),
                ("cdao", "CustomerDAO", ["+getCustomerByPhone(phone: String):", "    Customer",
                                         "+addCustomer(c: Customer): boolean"], "info")],
          extra_dao_links=[("info", "adao")],
          ents=[("appt", "Appointment", ["-id: int", "-appointmentTime: Date", "-status: String",
                                         "-customer: Customer"]), CUS],
          ent_rels=[("appt", "cus")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-nhan-xe.png",
          forms=[("home", "SaleHomeFrm", ["-user: User", "-btnReceiveCar: JButton"], ["+SaleHomeFrm(u: User)", AP]),
                 ("scus", "SearchCustomerFrm", ["-txtName: JTextField", "-tblCustomer: JTable", "-btnAddNew: JButton"],
                  ["+SearchCustomerFrm(u: User)", AP]),
                 ("rcar", "ReceiveCarFrm", ["-customer: Customer", "-txtLicensePlate: JTextField", "-txtKey: JTextField",
                                            "-tblResult: JTable", "-tblSelected: JTable", "-order: RepairOrder"],
                  ["+ReceiveCarFrm(u: User, c: Customer)", AP]),
                 ("stech", "SelectTechnicianFrm", ["-order: RepairOrder", "-tblAssign: JTable", "-btnConfirm: JButton"],
                  ["+SelectTechnicianFrm(u: User,", "    o: RepairOrder)", AP])],
          daos=[("cdao", "CustomerDAO", ["+searchCustomer(name: String):", "    Customer[]",
                                         "+addCustomer(c: Customer): boolean"], "scus"),
                ("sdao", "ServiceDAO", ["+searchService(key: String):", "    Service[]"], "rcar"),
                ("pdao", "SparePartDAO", ["+searchSparePart(key: String):", "    SparePart[]"], "rcar"),
                ("tdao", "TechnicianDAO", ["+getAllTechnician(): Technician[]"], "stech"),
                ("rdao", "RepairOrderDAO", ["+addRepairOrder(o: RepairOrder):", "    boolean"], "stech")],
          ents=[USER, CUS,
                ("ro", "RepairOrder", ["-id: int", "-receiveDate: Date", "-licensePlate: String", "-status: String",
                                       "-customer: Customer", "-saleStaff: User", "-services: UsedService[]",
                                       "-spareParts: UsedSparePart[]"]),
                ("us", "UsedService", ["-id: int", "-service: Service", "-technician: Technician", "-price: float",
                                       "-quantity: int"]),
                ("usp", "UsedSparePart", ["-id: int", "-sparePart: SparePart", "-price: float", "-quantity: int"])],
          ent_rels=[("ro", "us"), ("ro", "usp"), ("ro", "cus"), ("ro", "user")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")
print("ok")
