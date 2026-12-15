# TokenRouter mass farm on trusted Chrome :9333
# Per account: signup -> code -> register -> login session -> create API key -> save -> logout
import time, re, imaplib, email, sys, json, secrets, os
from email.header import decode_header, make_header
from playwright.sync_api import sync_playwright
import importlib.util
spec=importlib.util.spec_from_file_location("gm", r"C:/Users/Administrator/tmp/obvious/gmail_mail.py")
gm=importlib.util.module_from_spec(spec); spec.loader.exec_module(gm)
GUSER=gm.USER; GPW=gm.PW if hasattr(gm,'PW') else gm.PASSWORD
BANK=r"C:/Users/Administrator/tmp/tokenrouter/bank"
DONE_FILE=os.path.join(BANK,"done.txt")
KEYS_FILE=os.path.join(BANK,"keys.txt")
os.makedirs(BANK,exist_ok=True)

def hdr(m,k):
    try: return str(make_header(decode_header(m.get(k,""))))
    except: return m.get(k,"")
def codes():
    try:
        im=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=30)
        im.login(GUSER,GPW); im.select("INBOX")
        st,d=im.search(None,'(FROM "tokenrouter")'); ids=d[0].split(); out=[]
        for mid in ids[-15:]:
            st,dd=im.fetch(mid,"(RFC822)")
            msg=email.message_from_bytes(dd[0][1])
            mt=re.search(r"(\d{6,8})",hdr(msg,"Subject"))
            if mt:
                to=hdr(msg,"To")
                out.append((mt.group(1),to))
        im.logout(); return out
    except Exception as e:
        print("imap",e,flush=True); return []

def variants(base="baradok609", count=4000):
    # dot variants of local part — deterministic-ish but huge space
    chars=list(base)
    vs=[]
    import random
    random.seed(int(time.time())//86400)  # new set each day
    seen=set()
    while len(vs)<count:
        pts=sorted(random.sample(range(1,len(chars)),random.randint(1,4)))
        s="".join(c+("." if i in pts else "") for i,c in enumerate(chars))
        if s not in seen: seen.add(s); vs.append(s)
    return [v+"@gmail.com" for v in vs]

def done_emails():
    if not os.path.exists(DONE_FILE): return set()
    return set(l.strip() for l in open(DONE_FILE) if l.strip())

def mark_done(email,pw_,note=""):
    with open(DONE_FILE,"a") as f: f.write(f"{email}\t{pw_}\t{note}\n")

def save_key(email,pw_,key,name,id_):
    with open(KEYS_FILE,"a") as f: f.write(f"{email}\t{pw_}\t{key}\t{name}\tid={id_}\n")

def setv(pg,n,v):
    return pg.evaluate("""([n,v])=>{const el=document.querySelector(`input[name="${n}"]`);if(!el)return false;const s=Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set;s.call(el,v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));el.dispatchEvent(new Event('blur',{bubbles:true}));return true}""",[n,v])

def click_text(pg,txt):
    return pg.evaluate("""(t)=>{const bs=Array.from(document.querySelectorAll('button'));const b=bs.find(b=>(b.innerText||'').trim()===t&&!b.disabled);if(b){b.click();return true}return false}""",txt)

def tick(pg):
    pg.evaluate("""()=>{document.querySelectorAll('[role=checkbox],button[aria-checked]').forEach(c=>{for(let i=0;i<3&&c.getAttribute('aria-checked')!=='true';i++)c.click()});}""")

def logout(pg):
    pg.evaluate("""()=>{['token','pbd_main_token','pbdUser','pbd_main_user','user','tokenRouterUserId'].forEach(k=>localStorage.removeItem(k));sessionStorage.clear();}""")
    pg.goto("https://www.tokenrouter.com/login",wait_until="domcontentloaded",timeout=60000)
    time.sleep(3)

def create_key(pg,name="farm"):
    res=pg.evaluate("""async(name)=>{
      const tok=localStorage.getItem('pbd_main_token')||localStorage.getItem('token');
      const uid=localStorage.getItem('tokenRouterUserId');
      const base='https://tokenrouter-backend-api.tokenrouter.com/backend-api';
      const H={'Authorization':'Bearer '+tok,'TokenRouter-User':uid,'Content-Type':'application/json'};
      const now=Math.floor(Date.now()/1000);
      const body={name,remain_quota:0,expired_time:now+30*24*3600,unlimited_quota:true,model_limits_enabled:false,model_limits:'',allow_ips:'',group:'',cross_group_retry:false};
      const r=await fetch(base+'/api/token/',{method:'POST',headers:H,credentials:'include',body:JSON.stringify(body)});
      return {s:r.status,b:(await r.text()).slice(0,1200)};
    }""",name)
    try:
        d=json.loads(res['b'])
        return d.get('data',{}).get('key'), d.get('data',{}).get('id')
    except: return None,None

def farm_one(pg,email,password,idx):
    print(f"\n===== [{idx}] {email} =====",flush=True)
    logout(pg)
    pg.goto("https://www.tokenrouter.com/login",wait_until="domcontentloaded",timeout=60000)
    time.sleep(3)
    # signup tab
    pg.evaluate("""()=>{const e=Array.from(document.querySelectorAll('*')).find(e=>e.children.length===0&&/^sign up$/i.test((e.innerText||'').trim()));if(e)e.click();}""")
    time.sleep(2)
    if not setv(pg,"signup_email",email): print("no email field"); return False
    tick(pg)
    before=set(c for c,_ in codes())
    click_text(pg,"Send Code")
    # wait for turnstile + send
    code=None
    for i in range(50):
        time.sleep(5)
        diff=[(c,t) for c,t in codes() if c not in before and email.split("@")[0].replace(".","") in t.replace(".","")]
        # gmail To shows original dots? check contains local part chars
        diff2=[(c,t) for c,t in codes() if c not in before]
        if diff2:
            # newest first? codes() returns in id order; take last
            code=diff2[-1][0]; print("CODE:",code,"to",diff2[-1][1][:40]); break
        body=pg.inner_text("body")
        if "security check" in body or "Verifying" in body:
            if i%4==0: print("  turnstile...",i,flush=True)
    if not code:
        print("NO CODE"); return False
    setv(pg,"signup_verification_code",code)
    setv(pg,"signup_password",password)
    tick(pg)
    time.sleep(1)
    click_text(pg,"Sign Up")
    # wait for register result: URL change or toast
    for i in range(15):
        time.sleep(3)
        body=pg.inner_text("body")
        u=pg.url
        if "Too many" in body or "not valid" in body or "error" in body.lower():
            print("ERR:",[l for l in body.split("\n") if re.search(r"too many|not valid|error|invalid|exist",l,re.I)][:3]); return False
        if "login" not in u or "Dashboard" in body or "Balance" in body:
            print("REGISTERED?",u); break
    # check logged in
    tok=pg.evaluate("""()=>localStorage.getItem('pbd_main_token')||localStorage.getItem('token')""")
    if not tok:
        print("no session token; body:",pg.inner_text("body")[:300]); return False
    print("session ok, creating key...")
    key,kid=create_key(pg,"farm"+str(idx))
    if not key:
        print("key fail"); return False
    save_key(email,password,key,"farm"+str(idx),kid)
    print("KEY:",key[:12]+"...")
    mark_done(email,password,"ok")
    return True

def main():
    start=int(sys.argv[1]) if len(sys.argv)>1 else 0
    count=int(sys.argv[2]) if len(sys.argv)>2 else 10
    vs=variants()
    done=done_emails()
    todo=[v for v in vs if v not in done][start:start+count]
    print("todo:",len(todo),todo[:3])
    pw=sync_playwright().start()
    b=pw.chromium.connect_over_cdp("http://127.0.0.1:9333")
    ctx=b.contexts[0]; pg=ctx.pages[0]
    ok=0
    for i,email in enumerate(todo):
        password="Sb#"+secrets.token_hex(5)+"1"
        try:
            if farm_one(pg,email,password,i): ok+=1
        except Exception as e:
            print("EXC:",e)
            mark_done(email,password,"exc:"+str(e)[:80])
        time.sleep(20)
    print(f"\nDONE ok={ok}/{len(todo)}")
    pw.stop()

if __name__ == "__main__":
    main()
