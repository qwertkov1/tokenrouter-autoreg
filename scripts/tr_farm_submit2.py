import time
from playwright.sync_api import sync_playwright
CODE="79049271"
pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp("http://127.0.0.1:9334")
pg=b.contexts[0].pages[0]
# refill all fields fresh
pg.evaluate("""(c)=>{const set=(n,v)=>{const el=document.querySelector(`input[name="${n}"]`);if(!el)return;const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));};set('signup_verification_code',c);}""",CODE)
# ensure password present
print("fields:",pg.evaluate("""()=>Array.from(document.querySelectorAll('input')).map(i=>({n:i.name,v:i.value?i.value.slice(0,25):''}))"""))
# agreements
pg.evaluate("""()=>{document.querySelectorAll('[role=checkbox],button[aria-checked]').forEach(c=>{for(let i=0;i<3&&c.getAttribute('aria-checked')!=='true';i++)c.click()});}""")
time.sleep(1)
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/^sign up$/i.test((b.innerText||'').trim())&&!b.disabled);if(b)b.click();}""")
time.sleep(12)
print("URL:",pg.url)
body=pg.inner_text("body")
print(body[:800])
pw.stop()
