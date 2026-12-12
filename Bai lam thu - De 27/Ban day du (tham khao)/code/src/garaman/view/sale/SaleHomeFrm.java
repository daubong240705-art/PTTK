package garaman.view.sale;

import garaman.model.User;
import java.awt.FlowLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import javax.swing.JButton;
import javax.swing.JFrame;

/** Giao diện chính của nhân viên bán hàng sau khi đăng nhập. */
public class SaleHomeFrm extends JFrame implements ActionListener {
    private User user;
    private JButton btnReceiveCar;
    private JButton btnPayment;

    public SaleHomeFrm(User u) {
        super("GaraMan - NV bán hàng: " + u.getFullName());
        this.user = u;
        btnReceiveCar = new JButton("Nhận xe");
        btnPayment = new JButton("Thanh toán");
        btnReceiveCar.addActionListener(this);
        btnPayment.addActionListener(this);
        setLayout(new FlowLayout());
        add(btnReceiveCar);
        add(btnPayment);
        setSize(400, 150);
        setDefaultCloseOperation(EXIT_ON_CLOSE);
    }

    /** Bấm "Nhận xe" -> mở SearchCustomerFrm(user) (thông điệp 1, 2). */
    @Override
    public void actionPerformed(ActionEvent e) {
        if (e.getSource() == btnReceiveCar) {
            new SearchCustomerFrm(user).setVisible(true);
            dispose();
        }
    }
}
