package garaman.model;

/** Xe của khách hàng được đưa vào gara. */
public class Car {
    private int id;
    private String licensePlate;  // biển số
    private String brand;         // hãng xe
    private String model;         // dòng xe
    private String note;
    private Customer owner;       // chủ xe

    public Car() { }

    public Car(String licensePlate, String brand, Customer owner) {
        this.licensePlate = licensePlate;
        this.brand = brand;
        this.owner = owner;
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getLicensePlate() { return licensePlate; }
    public void setLicensePlate(String licensePlate) { this.licensePlate = licensePlate; }
    public String getBrand() { return brand; }
    public void setBrand(String brand) { this.brand = brand; }
    public String getModel() { return model; }
    public void setModel(String model) { this.model = model; }
    public String getNote() { return note; }
    public void setNote(String note) { this.note = note; }
    public Customer getOwner() { return owner; }
    public void setOwner(Customer owner) { this.owner = owner; }
}
