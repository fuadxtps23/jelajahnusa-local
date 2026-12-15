CREATE TABLE IF NOT EXISTS bookings (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  booking_id VARCHAR(64) NOT NULL UNIQUE,
  customer_name VARCHAR(120) NOT NULL,
  destination VARCHAR(120) NOT NULL,
  booking_date DATE NOT NULL,
  total_price DECIMAL(12,2) NOT NULL,
  payment_method VARCHAR(40) NOT NULL,
  status ENUM('CONFIRMED','CANCELLED') NOT NULL DEFAULT 'CONFIRMED',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reviews (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  review_id VARCHAR(64) NOT NULL UNIQUE,
  destination VARCHAR(120) NOT NULL,
  review_text TEXT NOT NULL,
  language VARCHAR(10) DEFAULT 'id',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT IGNORE INTO bookings
(booking_id, customer_name, destination, booking_date, total_price, payment_method, status) VALUES
('JN-1001','Alya','Bali','2026-01-05',1250000,'transfer','CONFIRMED'),
('JN-1002','Bima','Yogyakarta','2026-01-12',850000,'ewallet','CONFIRMED'),
('JN-1003','Citra','Bali','2026-02-02',1500000,'transfer','CANCELLED'),
('JN-1004','Doni','Lombok','2026-02-14',2100000,'card','CONFIRMED'),
('JN-1005','Eka','Yogyakarta','2026-03-01',950000,'ewallet','CONFIRMED'),
('JN-1006','Fajar','Bali','2026-03-18',1750000,'card','CONFIRMED');

INSERT IGNORE INTO reviews (review_id,destination,review_text,language) VALUES
('RV-001','Bali','Pemandangannya bagus dan pelayanannya ramah, saya sangat puas.','id'),
('RV-002','Bali','Hotel kurang bersih dan proses check-in sangat lambat.','id'),
('RV-003','Yogyakarta','The tour guide was friendly and the trip was wonderful.','en'),
('RV-004','Lombok','Transportasi terlambat, kamar kurang nyaman, tetapi pantainya indah.','id');
