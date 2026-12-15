import time, json
from playwright.sync_api import sync_playwright
pw = sync_playwright().start()
browser = pw.chromium.connect_over_cdp("http://127.0.0.1:9333")
ctx = browser.contexts[0]
page = ctx.pages[0]
page.goto("https://www.tokenrouter.com/login", wait_until="domcontentloaded", timeout=60000)
time.sleep(4)
print("URL:",page.url)
# click Sign Up
page.evaluate("""()=>{const e=Array.from(document.querySelectorAll('*')).find(e=>e.children.length===0&&/^sign up$/i.test((e.innerText||'').trim()));if(e)e.click();}""")
time.sleep(3)
print("INPUTS:",page.evaluate("""()=>Array.from(document.querySelectorAll('input')).map(i=>({t:i.type,n:i.name,ph:i.placeholder}))"""))
print("BTNS:",page.evaluate("""()=>Array.from(document.querySelectorAll('button')).map(b=>(b.innerText||'').trim().slice(0,40)).filter(Boolean)"""))
print("BODY:",page.inner_text("body")[:900])
pw.stop()
