# Full login-with-verification flow via UI
import time, json, sys, re, imaplib, email
from email.header import decode_header, make_header
from playwright.sync_api import sync_playwright
import importlib.util
spec=importlib.util.spec_from_file_location("gm", r"C:/Users/Administrator/tmp/obvious/gmail_mail.py")
gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
USER=gm.USER; PW=gm.PW if hasattr(gm,'PW') else gm.PASSWORD
EMAIL="USER_ALIAS@gmail.com"; PASSWORD="Sb#94m6ytcsx01"

def hdr(msg,k):
    try: return str(make_header(decode_header(msg.get(k,""))))
    except: return msg.get(k,"")
def latest_code():
    try:
        m=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=30)
        m.login(USER,PW); m.select("INBOX")
        st,data=m.search(None,'(FROM "tokenrouter")')
        ids=data[0].split(); code=None
        for mid in reversed(ids[-8:]):
            st,d=m.fetch(mid,"(RFC822)")
            msg=email.message_from_bytes(d[0][1])
            mt=re.search(r"(\d{6,8})",hdr(msg,"Subject"))
            if mt: code=mt.group(1); break
        m.logout(); return code
    except Exception as e:
        print("imap",e); return None

pw = sync_playwright().start()
browser = pw.chromium.connect_over_cdp("http://127.0.0.1:9333")
ctx = browser.contexts[0]
page = ctx.pages[0]
page.goto("https://www.tokenrouter.com/login", wait_until="domcontentloaded", timeout=60000)
time.sleep(3)
page.fill("input[placeholder='Email']", EMAIL)
page.fill("input[placeholder='Password']", PASSWORD)
page.evaluate("""()=>{document.querySelectorAll('input').forEach(el=>{el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));});}""")
page.evaluate("""()=>{const cbs=Array.from(document.querySelectorAll('[role=checkbox],button[aria-checked]'));cbs.forEach(c=>{if(c.getAttribute('aria-checked')!=='true')c.click()});}""")
before=latest_code(); print("before:",before)
page.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/^sign in$/i.test(b.innerText.trim()));if(b)b.click();}""")
# wait for verification UI (send code button / code input)
for i in range(30):
    body=page.inner_text("body")
    if "verification" in body.lower() or "code" in body.lower() or "security check" in body.lower():
        print("STATE:",body[:400]); break
    time.sleep(2)
# if captcha modal present, wait for it to solve then click send
for i in range(60):
    st=page.evaluate("""()=>({tok:(document.querySelector('[name=cf-turnstile-response]')||{}).value||'',ifr:document.querySelectorAll('iframe').length,modal:!!document.querySelector('[class*=modal],[class*=Modal],[role=dialog]')})""")
    if i%5==0: print(i,st)
    # look for send code button enabled
    btn=page.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/send|resend|code/i.test(b.innerText)&&!b.disabled);return b?b.innerText.trim():null}""")
    if btn and 'sent' not in btn.lower():
        print("send btn:",btn)
        page.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/send|resend/i.test(b.innerText)&&!b.disabled);if(b)b.click();}""")
        break
    time.sleep(2)
time.sleep(5)
print("page:",page.inner_text("body")[:600])
# poll for new code
code=None
for i in range(40):
    c=latest_code()
    if c and c!=before: code=c; print("CODE:",c); break
    time.sleep(4)
if code:
    # find code input and submit
    print("inputs:",page.evaluate("""()=>Array.from(document.querySelectorAll('input')).map(i=>({name:i.name,type:i.type,ph:i.placeholder}))"""))
    page.evaluate(f"""()=>{{const ins=Array.from(document.querySelectorAll('input'));const c=ins.find(i=>/code|verif/i.test(i.name+i.placeholder))||ins.find(i=>i.type==='text'&&i.offsetParent);if(c){{const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(c,'{code}');c.dispatchEvent(new Event('input',{{bubbles:true}}));c.dispatchEvent(new Event('change',{{bubbles:true}}));}}}}""")
    time.sleep(1)
    page.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/sign in|verify|submit|continue/i.test(b.innerText)&&!b.disabled);if(b)b.click();}""")
    time.sleep(10)
    print("URL:",page.url)
    print(page.inner_text("body")[:600])
    page.screenshot(path=r"C:/Users/Administrator/tmp/tokenrouter/tr_in.png")
    ctx.storage_state(path=r"C:/Users/Administrator/tmp/tokenrouter/tr_auth.json")
pw.stop()
