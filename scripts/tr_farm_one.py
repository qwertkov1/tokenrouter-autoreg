# Compact TokenRouter signup — one shot, fresh code, immediate submit
import time, re, imaplib, email, sys, secrets, json
from email.header import decode_header, make_header
from playwright.sync_api import sync_playwright
import importlib.util
spec=importlib.util.spec_from_file_location("gm", r"C:/Users/Administrator/tmp/obvious/gmail_mail.py")
gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
EMAIL=sys.argv[1]; PASSWORD=sys.argv[2]
CDP=sys.argv[3] if len(sys.argv)>3 else "http://127.0.0.1:9334"

def hdr(m,k):
    try: return str(make_header(decode_header(m.get(k,""))))
    except: return m.get(k,"")
def codes():
    try:
        im=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=30)
        im.login(gm.USER,gm.PW if hasattr(gm,'PW') else gm.PASSWORD); im.select("INBOX")
        st,d=im.search(None,'(FROM "tokenrouter")'); ids=d[0].split(); out=[]
        for mid in ids[-12:]:
            st,dd=im.fetch(mid,"(RFC822)")
            msg=email.message_from_bytes(dd[0][1])
            mt=re.search(r"(\d{6,8})",hdr(msg,"Subject"))
            if mt: out.append(mt.group(1))
        im.logout(); return out
    except Exception as e: print("imap",e); return []

pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp(CDP)
pg=b.contexts[0].pages[0]
pg.goto("https://www.tokenrouter.com/login",wait_until="domcontentloaded",timeout=60000)
time.sleep(4)
# signup tab
pg.evaluate("""()=>{const e=Array.from(document.querySelectorAll('*')).find(e=>e.children.length===0&&/^sign up$/i.test((e.innerText||'').trim()));if(e)e.click();}""")
time.sleep(2)
setv=lambda n,v: pg.evaluate("""([n,v])=>{const el=document.querySelector(`input[name="${n}"]`);if(!el)return false;const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));return true}""",[n,v])
print("email:",setv("signup_email",EMAIL))
# agreements
pg.evaluate("""()=>{document.querySelectorAll('[role=checkbox],button[aria-checked]').forEach(c=>{for(let i=0;i<3&&c.getAttribute('aria-checked')!=='true';i++)c.click()});}""")
before=set(codes())
# send code
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/send code/i.test(b.innerText));if(b)b.click();}""")
print("send clicked")
new=None
for i in range(40):
    diff=[c for c in codes() if c not in before]
    if diff: new=diff[0]; break
    time.sleep(5)
print("CODE:",new)
if not new: sys.exit(2)
# fill everything fast
setv("signup_verification_code",new)
setv("signup_password",PASSWORD)
pg.evaluate("""()=>{document.querySelectorAll('[role=checkbox],button[aria-checked]').forEach(c=>{for(let i=0;i<3&&c.getAttribute('aria-checked')!=='true';i++)c.click()});}""")
time.sleep(1)
print("ts:",pg.evaluate("""()=>{const i=document.querySelector('input[name="cf-turnstile-response"]');return i?i.value.length:0}"""))
# submit — wait for button enabled
for i in range(10):
    ok=pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/^sign up$/i.test((b.innerText||'').trim()));return b?!b.disabled:false}""")
    if ok: break
    time.sleep(2)
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/^sign up$/i.test((b.innerText||'').trim())&&!b.disabled);if(b)b.click();}""")
print("submitted, waiting")
for i in range(15):
    time.sleep(4)
    u=pg.url; body=pg.inner_text("body")
    if "login" not in u or "Dashboard" in body or "balance" in body.lower() or "register?aff" in u:
        print("URL:",u); print(body[:700]); break
    if i%3==0: print(i,body[:200].replace("\n"," | "))
print("FINAL:",pg.url)
open(r"C:/Users/Administrator/tmp/tokenrouter/bank/acct_"+EMAIL.split("@")[0].replace(".","_")+".txt","w").write(f"{EMAIL}\t{PASSWORD}\tcode={new}\n")
pw.stop()
