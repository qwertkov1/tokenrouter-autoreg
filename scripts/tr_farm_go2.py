import time, json
from playwright.sync_api import sync_playwright
CODE="49380262"; PASSWORD="Sb#k9x2mq7vz41"; EMAIL="USER_ALIAS@gmail.com"
pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp("http://127.0.0.1:9334")
ctx=b.contexts[0]; pg=ctx.pages[0]
cap=[]
def on_resp(resp):
    if '/api/' in resp.url or 'graphql' in resp.url:
        try: body=resp.text()[:400]
        except: body='?'
        cap.append({'u':resp.url[:110],'s':resp.status,'b':body})
pg.on("response",on_resp)
# refill (form may have reset)
setv=lambda n,v: pg.evaluate("""([n,v])=>{const el=document.querySelector(`input[name="${n}"]`);if(!el)return false;const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));return true}""",[n,v])
for n,v in [("signup_email",EMAIL),("signup_verification_code",CODE),("signup_password",PASSWORD)]:
    print(n,setv(n,v))
# check ALL inputs incl hidden/second password
print("ALL INPUTS:",pg.evaluate("""()=>Array.from(document.querySelectorAll('input')).map(i=>({n:i.name,t:i.type,ph:i.placeholder,v:i.value?i.value.slice(0,15):''}))"""))
pg.evaluate("""()=>{document.querySelectorAll('[role=checkbox],button[aria-checked]').forEach(c=>{for(let i=0;i<3&&c.getAttribute('aria-checked')!=='true';i++)c.click()});}""")
time.sleep(1)
# click and capture toast immediately
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/^sign up$/i.test((b.innerText||'').trim())&&!b.disabled);if(b)b.click();}""")
for i in range(6):
    time.sleep(0.7)
    t=pg.evaluate("""()=>{const els=Array.from(document.querySelectorAll('[class*=toast],[class*=Toast],[class*=message],[class*=Message],[role=alert]'));return els.map(e=>(e.innerText||'').trim()).filter(Boolean).slice(0,5)}""")
    if t: print("TOAST@",i,t)
print("URL:",pg.url)
print("CAPTURED:")
for c in cap: print(c['s'],c['u'],'|',c['b'][:300].replace('\n',' '))
pw.stop()
