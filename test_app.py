import os,tempfile,threading,unittest,io,json,base64,zipfile,time
from unittest.mock import patch
from urllib.request import urlopen,Request
from urllib.error import HTTPError
T=tempfile.TemporaryDirectory()
os.environ['RACK_HOME']=T.name
import app,core,ebay,tracker
from PIL import Image
def photo(i):
    b=io.BytesIO()
    Image.new('RGB',(100,100),(i,90,10)).save(b,'JPEG')
    return b.getvalue()
class TestRack(unittest.TestCase):
    def setUp(self):
        self.db=core.connect()
        self.addCleanup(self.db.close)
    def test_folder(self):
        f=core.IN/'$45 blue polo'
        f.mkdir()
        for i,n in enumerate(['front','back','tag']):
            p=f/(n+'.jpg')
            p.write_bytes(photo(20+i*40))
            os.utime(p,(1,1))
        self.assertFalse(core.scan(self.db))
        core.seen.clear()
        self.assertFalse(core.scan(self.db))
        self.assertEqual(self.db.execute("select count(*) from info where meta like '%blue polo%'").fetchone()[0],1)
    def test_csv(self):
        (core.ROOT/'crosslist-import.csv').write_text('Title,Images,Price,Description\n"Red, polo","a.jpg,b.jpg",30,Great\n')
        with zipfile.ZipFile(core.ROOT/'crosslist-photos.zip','w') as z:
            z.writestr('a.jpg',photo(150))
            z.writestr('b.jpg',photo(160))
        self.assertFalse(core.migrate(self.db))
        self.assertTrue(core.migrate(self.db))
        self.assertEqual(self.db.execute("select count(*) from listings where state='CHECK'").fetchone()[0],5)
    def test_http(self):
        server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        host='127.0.0.1:'+str(server.server_port)
        app.hosts.add(host)
        url='http://'+host
        def get(path,d=None):
            return urlopen(Request(url+path,json.dumps(d).encode() if d else None,{'X-Key':app.key,'Origin':url}),timeout=5).read()
        self.assertIn(app.key.encode(),get('/'))
        with self.assertRaises(HTTPError): urlopen(url+'/state')
        s=json.loads(get('/action',dict(action='upload',price='54',pics=[base64.b64encode(photo(i)).decode() for i in [200,220,240]])))
        get('/action',dict(action='save',sku=s,fields={'title':'Test Shirt'}))
        self.assertIn(b'Test Shirt',get('/state'))
        self.assertTrue(get('/photo/'+s+'/0').startswith(b'\xff\xd8'))
        z=zipfile.ZipFile(io.BytesIO(get('/pack/'+s+'/0')))
        self.assertEqual(len(z.namelist()),8)
        get('/action',dict(action='sold',sku=s,site='facebook',value='cash'))
        self.assertIn(b'CHECK_SOLD',get('/state'))
    @patch.dict(os.environ,{'EBAY_'+k:'test' for k in ['LOCATION','RETURN','PAYMENT','FULFILLMENT']})
    def test_ebay(self):
        db=self.db
        s=core.ingest(db,'55',[photo(80)],'Test','Polo',False,dict(catid='1',condition='USED_EXCELLENT',aspects='{"Brand":["A"]}'))
        def api(path,method='GET',data=None):
            if 'media' in path:return {'imageUrl':'https://example.org/photo.jpg'}
            if 'inventory_item' in path:return None
            if path.endswith('/offer'):return {'offerId':'123'}
            if path.endswith('/publish'):return {'listingId':'789'}
            if 'fulfillment' in path:return {'orders':[dict(orderPaymentStatus='PAID',cancelStatus={'cancelState':'NONE_REQUESTED'},lineItems=[dict(sku=s,legacyItemId='789')],orderId='order1')]}
            return dict(sku=s,listing=dict(listingId='789',listingStatus='ACTIVE'))
        ebay.publish(db,s,api)
        self.assertRaises(ValueError,ebay.publish,db,s,api)
        ebay.sync(db,api)
        self.assertEqual(db.execute('select sale from items where sku=?',(s,)).fetchone()[0],'ebay order1')
if __name__ == '__main__':
    unittest.main()
