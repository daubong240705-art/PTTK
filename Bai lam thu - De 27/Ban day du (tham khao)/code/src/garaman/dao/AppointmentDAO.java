package garaman.dao;

import garaman.model.Appointment;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.Timestamp;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Date;
import java.util.List;

/** Truy cập bảng tblAppointment. */
public class AppointmentDAO extends DAO {

    public AppointmentDAO() { super(); }

    /** Trả về các giờ đã có lịch hẹn trong ngày `date` (để giao diện chỉ hiện giờ còn trống). */
    public List<Date> getBookedTime(Date date) {
        List<Date> result = new ArrayList<>();
        String sql = "SELECT appointmentTime FROM tblAppointment WHERE DATE(appointmentTime) = DATE(?) AND status <> 'cancelled'";
        try (PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setTimestamp(1, new Timestamp(startOfDay(date).getTime()));
            ResultSet rs = ps.executeQuery();
            while (rs.next()) {
                result.add(new Date(rs.getTimestamp("appointmentTime").getTime()));
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return result;
    }

    /** Lưu một lịch hẹn mới (khách hàng đã có id). Trả về true nếu lưu thành công. */
    public boolean addAppointment(Appointment a) {
        String sql = "INSERT INTO tblAppointment(appointmentTime, createdTime, status, note, customerId) VALUES (?, ?, ?, ?, ?)";
        try (PreparedStatement ps = con.prepareStatement(sql, PreparedStatement.RETURN_GENERATED_KEYS)) {
            ps.setTimestamp(1, new Timestamp(a.getAppointmentTime().getTime()));
            ps.setTimestamp(2, new Timestamp(a.getCreatedTime().getTime()));
            ps.setString(3, a.getStatus());
            ps.setString(4, a.getNote());
            ps.setInt(5, a.getCustomer().getId());
            ps.executeUpdate();
            ResultSet keys = ps.getGeneratedKeys();
            if (keys.next()) {
                a.setId(keys.getInt(1));
            }
            return true;
        } catch (Exception e) {
            e.printStackTrace();
            return false;
        }
    }

    private static Date startOfDay(Date d) {
        Calendar c = Calendar.getInstance();
        c.setTime(d);
        c.set(Calendar.HOUR_OF_DAY, 0);
        c.set(Calendar.MINUTE, 0);
        c.set(Calendar.SECOND, 0);
        c.set(Calendar.MILLISECOND, 0);
        return c.getTime();
    }
}
