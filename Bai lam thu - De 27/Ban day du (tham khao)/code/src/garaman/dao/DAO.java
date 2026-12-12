package garaman.dao;

import java.sql.Connection;
import java.sql.DriverManager;

/** Lớp cha của mọi DAO: giữ một kết nối CSDL dùng chung. */
public class DAO {
    protected static Connection con;   // protected: các lớp DAO con dùng trực tiếp

    /** Mở kết nối tới CSDL garaman nếu chưa có. */
    public DAO() {
        if (con == null) {
            String url = "jdbc:mysql://localhost:3306/garaman?useUnicode=true&characterEncoding=UTF-8";
            try {
                Class.forName("com.mysql.cj.jdbc.Driver");
                con = DriverManager.getConnection(url, "root", "");  // tài khoản CSDL cấu hình khi triển khai
            } catch (Exception e) {
                e.printStackTrace();
            }
        }
    }
}
