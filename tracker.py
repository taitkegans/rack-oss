"""Local transactional inventory for Claude Code. No network access."""
import json, re, sqlite3, sys
from pathlib import Path
from decimal import Decimal
from urllib.parse import urlsplit

SITES = 'facebook ebay depop poshmark vinted'.split()
DB = Path(__file__).with_name('inventory.sqlite3')

def require(condition, message='Invalid transition. Check status before proceeding.'):
    if not condition:
        raise ValueError(message)

def run(db, command, *args):
    db.row_factory = sqlite3.Row
    with db:
        db.execute('BEGIN IMMEDIATE')
        q = db.execute
        q('CREATE TABLE IF NOT EXISTS items(sku TEXT PRIMARY KEY,cents INTEGER,sale TEXT)')
        q('''CREATE TABLE IF NOT EXISTS listings(sku TEXT,site TEXT,state TEXT,
             url TEXT UNIQUE, PRIMARY KEY(sku,site))''')
        if command == 'status':
            return [dict(r) for r in q('SELECT * FROM items JOIN listings USING(sku) ORDER BY sku,site')]
        sku = args[0]
        require(re.fullmatch(r'[A-Za-z0-9_-]+',sku),'Use a simple SKU')
        item = q('SELECT * FROM items WHERE sku=?',(sku,)).fetchone()
        if command == 'add':
            _, price = args
            require(re.fullmatch(r'[0-9]+(?:\.[0-9]{1,2})?',price),'Invalid price')
            cents = int(Decimal(price)*100)
            require(cents>0 and (not item or item['cents']==cents),'Invalid or conflicting price')
            if not item:
                q('INSERT INTO items VALUES(?,?,NULL)',(sku,cents))
                db.executemany("INSERT INTO listings VALUES(?,?,'NEW',NULL)",[(sku,s) for s in SITES])
            return 'OK'
        site = args[1]
        require(item and site in SITES,'Unknown SKU or site')
        require(len(args)==(3 if command in ('sold','live') else 2),'Check arguments')
        row = q('SELECT * FROM listings WHERE sku=? AND site=?',(sku,site)).fetchone()
        state, url = row['state'], row['url']
        if command == 'sold':
            require(args[2].strip() and not item['sale'])
            q('UPDATE items SET sale=? WHERE sku=?',(site+' '+args[2],sku))
            q("""UPDATE listings SET state=CASE WHEN site=? THEN 'SOLD'
                 WHEN state='LIVE' THEN 'REMOVE' ELSE 'CHECK_SOLD' END WHERE sku=?""",(site,sku))
            return 'Check other sites immediately'
        if command == 'closed':
            require(item['sale'] and state in ('REMOVE','CHECK_SOLD'))
            state = 'CLOSED'
        else:
            require(not item['sale'],'Already sold')
            if command == 'begin':
                require(state=='NEW')
                state='CHECK'
            elif command == 'absent':
                require(state=='CHECK')
                state='NEW'
            elif command == 'live':
                require(state in ('NEW','CHECK'))
                u=urlsplit(args[2])
                host=u.hostname or ''
                domain=site+'.com'
                require(u.scheme=='https' and (host==domain or host.endswith('.'+domain)) and u.path.strip('/'),'Use a direct US listing URL')
                url=u._replace(query='',fragment='').geturl().rstrip('/')
                state='LIVE'
            else:
                raise ValueError('Unknown command')
        q('UPDATE listings SET state=?,url=? WHERE sku=? AND site=?',(state,url,sku,site))
        return state

if __name__=='__main__':
    try:
        print(json.dumps(run(sqlite3.connect(DB),*sys.argv[1:]),indent=2))
    except (ValueError,TypeError,IndexError,sqlite3.Error,OverflowError) as exc:
        sys.exit('STOP: '+str(exc))
