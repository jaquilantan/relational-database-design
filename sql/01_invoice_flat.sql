-- One wide table: every fact about a sale on one row (first normal form).
-- All rows are invented.
CREATE TABLE INVOICE_FLAT (
  INV_NUM    INTEGER NOT NULL,
  PROD_NUM   TEXT    NOT NULL,
  SALE_DATE  TEXT    NOT NULL,   -- depends on INV_NUM alone
  PROD_LABEL TEXT    NOT NULL,   -- depends on PROD_NUM alone
  VEND_CODE  INTEGER NOT NULL,   -- depends on PROD_NUM alone
  VEND_NAME  TEXT    NOT NULL,   -- depends on VEND_CODE
  PROD_PRICE REAL    NOT NULL,   -- depends on PROD_NUM alone
  QUANT_SOLD INTEGER NOT NULL,   -- the only fact that needs the whole key
  PRIMARY KEY (INV_NUM, PROD_NUM)
);
INSERT INTO INVOICE_FLAT VALUES
 (5001,'P-10','2026-03-02','Rotary sander',  71,'Alder Supply', 49.95,1),
 (5001,'P-11','2026-03-02','Drill bit, 6 mm',71,'Alder Supply',  3.45,8),
 (5001,'P-20','2026-03-02','Band saw',       84,'Brightline',   39.99,1),
 (5002,'P-10','2026-03-02','Rotary sander',  71,'Alder Supply', 49.95,2),
 (5003,'P-30','2026-03-03','Power drill',    90,'Cobalt Tools', 87.75,1),
 (5003,'P-11','2026-03-03','Drill bit, 6 mm',71,'Alder Supply',  3.45,4);
