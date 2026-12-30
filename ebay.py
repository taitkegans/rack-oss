"""One US seller, fixed-price, quantity one. Explicit opt-in for writes."""
import json,os,uuid,base64
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from urllib.parse import urlencode,quote
import tracker
from core import meta,save,photos
def setting(k):
    val=os.getenv('EBAY_'+k,'').strip()
    if not val: raise ValueError('Set EBAY_'+k+' before publishing')
    return val
def enabled():
    return bool(os.getenv('EBAY_TOKEN') or os.getenv('EBAY_REFRESH'))
def token():
    if os.getenv('EBAY_REFRESH'):
        auth=base64.b64encode((setting('CLIENT')+':'+setting('SECRET')).encode()).decode()
        req=Request('https://api.ebay.com/identity/v1/oauth2/token',urlencode(dict(grant_type='refresh_token',refresh_token=setting('REFRESH'))).encode(),{'Authorization':'Basic '+auth})
        with urlopen(req,timeout=25) as r: return json.load(r)['access_token']
    return setting('TOKEN')
def client():
    key=token()
    def api(path,method='GET',data=None):
        media=isinstance(data,bytes)
        host='apim' if media or path.startswith('/commerce/media') else 'api'
        headers={'Authorization':'Bearer '+key,'Content-Language':'en-US','Content-Type':'application/json'}
        if media:
            b=uuid.uuid4().hex
            headers['Content-Type']='multipart/form-data; boundary='+b
            data=(f'--{b}\r\nContent-Disposition: form-data; name="image"; filename="item.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()+data+f'\r\n--{b}--\r\n'.encode())
        elif data is not None: data=json.dumps(data).encode()
        req=Request('https://'+host+'.ebay.com'+path,data,headers,method=method)
        try:
            with urlopen(req,timeout=40) as r:
                raw=r.read()
                if media and not raw:
                    return api('/commerce/media/v1_beta/image/'+quote(r.headers['Location'].split('/')[-1],safe=''))
                return json.loads(raw) if raw else {}
        except HTTPError as e:
            if e.code==404 and method=='GET' and path.startswith(BASE+'inventory_item/'): return None
            raise ValueError('eBay '+str(e.code)+' '+e.read(750).decode(errors='replace')) from None
    return api
BASE='/sell/inventory/v1/'
def publish(db,sku,api=None):
    m=meta(db,sku)
    row=db.execute("SELECT * FROM listings JOIN items USING(sku) WHERE site='ebay' AND sku=?",(sku,)).fetchone()
    if row['sale'] or row['state']!='NEW' or m.get('offer'): raise ValueError('Check existing offer first')
    for k in ['title','description','condition','catid','aspects']:
        if not m.get(k): raise ValueError('Missing '+k)
    aspects=json.loads(m['aspects'])
    if not isinstance(aspects,dict) or not aspects or not all(isinstance(v,list) and v and all(isinstance(x,str) for x in v) for v in aspects.values()): raise ValueError('Use aspect arrays')
    policies={k+'PolicyId':setting(k.upper()) for k in ['payment','return','fulfillment']}
    offer=dict(sku=sku,marketplaceId='EBAY_US',format='FIXED_PRICE',availableQuantity=1,
               categoryId=m['catid'],merchantLocationKey=setting('LOCATION'),listingDescription=m['description'],
               listingPolicies=policies,listingDuration='GTC',pricingSummary={'price':{'currency':'USD','value':f"{row['cents']/100:.2f}"}})
    api=api or client()
    path=BASE+'inventory_item/'+sku
    if api(path) is not None: raise ValueError('SKU exists on eBay. Reconcile in Seller Hub.')
    urls=m.get('urls','').split()
    if urls and not all(u.startswith('https://') for u in urls): raise ValueError('Use HTTPS photos')
    if not urls:
        urls=[api('/commerce/media/v1_beta/image/create_image_from_file','POST',p.read_bytes())['imageUrl'] for p in photos(sku,m)]
    tracker.run(db,'begin',sku,'ebay')
    api(path,'PUT',dict(availability={'shipToLocationAvailability':{'quantity':1}},condition=m['condition'],
                        product=dict(title=m['title'][:80],description=m['description'],aspects=aspects,imageUrls=urls)))
    m['offer']=api(BASE+'offer','POST',offer)['offerId']
    save(db,sku,m)
    listing=api(BASE+'offer/'+m['offer']+'/publish','POST')['listingId']
    check=api(BASE+'offer/'+m['offer'])
    if check.get('sku')!=sku or check.get('listing',{}).get('listingStatus')!='ACTIVE' or str(check['listing'].get('listingId'))!=str(listing):
        raise ValueError('Check pending listing in Seller Hub')
    tracker.run(db,'live',sku,'ebay','https://www.ebay.com/itm/'+str(listing))
def sync(db,api=None):
    api=api or client()
    for offset in range(0,10000,100):
        result=api('/sell/fulfillment/v1/order?limit=100&offset='+str(offset))
        for order in result.get('orders',[]):
            if order.get('orderPaymentStatus')!='PAID' or order.get('cancelStatus',{}).get('cancelState')!='NONE_REQUESTED': continue
            for line in order.get('lineItems',[]):
                sku=line.get('sku')
                lid=line.get('legacyItemId')
                if sku and lid and db.execute("SELECT 1 FROM listings WHERE sku=? AND site='ebay' AND state='LIVE' AND url=?",(sku,'https://www.ebay.com/itm/'+str(lid))).fetchone():
                    tracker.run(db,'sold',sku,'ebay',order['orderId'])
        if not result.get('next'): break
    if os.getenv('EBAY_AUTO_END')=='YES':
        for row in db.execute("SELECT * FROM listings WHERE site='ebay' AND state='REMOVE'").fetchall():
            sku=row['sku']
            oid=meta(db,sku).get('offer')
            if not oid: continue
            path=BASE+'offer/'+oid
            check=api(path)
            if check.get('sku')==sku and check.get('status')=='PUBLISHED' and row['url']=='https://www.ebay.com/itm/'+str(check['listing']['listingId']):
                api(path+'/withdraw','POST')
                if api(path).get('status')=='UNPUBLISHED': tracker.run(db,'closed',sku,'ebay')
