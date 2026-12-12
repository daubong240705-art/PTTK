package garaman.view.sale;

import garaman.dao.RepairOrderDAO;
import garaman.dao.TechnicianDAO;
import garaman.model.Car;
import garaman.model.Customer;
import garaman.model.RepairOrder;
import garaman.model.Technician;
import garaman.model.UsedService;
import garaman.model.UsedSparePart;
import garaman.model.User;
import java.awt.BorderLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.util.List;
import javax.swing.DefaultCellEditor;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JFrame;
import javax.swing.JOptionPane;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.table.DefaultTableModel;

/** Phân công NV kỹ thuật cho từng dịch vụ và xác nhận lưu phiếu nhận xe. */
public class SelectTechnicianFrm extends JFrame implements ActionListener {
    private User user;
    private Customer customer;
    private Car car;
    private List<UsedService> usedServices;
    private List<UsedSparePart> usedSpareParts;
    private Technician[] listTechnician;
    private JTable tblAssign;          // mỗi dòng: dịch vụ | NV kỹ thuật (combobox)
    private JButton btnConfirm;
    private RepairOrder order;

    public SelectTechnicianFrm(User u, Customer c, Car car, List<UsedService> ls, List<UsedSparePart> lp) {
        super("Nhận xe - chọn NV kỹ thuật");
        this.user = u;
        this.customer = c;
        this.car = car;
        this.usedServices = ls;
        this.usedSpareParts = lp;
        listTechnician = new TechnicianDAO().getAllTechnician();            // thông điệp 24, 25
        DefaultTableModel m = new DefaultTableModel(new Object[]{"Dịch vụ", "NV kỹ thuật"}, 0);
        for (UsedService us : usedServices) {
            m.addRow(new Object[]{us.getService().getName(), null});
        }
        tblAssign = new JTable(m);
        tblAssign.getColumnModel().getColumn(1).setCellEditor(new DefaultCellEditor(new JComboBox<>(listTechnician)));
        btnConfirm = new JButton("Xác nhận");
        btnConfirm.addActionListener(this);
        add(new JScrollPane(tblAssign), BorderLayout.CENTER);
        add(btnConfirm, BorderLayout.SOUTH);
        setSize(500, 320);
    }

    /**
     * Bấm "Xác nhận": gán NV kỹ thuật cho từng UsedService (27), tạo RepairOrder (28),
     * gọi RepairOrderDAO.addRepairOrder (29), báo thành công và quay về SaleHomeFrm (30).
     */
    @Override
    public void actionPerformed(ActionEvent e) {
        for (int i = 0; i < usedServices.size(); i++) {
            Object t = tblAssign.getValueAt(i, 1);
            if (!(t instanceof Technician)) {
                JOptionPane.showMessageDialog(this, "Chưa chọn NV kỹ thuật cho dịch vụ dòng " + (i + 1));
                return;
            }
            usedServices.get(i).setTechnician((Technician) t);
        }
        order = new RepairOrder(customer, car, user, usedServices, usedSpareParts);
        if (new RepairOrderDAO().addRepairOrder(order)) {
            JOptionPane.showMessageDialog(this, "Nhận xe thành công! Mã phiếu: " + order.getId());
            new SaleHomeFrm(user).setVisible(true);
            dispose();
        } else {
            JOptionPane.showMessageDialog(this, "Lưu phiếu thất bại, vui lòng thử lại!");
        }
    }
}
