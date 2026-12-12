package garaman.model;

/** Một dịch vụ khách dùng trong một lần sửa xe, kèm NV kỹ thuật phụ trách. */
public class UsedService {
    private int id;
    private Service service;
    private Technician technician;
    private float price;      // đơn giá tại thời điểm dùng
    private int quantity;

    public UsedService() { }

    public UsedService(Service service, int quantity) {
        this.service = service;
        this.quantity = quantity;
        this.price = service.getPrice();
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public Service getService() { return service; }
    public void setService(Service service) { this.service = service; }
    public Technician getTechnician() { return technician; }
    public void setTechnician(Technician technician) { this.technician = technician; }
    public float getPrice() { return price; }
    public void setPrice(float price) { this.price = price; }
    public int getQuantity() { return quantity; }
    public void setQuantity(int quantity) { this.quantity = quantity; }
}
