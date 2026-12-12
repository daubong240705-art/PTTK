package garaman.view.sale;

import garaman.dao.CustomerDAO;
import garaman.model.Customer;
import garaman.model.User;
import java.awt.GridLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JTextField;

/** Thêm khách hàng mới khi tìm không thấy. */
public class AddCustomerFrm extends JFrame implements ActionListener {
    private User user;
    private JTextField txtFullName;
    private JTextField txtPhone;
    private JTextField txtAddress;
    private JTextField txtEmail;
    private JButton btnSave;
    private Customer customer;

    public AddCustomerFrm(User u) {
        super("Nhận xe - thêm khách hàng");
        this.user = u;
        txtFullName = new JTextField();
        txtPhone = new JTextField();
        txtAddress = new JTextField();
        txtEmail = new JTextField();
        btnSave = new JButton("Lưu");
        btnSave.addActionListener(this);
        setLayout(new GridLayout(5, 2, 6, 6));
        add(new JLabel("Họ tên:")); add(txtFullName);
        add(new JLabel("Điện thoại:")); add(txtPhone);
        add(new JLabel("Địa chỉ:")); add(txtAddress);
        add(new JLabel("Email:")); add(txtEmail);
        add(new JLabel()); add(btnSave);
        setSize(420, 220);
    }

    /** Bấm "Lưu": tạo Customer (11), gọi CustomerDAO.addCustomer (12), mở ReceiveCarFrm(user, customer) (13). */
    @Override
    public void actionPerformed(ActionEvent e) {
        customer = new Customer(txtFullName.getText().trim(), txtPhone.getText().trim(),
                txtAddress.getText().trim(), txtEmail.getText().trim());
        if (new CustomerDAO().addCustomer(customer)) {
            new ReceiveCarFrm(user, customer).setVisible(true);
            dispose();
        } else {
            JOptionPane.showMessageDialog(this, "Không lưu được khách hàng (trùng số điện thoại?)");
        }
    }
}
