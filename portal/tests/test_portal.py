#!/usr/bin/env python3
"""Actual PHP HTTP security regressions with disposable credentials and storage."""
from pathlib import Path
import os,sys,tempfile,shutil,subprocess,socket,time,re,secrets
from urllib.request import build_opener, HTTPRedirectHandler, HTTPCookieProcessor, Request, ProxyHandler
from urllib.error import HTTPError
from urllib.parse import urlencode
from http.cookiejar import CookieJar
ROOT=Path(__file__).resolve().parents[2]
PHP=os.environ.get('PHP_CLI') or shutil.which('php')
if not PHP:
 raise SystemExit('PHP CLI unavailable; runtime tests cannot run.')
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
def browser():
 jar=CookieJar()
 return build_opener(ProxyHandler({}),NoRedirect(),HTTPCookieProcessor(jar)),jar
checks=0
def check(condition,label):
 global checks
 assert condition,label
 checks+=1;print('PASS',label)
def get_csrf(text):
 m=re.search(r'name="csrf" value="([0-9a-f]{64})"',text)
 assert m,'csrf token absent'
 return m.group(1)
def http(opener, path, data=None, headers=None):
 payload=urlencode(data).encode() if data is not None else None
 req=Request(base+path,data=payload,headers=headers or {})
 try:r=opener.open(req,timeout=7)
 except HTTPError as e:r=e
 with r:
  return r.status,r.read().decode('utf-8','replace'),r.headers
def php(*args,stdin=None):
 result=subprocess.run([PHP,'-n',*map(str,args)],input=stdin,text=True,capture_output=True)
 if result.returncode:raise RuntimeError('PHP command failed: '+result.stderr[:500])
 return result.stdout
for f in (ROOT/'portal').rglob('*.php'):php('-l',f)
print('PASS PHP syntax')
with tempfile.TemporaryDirectory(prefix='qv-portal-test-') as temp:
 temp=Path(temp);stage=temp/'stage'
 subprocess.run([sys.executable,str(ROOT/'scripts/build_portal_preview.py'),str(stage)],check=True)
 account=stage/'qovanta-private/bin/account.php'
 a='admin-'+secrets.token_hex(6);c='client-'+secrets.token_hex(6);pw=secrets.token_urlsafe(24);pw2=secrets.token_urlsafe(24)
 php(account,'init');check(not (stage/'qovanta-private/storage/users.json').exists(),'initialization creates no default accounts');php(account,'add','admin',a,stdin=pw+'\n'+pw+'\n');php(account,'add','client',c,stdin=pw2+'\n'+pw2+'\n')
 config=stage/'qovanta-private/config.php';users=stage/'qovanta-private/storage/users.json'
 check(config.exists() and users.exists(),'private config and stored hashes created')
 check(pw not in users.read_text() and pw2 not in users.read_text(),'plaintext passwords absent from storage')
 check(not (stage/'public_html/config.php').exists(),'configuration outside document root')
 with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 base=f'http://127.0.0.1:{port}'
 env=os.environ.copy();env['QOVANTA_ALLOW_HTTP_LOCAL']='1';env['QOVANTA_PRIVATE_DIR']=str(stage/'qovanta-private')
 log=temp/'server.log'
 with log.open('w') as l:
  server=subprocess.Popen([PHP,'-n','-S',f'127.0.0.1:{port}','-t',str(stage/'public_html')],stdout=l,stderr=l,env=env)
  try:
   for _ in range(50):
    try:
     with socket.create_connection(('127.0.0.1',port),timeout=.1):break
    except OSError:time.sleep(.10)
   portal='/portal/index.php?route='
   anon,aj=browser();client,cj=browser();admin,dj=browser()
   status,body,h=http(anon,'/index.html');check(status==200 and 'Client Login' in body and 'Admin Login' in body,'anonymous public home and login links')
   check(http(anon,'/portfolio/index.html')[0]==200,'anonymous public portfolio')
   st,body,h=http(anon,'/contact/send.php');check(st==503 and 'disabled' in body,'preview contact email explicitly disabled')
   check(http(anon,portal+'admin')[0]==303,'anonymous admin denied')
   check(http(anon,portal+'client')[0]==303,'anonymous client denied')
   check(http(anon,portal+'crm')[0]==303,'anonymous CRM denied')
   check(http(anon,portal+'unknown')[0]==404,'unknown route denied')
   private_status,private_body,_=http(anon,'/qovanta-private/config.php');check(private_status in (403,404) or ('rate_key' not in private_body and 'dummy_hash' not in private_body and 'Qovanta' in private_body),'private config cannot be accessed via HTTP (development server may return public index fallback)')
   check(http(anon,portal+'login&role=not-a-role')[0]==404,'invalid login role rejected')
   fixation,_=browser();st,_,h=http(fixation,portal+'login&role=client',headers={'Cookie':'QOVANTA_PORTAL=unknownattackerchosenid123456789'});check(st==200 and 'unknownattackerchosenid123456789' not in h.get('Set-Cookie',''),'strict sessions reject attacker-chosen ID')
   st,body,h=http(client,portal+'login&role=client')
   check(st==200 and 'Client Login' in body,'client login form')
   ck=h.get('Set-Cookie','');check('HttpOnly' in ck and 'SameSite=Lax' in ck and 'path=/portal/' in ck.lower(),'cookie attributes on loopback (Secure intentionally local-only exception)')
   check(h.get('Cache-Control')=='no-store, private' and 'frame-ancestors' in h.get('Content-Security-Policy',''),'private no-cache and CSP')
   csrf=get_csrf(body);old=next(iter(cj)).value
   check(http(client,portal+'login&role=client',{'username':c,'password':pw2,'csrf':'wrong'})[0]==403,'login CSRF enforced')
   st,body,h=http(client,portal+'login&role=admin',{'username':c,'password':pw2,'csrf':csrf})
   check(st==401 and 'Unable to sign in' in body,'client credential denied at admin login')
   st,body,h=http(client,portal+'login&role=client',{'username':c,'password':pw2,'csrf':get_csrf(body)})
   check(st==303 and 'route=client' in h.get('Location',''),'valid client login')
   check(next(iter(cj)).value!=old,'session ID rotated at login')
   st,body,h=http(client,portal+'client')
   check(st==200 and 'Your project dashboard' in body and 'CRM &amp; outreach queue' not in body,'client-only dashboard')
   cc=get_csrf(body)
   check(http(client,portal+'admin')[0]==403,'client denied direct admin GET')
   check(http(client,portal+'crm&role=client',{'csrf':cc,'action':'lead','name':'fake','note':'fake'})[0]==403,'client denied admin POST even with CSRF and forged role')
   st,body,h=http(admin,portal+'login&role=admin')
   st,body,h=http(admin,portal+'login&role=admin',{'username':a,'password':pw,'csrf':get_csrf(body)})
   check(st==303 and 'route=admin' in h.get('Location',''),'valid admin login')
   st,body,h=http(admin,portal+'admin')
   check(st==200 and 'SiteAudit' in body and 'Not connected' in body,'admin dashboard with disconnected modules')
   check(http(admin,portal+'client')[0]==403,'admin denied direct client route')
   ac=get_csrf(body)
   check(http(admin,portal+'crm',{'action':'draft','name':'x','note':'x','csrf':'wrong'})[0]==403,'admin write requires CSRF')
   check(http(admin,portal+'crm',{'action':'lead','name':'<script>alert(1)</script>','note':'fictional note','csrf':ac})[0]==303,'admin saves fictional lead privately')
   check(http(admin,portal+'crm',{'action':'draft','name':'fictional company','note':'Draft only. Never sent.','csrf':ac})[0]==303,'admin saves local draft only')
   st,body,h=http(admin,portal+'crm')
   check(st==200 and '&lt;script&gt;alert(1)&lt;/script&gt;' in body and '<script>alert(1)</script>' not in body,'stored input safely escaped')
   check('Draft only. Never sent.' in body and (stage/'qovanta-private/storage/crm.json').exists(),'private draft persisted')
   check('Draft only. Never sent.' not in http(client,portal+'client')[1],'client cannot see admin draft')
   # Set the disposable server's session timestamp to simulate idle expiry, without waiting 30 minutes.
   session_file=stage/'qovanta-private/storage/sessions'/('sess_'+next(iter(cj)).value)
   before=session_file.read_text();after=re.sub(r'seen\|i:\d+;',f'seen|i:{int(time.time())-1801};',before);assert before!=after
   session_file.write_text(after);check(http(client,portal+'client')[0]==303,'idle-expired session denied')
   st,body,h=http(client,portal+'login&role=client');st,body,h=http(client,portal+'login&role=client',{'username':c,'password':pw2,'csrf':get_csrf(body)});check(st==303,'client can sign back in after expiry')
   st,body,h=http(client,portal+'client');cc=get_csrf(body)
   check(http(client,portal+'logout')[0]==405,'GET logout refused')
   check(http(client,portal+'logout',{'csrf':'wrong'})[0]==403,'logout CSRF enforced')
   check(http(client,portal+'logout',{'csrf':cc})[0]==303,'valid logout')
   check(http(client,portal+'client')[0]==303,'logged-out session cannot access client')
   php(account,'disable',a)
   check(http(admin,portal+'admin')[0]==303,'disabled account denied without waiting for session expiry')
   # Four successful/failed attempts have used the source-IP bucket. Drive it to the limit.
   for _ in range(1):
    st,body,h=http(anon,portal+'login&role=admin');st,body,h=http(anon,portal+'login&role=admin',{'username':'unknown-user','password':'incorrect-pass-test','csrf':get_csrf(body)})
    check(st==401,'invalid account generic denial')
   st,body,h=http(anon,portal+'login&role=admin');st,body,h=http(anon,portal+'login&role=admin',{'username':'unknown-user','password':'incorrect-pass-test','csrf':get_csrf(body)})
   check(st==429 and h.get('Retry-After') is not None,'throttling enforces limit')
   check('Fatal error' not in log.read_text() and 'Warning:' not in log.read_text(),'PHP request log free of runtime warnings/fatals')
  finally:
   server.terminate();server.wait(timeout=10)
print(f'PASS: {checks} actual HTTP/security checks; disposable credentials and storage removed.')
