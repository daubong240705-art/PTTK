package garaman.view.customer;

import garaman.dao.AppointmentDAO;
import garaman.dao.CustomerDAO;
import garaman.model.Appointment;
import garaman.model.Customer;
import java.awt.GridLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.util.Date;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;

/** Nhập thông tin cá nhân và xác nhận lịch hẹn. */
public class CustomerInfoFrm extends JFrame implements ActionListener {
    private Date appointmentTime;
    private JTextField txtFullName;
    private JTextField txtPhone;
    private JTextField txtAddress;
    private JTextField txtEmail;
    private JTextArea txtNote;
    private JButton btnConfirm;
    private Customer customer;
    private Appointment appointment;

    public CustomerInfoFrm(Date time) {
        super("Đặt lịch hẹn - thông tin khách hàng");
        this.appointmentTime = time;
        txtFullName = new JTextField();
        txtPhone = new JTextField();
        txtAddress = new JTextField();
        txtEmail = new JTextField();
        txtNote = new JTextArea(2, 20);
        btnConfirm = new JButton("Xác nhận");
        btnConfirm.addActionListener(this);
        setLayout(new GridLayout(6, 2, 6, 6));
        add(new JLabel("Họ tên:")); add(txtFullName);
        add(new JLabel("Điện thoại:")); add(txtPhone);
        add(new JLabel("Địa chỉ:")); add(txtAddress);
        add(new JLabel("Email:")); add(txtEmail);
        add(new JLabel("Ghi chú:")); add(txtNote);
        add(new JLabel()); add(btnConfirm);
        setSize(460, 260);
    }

    /**
     * Bấm "Xác nhận": tạo Customer, Appointment (thông điệp 9, 10); tìm khách theo SĐT,
     * chưa có thì thêm mới (11, 12); lưu lịch hẹn (13); báo kết quả (14).
     */
    @Override
    public void actionPerformed(ActionEvent e) {
        if (txtFullName.getText().isBlank() || txtPhone.getText().isBlank()) {
            JOptionPane.showMessageDialog(this, "Vui lòng nhập họ tên và số điện thoại!");
            return;
        }
        customer = new Customer(txtFullName.getText().trim(), txtPhone.getText().trim(),
                txtAddress.getText().trim(), txtEmail.getText().trim());
        appointment = new Appointment(appointmentTime, customer);
        appointment.setNote(txtNote.getText());
        CustomerDAO cdao = new CustomerDAO();
        Customer old = cdao.getCustomerByPhone(customer.getPhone());
        if (old != null) {
            customer.setId(old.getId());
        } else if (!cdao.addCustomer(customer)) {
            JOptionPane.showMessageDialog(this, "Lỗi lưu thông tin khách hàng!");
            return;
        }
        if (new AppointmentDAO().addAppointment(appointment)) {
            JOptionPane.showMessageDialog(this, "Đặt lịch hẹn thành công!");
            new CustomerHomeFrm().setVisible(true);
            dispose();
        } else {
            JOptionPane.showMessageDialog(this, "Giờ hẹn vừa được đặt, vui lòng chọn giờ khác!");
        }
    }
}
