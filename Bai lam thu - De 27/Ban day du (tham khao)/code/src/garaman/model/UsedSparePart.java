package garaman.model;

/** Một phụ tùng thay cho xe trong một lần sửa. */
public class UsedSparePart {
    private int id;
    private SparePart sparePart;
    private float price;
    private int quantity;

    public UsedSparePart() { }

    public UsedSparePart(SparePart sparePart, int quantity) {
        this.sparePart = sparePart;
        this.quantity = quantity;
        this.price = sparePart.getPrice();
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public SparePart getSparePart() { return sparePart; }
    public void setSparePart(SparePart sparePart) { this.sparePart = sparePart; }
    public float getPrice() { return price; }
    public void setPrice(float price) { this.price = price; }
    public int getQuantity() { return quantity; }
    public void setQuantity(int quantity) { this.quantity = quantity; }
}
