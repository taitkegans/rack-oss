import unittest, sqlite3
from tracker import run

class Tests(unittest.TestCase):
    def setUp(self):
        db=sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        self.call=lambda s: run(db,*s.split())
        self.call('add A 45')
    def test_repeat(self):
        self.call('add A 45.00')
        self.assertEqual(len(self.call('status')),5)
        self.assertRaises(ValueError,self.call,'add A 46')
    def test_timeout(self):
        self.call('begin A ebay')
        self.assertRaises(ValueError,self.call,'begin A ebay')
        self.call('absent A ebay')
        self.call('begin A ebay')
        self.call('live A ebay https://www.ebay.com/itm/123')
        self.assertRaises(ValueError,self.call,'begin A ebay')
    def test_sale(self):
        self.call('live A depop https://www.depop.com/products/123')
        self.call('begin A ebay')
        self.call('sold A facebook order1')
        states={r['site']:r['state'] for r in self.call('status')}
        self.assertEqual(states['depop'],'REMOVE')
        self.assertEqual(states['ebay'],'CHECK_SOLD')
        self.assertRaises(ValueError,self.call,'begin A vinted')
        self.call('closed A depop')
        self.assertRaises(ValueError,self.call,'sold A ebay order2')
    def test_wrong_site(self):
        self.assertRaises(ValueError,self.call,'live A ebay https://www.depop.com/products/123')
    def test_duplicate_url(self):
        self.call('add B 12')
        self.call('live A ebay https://www.ebay.com/itm/123')
        self.assertRaises(sqlite3.IntegrityError,self.call,'live B ebay https://www.ebay.com/itm/123?ref=foo')
if __name__ == '__main__':
    unittest.main()
