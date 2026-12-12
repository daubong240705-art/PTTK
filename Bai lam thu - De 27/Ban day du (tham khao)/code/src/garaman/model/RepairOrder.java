package garaman.model;

import java.util.ArrayList;
import java.util.Date;
import java.util.List;

/** Phiếu nhận xe / phiếu sửa chữa: một lần khách đưa xe vào gara. */
public class RepairOrder {
    private int id;
    private Date receiveDate;
    private String status;                 // "received", "repairing", "done", "paid"
    private String note;
    private Customer customer;
    private Car car;
    private User saleStaff;                // NV bán hàng nhận xe
    private List<UsedService> usedServices = new ArrayList<>();
    private List<UsedSparePart> usedSpareParts = new ArrayList<>();

    public RepairOrder() { }

    public RepairOrder(Customer customer, Car car, User saleStaff,
                       List<UsedService> usedServices, List<UsedSparePart> usedSpareParts) {
        this.customer = customer;
        this.car = car;
        this.saleStaff = saleStaff;
        this.usedServices = usedServices;
        this.usedSpareParts = usedSpareParts;
        this.receiveDate = new Date();
        this.status = "received";
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public Date getReceiveDate() { return receiveDate; }
    public void setReceiveDate(Date receiveDate) { this.receiveDate = receiveDate; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
    public String getNote() { return note; }
    public void setNote(String note) { this.note = note; }
    public Customer getCustomer() { return customer; }
    public void setCustomer(Customer customer) { this.customer = customer; }
    public Car getCar() { return car; }
    public void setCar(Car car) { this.car = car; }
    public User getSaleStaff() { return saleStaff; }
    public void setSaleStaff(User saleStaff) { this.saleStaff = saleStaff; }
    public List<UsedService> getUsedServices() { return usedServices; }
    public void setUsedServices(List<UsedService> usedServices) { this.usedServices = usedServices; }
    public List<UsedSparePart> getUsedSpareParts() { return usedSpareParts; }
    public void setUsedSpareParts(List<UsedSparePart> usedSpareParts) { this.usedSpareParts = usedSpareParts; }
}
