package garaman.view.sale;

import garaman.dao.CustomerDAO;
import garaman.model.Customer;
import garaman.model.User;
import java.awt.BorderLayout;
import java.awt.FlowLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTable;
import javax.swing.JTextField;
import javax.swing.table.DefaultTableModel;

/** Tìm khách hàng theo tên; chọn khách có sẵn hoặc chuyển sang thêm mới. */
public class SearchCustomerFrm extends JFrame implements ActionListener {
    private User user;
    private JTextField txtName;
    private JButton btnSearch;
    private JTable tblCustomer;
    private JButton btnAddNew;
    private Customer[] listCustomer = new Customer[0];

    public SearchCustomerFrm(User u) {
        super("Nhận xe - tìm khách hàng");
        this.user = u;
        txtName = new JTextField(20);
        btnSearch = new JButton("Tìm");
        btnAddNew = new JButton("Thêm mới");
        tblCustomer = new JTable(new DefaultTableModel(new Object[]{"Mã", "Họ tên", "Điện thoại", "Địa chỉ"}, 0));
        btnSearch.addActionListener(this);
        btnAddNew.addActionListener(this);
        tblCustomer.addMouseListener(new MouseAdapter() {
            @Override
            public void mouseClicked(MouseEvent e) {   // thông điệp 6, 7: chọn khách có sẵn
                int row = tblCustomer.getSelectedRow();
                if (row >= 0) {
                    new ReceiveCarFrm(user, listCustomer[row]).setVisible(true);
                    dispose();
                }
            }
        });
        JPanel top = new JPanel(new FlowLayout());
        top.add(txtName); top.add(btnSearch); top.add(btnAddNew);
        add(top, BorderLayout.NORTH);
        add(new JScrollPane(tblCustomer), BorderLayout.CENTER);
        setSize(600, 350);
    }

    /** btnSearch: gọi CustomerDAO.searchCustomer(name) và hiện kết quả (3-5); btnAddNew: mở AddCustomerFrm (8, 9). */
    @Override
    public void actionPerformed(ActionEvent e) {
        if (e.getSource() == btnSearch) {
            listCustomer = new CustomerDAO().searchCustomer(txtName.getText().trim());
            DefaultTableModel m = (DefaultTableModel) tblCustomer.getModel();
            m.setRowCount(0);
            for (Customer c : listCustomer) {
                m.addRow(new Object[]{c.getId(), c.getFullName(), c.getPhone(), c.getAddress()});
            }
        } else if (e.getSource() == btnAddNew) {
            new AddCustomerFrm(user).setVisible(true);
            dispose();
        }
    }
}
