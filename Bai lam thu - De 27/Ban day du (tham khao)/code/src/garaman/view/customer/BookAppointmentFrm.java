package garaman.view.customer;

import garaman.dao.AppointmentDAO;
import java.awt.GridLayout;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.List;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JTextField;

/** Chọn ngày, xem các giờ còn trống và chọn giờ hẹn. */
public class BookAppointmentFrm extends JFrame implements ActionListener {
    private static final int[] SLOTS = {8, 9, 10, 11, 13, 14, 15, 16};  // khung giờ làm việc
    private JTextField txtDate;          // dd/MM/yyyy
    private JButton btnCheck;
    private JComboBox<String> cbxTime;
    private JButton btnNext;
    private List<Date> bookedTimes = new ArrayList<>();

    public BookAppointmentFrm() {
        super("Đặt lịch hẹn - chọn ngày giờ");
        txtDate = new JTextField();
        btnCheck = new JButton("Xem giờ trống");
        cbxTime = new JComboBox<>();
        btnNext = new JButton("Tiếp tục");
        btnCheck.addActionListener(this);
        btnNext.addActionListener(this);
        setLayout(new GridLayout(3, 2, 6, 6));
        add(new JLabel("Ngày (dd/MM/yyyy):")); add(txtDate);
        add(btnCheck); add(cbxTime);
        add(new JLabel()); add(btnNext);
        setSize(420, 160);
    }

    /**
     * btnCheck: gọi AppointmentDAO.getBookedTime(date) rồi chỉ đưa vào cbxTime các giờ chưa kín (thông điệp 3-5).
     * btnNext: tạo thời điểm hẹn và mở CustomerInfoFrm(time) (thông điệp 6, 7).
     */
    @Override
    public void actionPerformed(ActionEvent e) {
        try {
            Date day = new SimpleDateFormat("dd/MM/yyyy").parse(txtDate.getText().trim());
            if (e.getSource() == btnCheck) {
                bookedTimes = new AppointmentDAO().getBookedTime(day);
                cbxTime.removeAllItems();
                SimpleDateFormat hour = new SimpleDateFormat("H");
                for (int h : SLOTS) {
                    boolean busy = bookedTimes.stream().anyMatch(t -> Integer.parseInt(hour.format(t)) == h);
                    if (!busy) {
                        cbxTime.addItem(h + ":00");
                    }
                }
            } else if (e.getSource() == btnNext && cbxTime.getSelectedItem() != null) {
                Date time = new SimpleDateFormat("dd/MM/yyyy H:mm")
                        .parse(txtDate.getText().trim() + " " + cbxTime.getSelectedItem());
                new CustomerInfoFrm(time).setVisible(true);
                dispose();
            }
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, "Ngày không hợp lệ!");
        }
    }
}
