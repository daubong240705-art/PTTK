package garaman.dao;

import garaman.model.RepairOrder;
import garaman.model.UsedService;
import garaman.model.UsedSparePart;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.Timestamp;

/** Lưu phiếu nhận xe cùng các dịch vụ, phụ tùng sử dụng (trong một giao dịch). */
public class RepairOrderDAO extends DAO {

    public RepairOrderDAO() { super(); }

    /**
     * Lưu phiếu: thêm xe nếu chưa có, thêm tblRepairOrder, các dòng tblUsedService,
     * tblUsedSparePart và trừ tồn kho phụ tùng. Lỗi ở bất kỳ bước nào thì rollback, trả về false.
     */
    public boolean addRepairOrder(RepairOrder o) {
        try {
            con.setAutoCommit(false);
            if (o.getCar().getId() == 0) {
                insertCar(o);
            }
            PreparedStatement ps = con.prepareStatement(
                    "INSERT INTO tblRepairOrder(receiveDate, status, note, customerId, carId, userId) VALUES (?, ?, ?, ?, ?, ?)",
                    PreparedStatement.RETURN_GENERATED_KEYS);
            ps.setTimestamp(1, new Timestamp(o.getReceiveDate().getTime()));
            ps.setString(2, o.getStatus());
            ps.setString(3, o.getNote());
            ps.setInt(4, o.getCustomer().getId());
            ps.setInt(5, o.getCar().getId());
            ps.setInt(6, o.getSaleStaff().getId());
            ps.executeUpdate();
            ResultSet keys = ps.getGeneratedKeys();
            if (keys.next()) {
                o.setId(keys.getInt(1));
            }
            for (UsedService us : o.getUsedServices()) {
                PreparedStatement p1 = con.prepareStatement(
                        "INSERT INTO tblUsedService(price, quantity, repairOrderId, serviceId, technicianId) VALUES (?, ?, ?, ?, ?)");
                p1.setFloat(1, us.getPrice());
                p1.setInt(2, us.getQuantity());
                p1.setInt(3, o.getId());
                p1.setInt(4, us.getService().getId());
                p1.setInt(5, us.getTechnician().getId());
                p1.executeUpdate();
            }
            for (UsedSparePart up : o.getUsedSpareParts()) {
                PreparedStatement p2 = con.prepareStatement(
                        "INSERT INTO tblUsedSparePart(price, quantity, repairOrderId, sparePartId) VALUES (?, ?, ?, ?)");
                p2.setFloat(1, up.getPrice());
                p2.setInt(2, up.getQuantity());
                p2.setInt(3, o.getId());
                p2.setInt(4, up.getSparePart().getId());
                p2.executeUpdate();
                PreparedStatement p3 = con.prepareStatement(
                        "UPDATE tblSparePart SET quantity = quantity - ? WHERE id = ? AND quantity >= ?");
                p3.setInt(1, up.getQuantity());
                p3.setInt(2, up.getSparePart().getId());
                p3.setInt(3, up.getQuantity());
                if (p3.executeUpdate() == 0) {
                    throw new IllegalStateException("Không đủ tồn kho: " + up.getSparePart().getName());
                }
            }
            con.commit();
            return true;
        } catch (Exception e) {
            e.printStackTrace();
            try { con.rollback(); } catch (Exception ignored) { }
            return false;
        } finally {
            try { con.setAutoCommit(true); } catch (Exception ignored) { }
        }
    }

    private void insertCar(RepairOrder o) throws Exception {
        PreparedStatement ps = con.prepareStatement(
                "INSERT INTO tblCar(licensePlate, brand, model, note, customerId) VALUES (?, ?, ?, ?, ?)",
                PreparedStatement.RETURN_GENERATED_KEYS);
        ps.setString(1, o.getCar().getLicensePlate());
        ps.setString(2, o.getCar().getBrand());
        ps.setString(3, o.getCar().getModel());
        ps.setString(4, o.getCar().getNote());
        ps.setInt(5, o.getCustomer().getId());
        ps.executeUpdate();
        ResultSet keys = ps.getGeneratedKeys();
        if (keys.next()) {
            o.getCar().setId(keys.getInt(1));
        }
    }
}
