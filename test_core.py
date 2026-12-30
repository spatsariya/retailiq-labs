import csv, sqlite3, unittest
from collections import Counter
from key.sales import clean, report, total
from key.replay import setup, apply

class Checks(unittest.TestCase):
    def test_shift(self):
        self.assertEqual(report("data/first_shift.csv"), ({"valid":5,"invalid":2,"repeat":1},{"CRO":1000,"RYE":1500,"MUF":300},["MUF"]))
    def test_conflict(self):
        with open("data/first_shift.csv") as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(total(rows[:3]),2000)
        with self.assertRaises(ValueError):
            list(clean([rows[0],dict(rows[0],units="4")],Counter()))
    def test_retry(self):
        db = sqlite3.connect(":memory:")
        setup(db)
        self.assertEqual(apply(db,[("a","CRO",3)]*2),17)
        with self.assertRaises(sqlite3.IntegrityError):
            apply(db,[("b","CRO",1),("c","CRO",20)])
        self.assertEqual(apply(db,[]),17)
        with self.assertRaises(ValueError):
            apply(db,[("a","CRO",2)])
        db.close()
    def test_data(self):
        with open("data/daily.csv") as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),672)
        self.assertTrue(all(int(r['sold'])+int(r['waste'])==int(r['baked']) for r in rows))
if __name__ == '__main__':
    unittest.main()
