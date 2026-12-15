import time, re, imaplib, email, sys
from email.header import decode_header, make_header
from playwright.sync_api import sync_playwright
import importlib.util
spec=importlib.util.spec_from_file_location("gm", r"C:/Users/Administrator/tmp/obvious/gmail_mail.py")
gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
PASSWORD="Sb#k9x2mq7vz41"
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
before={'06235609','03215801','26800575','17212297','98499264','70536207','70749193','79049271'}
new=None
for i in range(30):
    diff=[c for c in codes() if c not in before]
    if diff: new=diff[0]; break
    time.sleep(5)
print("CODE:",new)
if not new: sys.exit(2)
pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp("http://127.0.0.1:9334")
pg=b.contexts[0].pages[0]
setv=lambda n,v: pg.evaluate("""([n,v])=>{const el=document.querySelector(`input[name="${n}"]`);if(!el)return false;const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));return true}""",[n,v])
print("code set:",setv("signup_verification_code",new))
print("pass set:",setv("signup_password",PASSWORD))
pg.evaluate("""()=>{document.querySelectorAll('[role=checkbox],button[aria-checked]').forEach(c=>{for(let i=0;i<3&&c.getAttribute('aria-checked')!=='true';i++)c.click()});}""")
time.sleep(1)
print("fields:",pg.evaluate("""()=>Array.from(document.querySelectorAll('input')).map(i=>({n:i.name,v:i.value?i.value.slice(0,22):''}))"""))
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/^sign up$/i.test((b.innerText||'').trim())&&!b.disabled);if(b)b.click();}""")
print("submitted")
for i in range(15):
    time.sleep(4)
    u=pg.url; body=pg.inner_text("body")
    if "login" not in u or "ashboard" in body or "alance" in body:
        print("URL:",u); print(body[:700]); break
    if i%3==0: print(i,u,body[:150].replace("\n"," | "))
print("FINAL:",pg.url)
open(r"C:/Users/Administrator/tmp/tokenrouter/bank/acct_b_aradok609.txt","w").write(f"USER_ALIAS@gmail.com\t{PASSWORD}\tcode={new}\n")
pw.stop()
