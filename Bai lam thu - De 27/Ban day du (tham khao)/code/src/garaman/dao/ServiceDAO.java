package garaman.dao;

import garaman.model.Service;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.util.ArrayList;
import java.util.List;

/** Truy cập bảng tblService. */
public class ServiceDAO extends DAO {

    public ServiceDAO() { super(); }

    /** Tìm các dịch vụ có tên chứa `key`. */
    public Service[] searchService(String key) {
        List<Service> list = new ArrayList<>();
        String sql = "SELECT * FROM tblService WHERE name LIKE ?";
        try (PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, "%" + key + "%");
            ResultSet rs = ps.executeQuery();
            while (rs.next()) {
                Service s = new Service();
                s.setId(rs.getInt("id"));
                s.setName(rs.getString("name"));
                s.setPrice(rs.getFloat("price"));
                s.setDescription(rs.getString("description"));
                list.add(s);
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return list.toArray(new Service[0]);
    }
}
