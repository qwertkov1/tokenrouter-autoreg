import time, re, imaplib, email, json
from email.header import decode_header, make_header
from playwright.sync_api import sync_playwright
import importlib.util
spec=importlib.util.spec_from_file_location("gm", r"C:/Users/Administrator/tmp/obvious/gmail_mail.py")
gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
def hdr(msg,k):
    try: return str(make_header(decode_header(msg.get(k,""))))
    except: return msg.get(k,"")
def codes():
    try:
        m=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=30)
        m.login(gm.USER,gm.PW if hasattr(gm,'PW') else gm.PASSWORD); m.select("INBOX")
        st,data=m.search(None,'(FROM "tokenrouter")')
        ids=data[0].split(); out=[]
        for mid in ids[-10:]:
            st,d=m.fetch(mid,"(RFC822)")
            msg=email.message_from_bytes(d[0][1])
            mt=re.search(r"(\d{6,8})",hdr(msg,"Subject"))
            if mt: out.append(mt.group(1))
        m.logout(); return out
    except Exception as e: print("imap",e); return []

pw=sync_playwright().start()
b=pw.chromium.connect_over_cdp("http://127.0.0.1:9334")
pg=b.contexts[0].pages[0]
before=set(codes()); print("before:",before)
# click Send Code
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/send code|resend/i.test(b.innerText));if(b)b.click();}""")
print("send clicked")
new=None
for i in range(30):
    now=codes()
    diff=[c for c in now if c not in before]
    if diff: new=diff[0]; print("NEW CODE:",new,"at",i); break
    time.sleep(5)
if not new:
    print("no new code"); pw.stop(); raise SystemExit(2)
# fill code + ensure password still there
pg.evaluate("""(c)=>{const el=document.querySelector('input[name="signup_verification_code"]');const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,c);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));}""",new)
time.sleep(1)
# check turnstile fresh
print("ts:",pg.evaluate("""()=>{const i=document.querySelector('input[name="cf-turnstile-response"]');return i?i.value.length:0}"""))
pg.evaluate("""()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>/^sign up$/i.test((b.innerText||'').trim())&&!b.disabled);if(b)b.click();}""")
time.sleep(12)
print("URL:",pg.url)
body=pg.inner_text("body")
print(body[:700])
open(r"C:/Users/Administrator/tmp/tokenrouter/bank/acct2.txt","w").write(f"USER_ALIAS@gmail.com\t{open(r'C:/Users/Administrator/tmp/tokenrouter/bank/acct2.txt').read().split(chr(9))[1] if __import__('os').path.exists(r'C:/Users/Administrator/tmp/tokenrouter/bank/acct2.txt') else ''}\tcode={new}\n")
pw.stop()
