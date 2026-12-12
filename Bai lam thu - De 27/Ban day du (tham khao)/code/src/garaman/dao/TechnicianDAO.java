package garaman.dao;

import garaman.model.Technician;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.util.ArrayList;
import java.util.List;

/** Truy cập bảng tblTechnician. */
public class TechnicianDAO extends DAO {

    public TechnicianDAO() { super(); }

    /** Lấy danh sách tất cả nhân viên kỹ thuật để phân công. */
    public Technician[] getAllTechnician() {
        List<Technician> list = new ArrayList<>();
        try (PreparedStatement ps = con.prepareStatement("SELECT * FROM tblTechnician")) {
            ResultSet rs = ps.executeQuery();
            while (rs.next()) {
                Technician t = new Technician();
                t.setId(rs.getInt("id"));
                t.setFullName(rs.getString("fullName"));
                t.setPhone(rs.getString("phone"));
                t.setSpecialty(rs.getString("specialty"));
                list.add(t);
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return list.toArray(new Technician[0]);
    }
}
