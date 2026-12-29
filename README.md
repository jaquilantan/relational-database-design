# One wide table, rebuilt as four

Three small databases designed on paper, then built in SQLite and tested until something broke.

![Four blueprint sheets](report/preview.png)

**[See the drawings (PDF)](report/Database_Design_Blueprint.pdf)**

## What's here

| File | Design |
|---|---|
| `sql/01_invoice_flat.sql` | An invoice table that repeats vendor, product and date on every row |
| `sql/02_invoice_3nf.sql` | The same facts in four tables (third normal form) |
| `sql/03_charter.sql` | A charter airline: six tables, with separate links for pilot and copilot |
| `sql/04_drive_log.sql` | Drivers and trucks, joined through a dated log |
| `load_test.py` | 13 checks that try to break each design |

## Run it

You only need Python 3.

```bash
python3 load_test.py
```

## What the checks show

- Joined back together, the four invoice tables return the original table exactly.
- Renaming one vendor changes **four rows** in the wide table and **one** in the new design.
- An employee who isn't a pilot can't be booked as a copilot.

Four of the checks rebuild mistakes that an AI assistant made in its first drafts: a key that let a driver use each truck only once, a missing foreign key, a vendor link that was dropped, and an invoice that could hold only one product. I caught them by checking each draft against sample rows. The tests came later and show each one failing.

## Credits

The charter tables and keys follow the RobCor example in Coronel and Morris, *Database Systems*. The rows in every table are invented.

I designed the tables and keys, using Claude for first drafts that I checked and corrected. I also used Claude to turn the designs into SQL, write the tests, draw the sheets and draft this page. Code is under the MIT License.
