package garaman.model;

/** Nhân viên kỹ thuật (không đăng nhập hệ thống, được phân công theo dịch vụ). */
public class Technician {
    private int id;
    private String fullName;
    private String phone;
    private String specialty;  // chuyên môn

    public Technician() { }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getFullName() { return fullName; }
    public void setFullName(String fullName) { this.fullName = fullName; }
    public String getPhone() { return phone; }
    public void setPhone(String phone) { this.phone = phone; }
    public String getSpecialty() { return specialty; }
    public void setSpecialty(String specialty) { this.specialty = specialty; }

    @Override
    public String toString() { return fullName; }  // hiển thị trong JComboBox
}
