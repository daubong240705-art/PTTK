package garaman.dao;

import garaman.model.SparePart;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.util.ArrayList;
import java.util.List;

/** Truy cập bảng tblSparePart. */
public class SparePartDAO extends DAO {

    public SparePartDAO() { super(); }

    /** Tìm các phụ tùng có tên chứa `key` (kèm số lượng tồn để kiểm tra khi chọn). */
    public SparePart[] searchSparePart(String key) {
        List<SparePart> list = new ArrayList<>();
        String sql = "SELECT * FROM tblSparePart WHERE name LIKE ?";
        try (PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, "%" + key + "%");
            ResultSet rs = ps.executeQuery();
            while (rs.next()) {
                SparePart p = new SparePart();
                p.setId(rs.getInt("id"));
                p.setName(rs.getString("name"));
                p.setUnit(rs.getString("unit"));
                p.setPrice(rs.getFloat("price"));
                p.setQuantity(rs.getInt("quantity"));
                p.setDescription(rs.getString("description"));
                list.add(p);
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return list.toArray(new SparePart[0]);
    }
}
