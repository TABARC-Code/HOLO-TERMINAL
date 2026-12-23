"""Two clients consuming the same timed server envelope."""
from pathlib import Path
import time
from playwright.sync_api import sync_playwright
html=Path(__file__).resolve().parents[1].joinpath('index.html').read_text()
now=time.time(); alert={'row':[now,'iss','ECLIPSE','{}'],'start':now+3,'end':now+8,'message':'CONTACT LOST'}
raw={'version':1,'producer':'MCTL recorder','tables':{k:{'received':int(now*1000),'origin':'bridge','rows':[alert['row']] if k=='events' else []} for k in ['state','telemetry','events']},'coordination':{'enabled':True,'alert':alert}}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);errors=[]
    pages=[b.new_page(),b.new_page()]
    for p in pages:
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_content(html,timeout=10000)
        p.evaluate('''(raw)=>{mctlBridgeAllowed=()=>true;window.fetch=async()=>new Response(JSON.stringify(raw));startSync({epoch:'2026-01-01T00:00:00Z',role:'orbit',offset:0});$('syncLive').checked=true;$('syncLive').dispatchEvent(new Event('change'))}''',raw)
        p.wait_for_function('centralAlert!==null',timeout=8000)
        assert p.evaluate('centralAlert')==alert
        assert p.evaluate('(t)=>activeCentral(t)===null',alert['start']-.01)
        assert p.evaluate('(t)=>activeCentral(t).message',alert['start']+.01)=='CONTACT LOST'
        assert p.evaluate('(t)=>activeCentral(t)===null',alert['end'])
        assert p.evaluate('''()=>{try{validateCentral({enabled:true,alert:{...centralAlert,end:centralAlert.start+60}});return false}catch(e){return true}}''')
    assert pages[0].evaluate('centralAlert')==pages[1].evaluate('centralAlert')
    pages[0].evaluate('stopSync()');assert pages[0].evaluate('centralTimer===null && centralAlert===null && !$ ("syncLive").checked')
    pages[1].evaluate('async()=>{await apply(state())}');assert pages[1].evaluate('centralTimer===null && centralAlert===null')
    assert not errors,errors
    b.close()
print('PASS: two browser clients, shared alert interval, invalid envelope rejection, stop and project reset.')
