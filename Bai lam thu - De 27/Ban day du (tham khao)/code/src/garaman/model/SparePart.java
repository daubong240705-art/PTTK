package garaman.model;

/** Phụ tùng trong kho. */
public class SparePart {
    private int id;
    private String name;
    private String unit;       // đơn vị tính
    private float price;       // giá bán
    private int quantity;      // số lượng tồn
    private String description;

    public SparePart() { }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getName() { return name; }
    public void setName(String name) { this.name = name; }
    public String getUnit() { return unit; }
    public void setUnit(String unit) { this.unit = unit; }
    public float getPrice() { return price; }
    public void setPrice(float price) { this.price = price; }
    public int getQuantity() { return quantity; }
    public void setQuantity(int quantity) { this.quantity = quantity; }
    public String getDescription() { return description; }
    public void setDescription(String description) { this.description = description; }
}
