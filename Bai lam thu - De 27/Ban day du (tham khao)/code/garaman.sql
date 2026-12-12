-- CSDL GaraMan (MySQL 8). Mỗi lớp thực thể -> một bảng; quan hệ 1-n -> khóa ngoại ở bảng phía n.
CREATE DATABASE IF NOT EXISTS garaman CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE garaman;

CREATE TABLE tblUser (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    username  VARCHAR(50)  NOT NULL UNIQUE,
    password  VARCHAR(100) NOT NULL,
    fullName  VARCHAR(100) NOT NULL,
    position  VARCHAR(30)  NOT NULL,          -- manager | sale | warehouse
    phone     VARCHAR(15)
);

CREATE TABLE tblCustomer (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    fullName  VARCHAR(100) NOT NULL,
    phone     VARCHAR(15)  NOT NULL UNIQUE,
    address   VARCHAR(255),
    email     VARCHAR(100),
    note      VARCHAR(255)
);

CREATE TABLE tblCar (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    licensePlate VARCHAR(20) NOT NULL UNIQUE,
    brand        VARCHAR(50),
    model        VARCHAR(50),
    note         VARCHAR(255),
    customerId   INT NOT NULL,
    FOREIGN KEY (customerId) REFERENCES tblCustomer(id)
);

CREATE TABLE tblAppointment (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    appointmentTime DATETIME    NOT NULL,
    createdTime     DATETIME    NOT NULL,
    status          VARCHAR(20) NOT NULL,       -- booked | done | cancelled
    note            VARCHAR(255),
    customerId      INT NOT NULL,
    FOREIGN KEY (customerId) REFERENCES tblCustomer(id)
);

CREATE TABLE tblService (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    price       FLOAT        NOT NULL,
    description VARCHAR(255)
);

CREATE TABLE tblSparePart (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    unit        VARCHAR(20),
    price       FLOAT        NOT NULL,
    quantity    INT          NOT NULL DEFAULT 0,
    description VARCHAR(255)
);

CREATE TABLE tblTechnician (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    fullName  VARCHAR(100) NOT NULL,
    phone     VARCHAR(15),
    specialty VARCHAR(100)
);

CREATE TABLE tblRepairOrder (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    receiveDate DATETIME    NOT NULL,
    status      VARCHAR(20) NOT NULL,           -- received | repairing | done | paid
    note        VARCHAR(255),
    customerId  INT NOT NULL,
    carId       INT NOT NULL,
    userId      INT NOT NULL,                   -- NV bán hàng nhận xe
    FOREIGN KEY (customerId) REFERENCES tblCustomer(id),
    FOREIGN KEY (carId)      REFERENCES tblCar(id),
    FOREIGN KEY (userId)     REFERENCES tblUser(id)
);

CREATE TABLE tblUsedService (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    price         FLOAT NOT NULL,
    quantity      INT   NOT NULL,
    repairOrderId INT   NOT NULL,
    serviceId     INT   NOT NULL,
    technicianId  INT   NOT NULL,
    FOREIGN KEY (repairOrderId) REFERENCES tblRepairOrder(id),
    FOREIGN KEY (serviceId)     REFERENCES tblService(id),
    FOREIGN KEY (technicianId)  REFERENCES tblTechnician(id)
);

CREATE TABLE tblUsedSparePart (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    price         FLOAT NOT NULL,
    quantity      INT   NOT NULL,
    repairOrderId INT   NOT NULL,
    sparePartId   INT   NOT NULL,
    FOREIGN KEY (repairOrderId) REFERENCES tblRepairOrder(id),
    FOREIGN KEY (sparePartId)   REFERENCES tblSparePart(id)
);

CREATE TABLE tblBill (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    paymentDate   DATETIME    NOT NULL,
    totalAmount   FLOAT       NOT NULL,
    paymentType   VARCHAR(20) NOT NULL,         -- cash | card | transfer
    note          VARCHAR(255),
    repairOrderId INT NOT NULL UNIQUE,          -- mỗi phiếu sửa có tối đa 1 hóa đơn
    userId        INT NOT NULL,                 -- NV nhận thanh toán
    FOREIGN KEY (repairOrderId) REFERENCES tblRepairOrder(id),
    FOREIGN KEY (userId)        REFERENCES tblUser(id)
);

CREATE TABLE tblSupplier (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,
    address VARCHAR(255),
    phone   VARCHAR(15),
    email   VARCHAR(100)
);

CREATE TABLE tblImportBill (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    importDate  DATETIME NOT NULL,
    totalAmount FLOAT    NOT NULL,
    note        VARCHAR(255),
    supplierId  INT NOT NULL,
    userId      INT NOT NULL,                   -- NV kho
    FOREIGN KEY (supplierId) REFERENCES tblSupplier(id),
    FOREIGN KEY (userId)     REFERENCES tblUser(id)
);

CREATE TABLE tblImportedSparePart (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    price        FLOAT NOT NULL,
    quantity     INT   NOT NULL,
    importBillId INT   NOT NULL,
    sparePartId  INT   NOT NULL,
    FOREIGN KEY (importBillId) REFERENCES tblImportBill(id),
    FOREIGN KEY (sparePartId)  REFERENCES tblSparePart(id)
);
