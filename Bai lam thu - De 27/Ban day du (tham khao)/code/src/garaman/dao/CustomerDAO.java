package garaman.dao;

import garaman.model.Customer;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.util.ArrayList;
import java.util.List;

/** Truy cập bảng tblCustomer. */
public class CustomerDAO extends DAO {

    public CustomerDAO() { super(); }

    /** Tìm khách hàng có tên chứa `name` (dùng ở ca nhận xe). */
    public Customer[] searchCustomer(String name) {
        List<Customer> list = new ArrayList<>();
        String sql = "SELECT * FROM tblCustomer WHERE fullName LIKE ?";
        try (PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, "%" + name + "%");
            ResultSet rs = ps.executeQuery();
            while (rs.next()) {
                list.add(read(rs));
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return list.toArray(new Customer[0]);
    }

    /** Tìm khách hàng theo số điện thoại; trả về null nếu chưa có (dùng ở ca đặt lịch). */
    public Customer getCustomerByPhone(String phone) {
        String sql = "SELECT * FROM tblCustomer WHERE phone = ?";
        try (PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, phone);
            ResultSet rs = ps.executeQuery();
            if (rs.next()) {
                return read(rs);
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
        return null;
    }

    /** Thêm khách hàng mới, gán id sinh tự động vào đối tượng. Trả về true nếu thành công. */
    public boolean addCustomer(Customer c) {
        String sql = "INSERT INTO tblCustomer(fullName, phone, address, email, note) VALUES (?, ?, ?, ?, ?)";
        try (PreparedStatement ps = con.prepareStatement(sql, PreparedStatement.RETURN_GENERATED_KEYS)) {
            ps.setString(1, c.getFullName());
            ps.setString(2, c.getPhone());
            ps.setString(3, c.getAddress());
            ps.setString(4, c.getEmail());
            ps.setString(5, c.getNote());
            ps.executeUpdate();
            ResultSet keys = ps.getGeneratedKeys();
            if (keys.next()) {
                c.setId(keys.getInt(1));
            }
            return true;
        } catch (Exception e) {
            e.printStackTrace();
            return false;
        }
    }

    private Customer read(ResultSet rs) throws Exception {
        Customer c = new Customer();
        c.setId(rs.getInt("id"));
        c.setFullName(rs.getString("fullName"));
        c.setPhone(rs.getString("phone"));
        c.setAddress(rs.getString("address"));
        c.setEmail(rs.getString("email"));
        c.setNote(rs.getString("note"));
        return c;
    }
}
