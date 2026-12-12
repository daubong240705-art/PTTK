package garaman.view.sale;

import garaman.dao.ServiceDAO;
import garaman.dao.SparePartDAO;
import garaman.model.Car;
import garaman.model.Customer;
import garaman.model.Service;
import garaman.model.SparePart;
import garaman.model.UsedService;
import garaman.model.UsedSparePart;
import garaman.model.User;
import java.awt.BorderLayout;
import java.awt.GridLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.util.ArrayList;
import java.util.List;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.JTextField;
import javax.swing.table.DefaultTableModel;

/** Nhập xe, lặp tìm và chọn dịch vụ / phụ tùng khách yêu cầu. */
public class ReceiveCarFrm extends JFrame implements ActionListener {
    private User user;
    private Customer customer;
    private JTextField txtLicensePlate;
    private JTextField txtBrand;
    private JTextField txtKey;
    private JButton btnSearch;
    private JTable tblResult;          // kết quả tìm: cả dịch vụ và phụ tùng
    private JTextField txtQuantity;
    private JButton btnAdd;
    private JTable tblSelected;        // danh sách đã chọn
    private JButton btnSelectTech;
    private List<UsedService> usedServices = new ArrayList<>();
    private List<UsedSparePart> usedSpareParts = new ArrayList<>();
    private List<Object> results = new ArrayList<>();   // Service hoặc SparePart theo dòng của tblResult

    public ReceiveCarFrm(User u, Customer c) {
        super("Nhận xe - khách hàng: " + c.getFullName());
        this.user = u;
        this.customer = c;
        txtLicensePlate = new JTextField();
        txtBrand = new JTextField();
        txtKey = new JTextField();
        txtQuantity = new JTextField("1");
        btnSearch = new JButton("Tìm");
        btnAdd = new JButton("Thêm vào phiếu");
        btnSelectTech = new JButton("Chọn NV kỹ thuật");
        tblResult = new JTable(new DefaultTableModel(new Object[]{"Loại", "Tên", "Đơn giá", "Tồn"}, 0));
        tblSelected = new JTable(new DefaultTableModel(new Object[]{"Loại", "Tên", "Đơn giá", "SL"}, 0));
        btnSearch.addActionListener(this);
        btnAdd.addActionListener(this);
        btnSelectTech.addActionListener(this);
        JPanel form = new JPanel(new GridLayout(4, 2, 6, 6));
        form.add(new JLabel("Biển số:")); form.add(txtLicensePlate);
        form.add(new JLabel("Hãng xe:")); form.add(txtBrand);
        form.add(txtKey); form.add(btnSearch);
        form.add(txtQuantity); form.add(btnAdd);
        JPanel center = new JPanel(new GridLayout(2, 1));
        center.add(new JScrollPane(tblResult));
        center.add(new JScrollPane(tblSelected));
        add(form, BorderLayout.NORTH);
        add(center, BorderLayout.CENTER);
        add(btnSelectTech, BorderLayout.SOUTH);
        setSize(650, 520);
    }

    /**
     * btnSearch: gọi ServiceDAO.searchService và SparePartDAO.searchSparePart (15-18).
     * btnAdd: tạo UsedService / UsedSparePart từ dòng đang chọn (19-21), lặp đến khi đủ.
     * btnSelectTech: mở SelectTechnicianFrm với khách, xe và hai danh sách (22, 23).
     */
    @Override
    public void actionPerformed(ActionEvent e) {
        if (e.getSource() == btnSearch) {
            String key = txtKey.getText().trim();
            DefaultTableModel m = (DefaultTableModel) tblResult.getModel();
            m.setRowCount(0);
            results.clear();
            for (Service s : new ServiceDAO().searchService(key)) {
                results.add(s);
                m.addRow(new Object[]{"Dịch vụ", s.getName(), s.getPrice(), ""});
            }
            for (SparePart p : new SparePartDAO().searchSparePart(key)) {
                results.add(p);
                m.addRow(new Object[]{"Phụ tùng", p.getName(), p.getPrice(), p.getQuantity()});
            }
        } else if (e.getSource() == btnAdd) {
            int row = tblResult.getSelectedRow();
            if (row < 0) {
                return;
            }
            int qty = Integer.parseInt(txtQuantity.getText().trim());
            Object item = results.get(row);
            DefaultTableModel sel = (DefaultTableModel) tblSelected.getModel();
            if (item instanceof Service s) {
                usedServices.add(new UsedService(s, qty));
                sel.addRow(new Object[]{"Dịch vụ", s.getName(), s.getPrice(), qty});
            } else if (item instanceof SparePart p) {
                if (qty > p.getQuantity()) {
                    JOptionPane.showMessageDialog(this, "Không đủ phụ tùng trong kho!");
                    return;
                }
                usedSpareParts.add(new UsedSparePart(p, qty));
                sel.addRow(new Object[]{"Phụ tùng", p.getName(), p.getPrice(), qty});
            }
        } else if (e.getSource() == btnSelectTech) {
            if (txtLicensePlate.getText().isBlank() || usedServices.isEmpty() && usedSpareParts.isEmpty()) {
                JOptionPane.showMessageDialog(this, "Nhập biển số và chọn ít nhất một dịch vụ / phụ tùng!");
                return;
            }
            Car car = new Car(txtLicensePlate.getText().trim(), txtBrand.getText().trim(), customer);
            new SelectTechnicianFrm(user, customer, car, usedServices, usedSpareParts).setVisible(true);
            dispose();
        }
    }
}
