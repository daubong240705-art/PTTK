package garaman.model;

/** Thành viên hệ thống (nhân viên quản lí, bán hàng, kho). */
public class User {
    private int id;
    private String username;
    private String password;
    private String fullName;
    private String position;   // chức vụ: "manager", "sale", "warehouse"
    private String phone;

    public User() { }

    public User(String username, String password) {
        this.username = username;
        this.password = password;
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getUsername() { return username; }
    public void setUsername(String username) { this.username = username; }
    public String getPassword() { return password; }
    public void setPassword(String password) { this.password = password; }
    public String getFullName() { return fullName; }
    public void setFullName(String fullName) { this.fullName = fullName; }
    public String getPosition() { return position; }
    public void setPosition(String position) { this.position = position; }
    public String getPhone() { return phone; }
    public void setPhone(String phone) { this.phone = phone; }
}
