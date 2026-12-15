import time, json
from playwright.sync_api import sync_playwright
pw = sync_playwright().start()
browser = pw.chromium.connect_over_cdp("http://127.0.0.1:9333")
ctx = browser.contexts[0]
page = ctx.pages[0]
# fill the REAL name field (placeholder 'Please enter a name')
page.evaluate("""()=>{const i=document.querySelector('input[placeholder="Please enter a name"]');if(i){const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(i,'k1');i.dispatchEvent(new Event('input',{bubbles:true}));i.dispatchEvent(new Event('change',{bubbles:true}));i.dispatchEvent(new Event('blur',{bubbles:true}));}}""")
time.sleep(1)
print("name val:",page.evaluate("""()=>document.querySelector('input[placeholder="Please enter a name"]').value"""))
# also ensure amount field if needed — check 'Please enter amount' value
print("amount:",page.evaluate("""()=>{const i=document.querySelector('input[placeholder="Please enter amount"]');return i?i.value:'none'}"""))
# submit
page.evaluate("""()=>{const f=document.querySelector('.tr-token-side-sheet-footer .side-sheet-footer-confirm');if(f)f.click();}""")
time.sleep(6)
print("modal:", "Create New Key" in page.inner_text("body"))
keys=page.evaluate("""()=>{const m=document.body.innerText.match(/sk-[A-Za-z0-9_-]{10,}/g);return m||[]}""")
print("KEYS:",keys)
print("sheet:",page.evaluate("""()=>{const s=document.querySelector('.tr-token-create-sheet');return s?s.innerText.slice(0,600):'closed'}"""))
pw.stop()
