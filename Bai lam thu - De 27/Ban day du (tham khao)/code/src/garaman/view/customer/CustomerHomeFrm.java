package garaman.view.customer;

import java.awt.FlowLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import javax.swing.JButton;
import javax.swing.JFrame;

/** Trang chủ của khách hàng: chọn đặt lịch hẹn hoặc tìm dịch vụ. */
public class CustomerHomeFrm extends JFrame implements ActionListener {
    private JButton btnBookAppointment;
    private JButton btnSearchService;

    public CustomerHomeFrm() {
        super("GaraMan - Khách hàng");
        btnBookAppointment = new JButton("Đặt lịch hẹn");
        btnSearchService = new JButton("Tìm dịch vụ");
        btnBookAppointment.addActionListener(this);
        btnSearchService.addActionListener(this);
        setLayout(new FlowLayout());
        add(btnBookAppointment);
        add(btnSearchService);
        setSize(400, 150);
        setDefaultCloseOperation(EXIT_ON_CLOSE);
    }

    /** Bấm "Đặt lịch hẹn" -> mở BookAppointmentFrm (thông điệp 1, 2). */
    @Override
    public void actionPerformed(ActionEvent e) {
        if (e.getSource() == btnBookAppointment) {
            new BookAppointmentFrm().setVisible(true);
            dispose();
        }
    }
}
