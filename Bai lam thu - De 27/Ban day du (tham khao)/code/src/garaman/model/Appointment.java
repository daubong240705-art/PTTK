package garaman.model;

import java.util.Date;

/** Lịch hẹn sửa xe khách hàng đặt trực tuyến. */
public class Appointment {
    private int id;
    private Date appointmentTime;  // ngày giờ hẹn
    private Date createdTime;      // thời điểm đặt
    private String status;         // "booked", "done", "cancelled"
    private String note;
    private Customer customer;

    public Appointment() { }

    public Appointment(Date appointmentTime, Customer customer) {
        this.appointmentTime = appointmentTime;
        this.customer = customer;
        this.createdTime = new Date();
        this.status = "booked";
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public Date getAppointmentTime() { return appointmentTime; }
    public void setAppointmentTime(Date appointmentTime) { this.appointmentTime = appointmentTime; }
    public Date getCreatedTime() { return createdTime; }
    public void setCreatedTime(Date createdTime) { this.createdTime = createdTime; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
    public String getNote() { return note; }
    public void setNote(String note) { this.note = note; }
    public Customer getCustomer() { return customer; }
    public void setCustomer(Customer customer) { this.customer = customer; }
}
