"""Build each design in memory, then try to break it. Needs only Python."""
import sqlite3
from pathlib import Path

SQL = Path(__file__).parent / "sql"
passed = 0


def database(*files):
    con = sqlite3.connect(":memory:")
    con.execute("PRAGMA foreign_keys = ON")
    for name in files:
        con.executescript((SQL / name).read_text())
    return con


def rejects(con, statement):
    try:
        con.execute(statement)
    except sqlite3.IntegrityError:
        return True
    return False


def check(label, ok):
    global passed
    print(("PASS  " if ok else "FAIL  ") + label)
    if not ok:
        raise SystemExit(1)
    passed += 1


print("Invoice")
con = database("01_invoice_flat.sql", "02_invoice_3nf.sql")
rebuilt = con.execute("""
    SELECT INV_NUM, PROD_NUM, SALE_DATE, PROD_LABEL, VEND_CODE, VEND_NAME, PROD_PRICE, QUANT_SOLD
    FROM LINE JOIN INVOICE USING (INV_NUM) JOIN PRODUCT USING (PROD_NUM) JOIN VENDOR USING (VEND_CODE)
    ORDER BY INV_NUM, PROD_NUM""").fetchall()
original = con.execute("SELECT * FROM INVOICE_FLAT ORDER BY INV_NUM, PROD_NUM").fetchall()
check("joining the four tables returns the original table exactly", rebuilt == original)
flat = con.execute("UPDATE INVOICE_FLAT SET VEND_NAME = 'Alder Tools' WHERE VEND_CODE = 71").rowcount
split = con.execute("UPDATE VENDOR SET VEND_NAME = 'Alder Tools' WHERE VEND_CODE = 71").rowcount
check(f"renaming a vendor changes {flat} rows before and {split} after", flat == 4 and split == 1)
con.execute("INSERT INTO VENDOR VALUES (95, 'New vendor')")
check("a vendor can be added before its first sale", True)
check("a line for a missing invoice is rejected", rejects(con, "INSERT INTO LINE VALUES (9999, 'P-10', 1)"))
con.execute("CREATE TABLE INVOICE_DIRECT (INV_NUM INTEGER PRIMARY KEY, PROD_NUM TEXT)")
con.execute("INSERT INTO INVOICE_DIRECT VALUES (1, 'P-10')")
check("AI draft: without LINE, a second product on an invoice is rejected",
      rejects(con, "INSERT INTO INVOICE_DIRECT VALUES (1, 'P-20')"))
con.execute("CREATE TABLE PRODUCT_DRAFT AS SELECT PROD_NUM, PROD_LABEL, PROD_PRICE FROM PRODUCT")
shared = ({r[1] for r in con.execute("PRAGMA table_info(PRODUCT_DRAFT)")}
          & {r[1] for r in con.execute("PRAGMA table_info(VENDOR)")})
check("AI draft: without VEND_CODE, PRODUCT and VENDOR share no column to join on", not shared)

print("\nCharter airline")
con = database("03_charter.sql")
trip = "INSERT INTO CHARTER VALUES ({}, '2026-05-09', 'AUS', 'N100X', 10, {}, {})"
check("a trip with no copilot is accepted", con.execute("SELECT COUNT(*) FROM CHARTER WHERE CHAR_COPILOT IS NULL").fetchone()[0] == 1)
check("a trip with no pilot is rejected", rejects(con, trip.format(902, "NULL", "1")))
check("a copilot who is an employee but not a pilot is rejected", rejects(con, trip.format(903, 1, 3)))
draft = database("03_charter.sql")
draft.execute("CREATE TABLE CHARTER_DRAFT (CHAR_TRIP INTEGER PRIMARY KEY, CHAR_PILOT INTEGER REFERENCES PILOT (EMP_NUM), CHAR_COPILOT INTEGER)")
check("AI draft: without the fourth foreign key, that copilot is let through",
      not rejects(draft, "INSERT INTO CHARTER_DRAFT VALUES (903, 1, 3)"))
check("an aircraft in use cannot be deleted", rejects(con, "DELETE FROM AIRCRAFT WHERE AC_NUMBER = 'N100X'"))

print("\nDriver log")
con = database("04_drive_log.sql")
con.execute("INSERT INTO DRIVE_LOG VALUES (1, 7, '2026-06-01', 120)")
check("the same driver can take the same truck on another day",
      not rejects(con, "INSERT INTO DRIVE_LOG VALUES (1, 7, '2026-06-08', 95)"))
con.execute("CREATE TABLE DRIVE_LOG_DRAFT (DRIVER_ID INTEGER, TRUCK_NUM INTEGER, DRIVE_DATE TEXT, PRIMARY KEY (DRIVER_ID, TRUCK_NUM))")
con.execute("INSERT INTO DRIVE_LOG_DRAFT VALUES (1, 7, '2026-06-01')")
check("AI draft: keyed on driver and truck alone, the second trip is rejected",
      rejects(con, "INSERT INTO DRIVE_LOG_DRAFT VALUES (1, 7, '2026-06-08')"))

print(f"\n{passed} checks passed")
