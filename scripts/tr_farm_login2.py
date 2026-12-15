import time
from playwright.sync_api import sync_playwright
pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp("http://127.0.0.1:9334")
pg=b.contexts[0].pages[0]
# fill by order: first text input = email
pg.evaluate("""([em,pw])=>{
const set=(el,v)=>{const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));};
const ins=Array.from(document.querySelectorAll('input'));
const email=ins.find(i=>i.type==='text'||i.type==='email');
const pass=ins.find(i=>i.type==='password');
if(email)set(email,em); if(pass)set(pass,pw);
}""",["USER_ALIAS@gmail.com","Sb#07d217680f1"])
time.sleep(1)
# ensure Password tab selected (not Verification Code)
pg.evaluate("""()=>{const e=Array.from(document.querySelectorAll('*')).find(e=>e.children.length===0&&/^password$/i.test((e.innerText||'').trim()));if(e)e.click();}""")
time.sleep(1)
print("fields:",pg.evaluate("""()=>Array.from(document.querySelectorAll('input')).map(i=>({t:i.type,v:i.value?i.value.slice(0,25):''}))"""))
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/^sign in$/i.test((b.innerText||'').trim())&&!b.disabled);if(b)b.click();}""")
time.sleep(12)
print("URL:",pg.url)
body=pg.inner_text("body")
print(body[:800])
for l in body.split("\n"):
    if any(k in l.lower() for k in ["error","invalid","incorrect","not exist","wrong","dashboard","balance"]): print("LINE:",l.strip()[:140])
pw.stop()
