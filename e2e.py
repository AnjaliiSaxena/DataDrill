from menuhelp import tab
from playwright.sync_api import sync_playwright
import re,os,json,subprocess,uuid,threading,functools,http.server,shutil
PG='/usr/lib/postgresql/16/bin';D='/tmp/pgtest'
def sh(c): return subprocess.run(['su','postgres','-c',c],capture_output=True,text=True)
shutil.rmtree(D,ignore_errors=True);os.makedirs(D);shutil.copy('supabase/supabase-setup.sql',D);shutil.copy('supabase/supabase-streak.sql',D);subprocess.run(['chown','-R','postgres',D])
open(D+'/boot.sql','w').write(open('supabase/test.sql').read().split('insert into auth.users')[0].replace('id uuid primary key);','id uuid primary key, created_at timestamptz not null default now());')+'\\i supabase-streak.sql\n');os.chmod(D+'/boot.sql',0o644)
sh(f"{PG}/initdb -D {D}/data && {PG}/pg_ctl -D {D}/data -o '-k {D} -p 5499 -c listen_addresses=' -l {D}/log start")
r=sh(f"cd {D} && psql -h {D} -p 5499 -q -v ON_ERROR_STOP=1 -f boot.sql postgres");assert r.returncode==0,r.stderr
def psql(sql):
    r=subprocess.run(['su','postgres','-c',f'psql -h {D} -p 5499 -qtA -v ON_ERROR_STOP=1 postgres'],input=sql,capture_output=True,text=True)
    if r.returncode: raise Exception(re.search(r'ERROR:\s+(.*)',r.stderr).group(1))
    return r.stdout.strip()
q=lambda v:"'"+str(v).replace("'","''")+"'"
def as_user(uid,sql): return psql(f"set role authenticated; set test.uid={q(uid)};\n"+sql)
users={}
def pyAuth(op,email,pw):
    if op=='signup':
        users[email]=(pw,str(uuid.uuid4()));psql(f"insert into auth.users values ({q(users[email][1])});")
    if email not in users or users[email][0]!=pw: return {'error':'Invalid login credentials'}
    return {'user':{'id':users[email][1],'email':email}}
def pyRpc(uid,name,a):
    r=_rpc(uid,name,a)
    if 'error' in r: print('   rpc',name,r)
    return r
def _rpc(uid,name,a):
    try:
        args=','.join(f"{k} => {q(str(v).lower() if isinstance(v,bool) else v)}" for k,v in a.items())
        if name=='record_activity': as_user(uid,f'select record_activity({args});');return {'data':None}
        if name=='my_activity': return {'data':json.loads(as_user(uid,'select my_activity();'))}
        if name=='room_start': return {'data':as_user(uid,f'select room_start({args});')}
        if name=='today_ist': return {'data':as_user(uid,'select today_ist();')}
        if name=='submit_score': as_user(uid,f'select submit_score({args});');return {'data':None}
        return {'data':json.loads(as_user(uid,f"select coalesce(json_agg(t),'[]') from {name}({args}) t;").replace('\n',''))}
    except Exception as e: return {'error':str(e)}
def pyUpsert(uid,row):
    try: as_user(uid,f"insert into profiles values ({q(row['id'])},{q(row['name'])},{int(row['avatar'])}) on conflict(id) do update set name=excluded.name, avatar=excluded.avatar;");return {'data':None}
    except Exception as e: return {'error':str(e)}
def pyProfile(uid,v):
    s=as_user(uid,f"select row_to_json(p) from profiles p where id={q(v)};");return {'data':json.loads(s) if s else None}
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(H,directory='dist/site'));threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:8765/index.html'
files={'sql-asm.js':'node_modules/sql.js/dist/sql-asm.js','skulpt.min.js':'node_modules/skulpt/dist/skulpt.min.js','skulpt-stdlib.js':'node_modules/skulpt/dist/skulpt-stdlib.js','xlsx.full.min.js':'node_modules/xlsx/dist/xlsx.full.min.js','supabase.js':'mock.js'}
errs=[]
try:
  with sync_playwright() as p:
    b=p.chromium.launch()
    def person(url=URL,configured=True,real=False,w=1200):
        ctx=b.new_context(viewport={'width':w,'height':900});pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        def route(rt):
            n=rt.request.url.split('/')[-1]
            if real and n=='supabase.js': rt.fulfill(path='node_modules/@supabase/supabase-js/dist/umd/supabase.js',content_type='text/javascript')
            elif n in files: rt.fulfill(path=files[n],content_type='text/javascript')
            else: rt.abort()
        pg.route(re.compile('^https://'),route)
        if configured: pg.route(re.compile('config\\.js'),lambda rt:rt.fulfill(body="window.DATADRILL_CONFIG={supabaseUrl:'https://x.supabase.co',supabaseKey:'sb_publishable_test'}",content_type='text/javascript'))
        for f in (pyAuth,pyRpc,pyUpsert,pyProfile): pg.expose_function(f.__name__,f)
        pg.goto(url);pg.wait_for_timeout(1500);return pg
    title=lambda pg:pg.inner_text('#gate h1')
    def signup(pg,email,pw2=None):
        if title(pg)!='Create your account': pg.click('.seg button:has-text("Sign up")')
        pg.fill('#email',email);pg.fill('#password','secret123');pg.fill('#password2',pw2 or 'secret123');pg.click('form .primary');pg.wait_for_timeout(1200)
    def profile(pg,name,av):
        pg.fill('#pname',name);pg.locator('.avatars button').nth(av).click();pg.click('form .primary');pg.wait_for_timeout(1500)
    a=person();print('start:',title(a));a.screenshot(path='s_login.png')
    signup(a,'asha@test.com','different1');print('mismatch:',a.inner_text('.formmsg'))
    signup(a,'asha@test.com');print(title(a),'| avatars',a.locator('.avatars button').count(),'|',a.locator('legend').all_inner_texts())
    a.click('form .primary');a.wait_for_timeout(200);print('no name:',a.inner_text('.formmsg'))
    a.locator('.avatars button').nth(10).click();a.screenshot(path='s_profile.png',full_page=True);profile(a,'Asha <b>',10);print(title(a));a.screenshot(path='s_mode.png')
    a.click('.choice:has-text("Individual")');a.wait_for_timeout(500);print('individual visible',a.is_visible('#menuBtn'),'room panel',a.is_visible('#roomPanel'),'day enabled',a.is_enabled('#day'))
    a.fill('#code',"SELECT * FROM orders WHERE status='Delivered'");a.click('#checkBtn');print(a.inner_text('#total'))
    a.click('#userbar button:has-text("Change mode")');a.click('.choice:has-text("Group")');a.wait_for_timeout(800);a.click('.choice:has-text("Create room")');a.fill('#roomName','Study squad');a.click('form .primary');a.wait_for_timeout(1500)
    code=a.inner_text('.bigcode');print(title(a),code,a.inner_text('.url'));a.screenshot(path='s_share.png')
    a.click('text=Enter room');a.wait_for_timeout(2500);print('room score starts separately:',a.inner_text('#total'),'| day locked',a.is_disabled('#day'),'| reset hidden',a.locator('text=Reset this dataset').count()==0)
    # friend B: invite link -> sign up -> straight into room
    f=person(URL+'?room='+code);print('B:',title(f),'|',f.inner_text('#gate .level'));signup(f,'ravi@test.com');profile(f,'Ravi',2);f.wait_for_timeout(2000);print('B in room:',f.inner_text('#roomPanel h2'))
    # friend C: join by ID
    c=person();signup(c,'meera@test.com');profile(c,'Meera',14);c.click('.choice:has-text("Group")');c.wait_for_timeout(600);c.click('.choice:has-text("Join room")');c.fill('#roomCode','WRONG000');c.click('form .primary');c.wait_for_timeout(1000);print('bad id:',c.inner_text('.formmsg'));c.fill('#roomCode',code.lower());c.click('form .primary');c.wait_for_timeout(2500);print('C in room:',c.inner_text('#roomPanel h2'))
    f.click('#solBtn');f.click('#solBtn');f.wait_for_timeout(1500);print('B panel:',f.inner_text('#roomPanel'),'| errs',errs)
    f.click('#roomPanel button:has-text("Refresh")');f.wait_for_timeout(1200);print('B before finishing:\n',f.inner_text('.board'))
    # A finishes all 40 through the screen
    day=psql('select today_ist();')
    for t,k in enumerate(['sql','python','dax','excel']):
        tab(a,t)
        for i in range(10):
            a.locator('#qnav button').nth(i).click();idx=a.evaluate("+document.getElementById('day').value");sol=a.evaluate(f'DATASETS[{idx}].questions.{k}[{i}].solution')
            if k=='excel': a.fill('#fx',sol)
            else: a.fill('#code',sol if not(k=='sql' and i==0) else 'SELECT 1')
            a.click('#checkBtn')
    a.wait_for_timeout(5000);a.click('#roomPanel button:has-text("Refresh")');a.wait_for_timeout(1500);print('A after finishing:\n',a.inner_text('.board'));a.screenshot(path='s_room.png')
    a.set_viewport_size({'width':1200,'height':900});a.click('#streakBtn');print('A streak:',a.inner_text('#streakBtn').replace('\n',' '),'|',a.inner_text('#calendar .today'),'|',a.locator('#calendar .warn').count(),'warnings');a.screenshot(path='streak_account.png');a.keyboard.press('Escape')
    a2=person();a2.fill('#email','asha@test.com');a2.fill('#password','secret123');a2.click('form .primary');a2.wait_for_timeout(1500);a2.click('.choice:has-text("Individual")');a2.wait_for_timeout(1500);print('A on second device:',a2.inner_text('#streakBtn').replace('\n',' '))
    f.wait_for_timeout(300);print('B streak (only opened a solution):',f.inner_text('#streakBtn').replace('\n',' '))
    # Day 1 follows each account's signup date; a room has its own shared day count.
    def info(pg):
        pg.wait_for_timeout(1500);ds=pg.evaluate("document.getElementById('day').selectedOptions[0].textContent")
        pg.click('#menuBtn');s=pg.locator('#tabs button small').all_inner_texts();pg.keyboard.press('Escape');return pg.inner_text('#streakBtn').replace('\n',' '),ds,s[6],s[7]
    def login(email,mode,room=False):
        pg=person();pg.fill('#email',email);pg.fill('#password','secret123');pg.click('form .primary');pg.wait_for_timeout(1500);pg.click(f'.choice:has-text("{mode}")')
        if room: pg.wait_for_timeout(800);pg.click('.rooms button');pg.wait_for_timeout(1500)
        return pg
    psql(f"update auth.users set created_at=now()-interval '4 days' where id={q(users['asha@test.com'][1])}; update auth.users set created_at=now()-interval '11 days' where id={q(users['meera@test.com'][1])};")
    for who,n in [('asha@test.com',5),('meera@test.com',12),('ravi@test.com',1)]:
        x=info(login(who,'Individual'));print(who,'individual:',x);assert f'Day {n} ' in x[0] and x[1].startswith(f'#{n} ') and x[2].startswith(f'Day {n}:') and x[3].startswith(f'Day {n}:'),x
    psql("update rooms set created_at=now()-interval '2 days';")
    for who,n in [('asha@test.com',5),('meera@test.com',12)]:
        g=login(who,'Group',True);x=info(g);print(who,'room:',x,'|',g.inner_text('#userbar .muted'),'| date min',g.get_attribute('#boardDay','min'))
        assert x[1].startswith('#3 ') and 'Room day 3' in g.inner_text('#userbar') and f'Day {n} ' in x[0] and x[2].startswith(f'Day {n}:'),x
    outsider=psql(f"select count(*) from rooms;")
    try: as_user(str(uuid.uuid4()),f"select room_start({q(code)});");print('FAIL outsider read room start')
    except Exception as e: print('outsider blocked:',e)
    psql("update rooms set created_at=now();")
    # reload keeps session and server scores, even with browser progress cleared
    f.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('datadrill-v1')).forEach(k=>localStorage.removeItem(k))");f.goto(URL);f.wait_for_timeout(1500);print('B reload:',title(f));f.click('.choice:has-text("Group")');f.wait_for_timeout(800);f.click('.rooms button');f.wait_for_timeout(2500);print('B restored q1 locked',f.is_disabled('#checkBtn'),f.inner_text('#feedback strong'))
    f.click('#userbar button:has-text("Log out")');f.wait_for_timeout(800);print(title(f));f.fill('#email','ravi@test.com');f.fill('#password','nope');f.click('form .primary');f.wait_for_timeout(800);print('bad pw:',f.inner_text('.formmsg'))
    for pg in [a]:
        pg.set_viewport_size({'width':390,'height':800});pg.wait_for_timeout(300);print('room overflow',pg.evaluate('document.documentElement.scrollWidth-innerWidth'))
    n=person(configured=False,w=390);print('unconfigured:',title(n));n.click('text=Preview without an account');print(title(n),'overflow',n.evaluate('document.documentElement.scrollWidth-innerWidth'),'password fields',n.locator('input[type=password]').count());profile(n,'Test',0);n.click('.choice:has-text("Group")');print('preview rooms disabled',n.locator('.choice:disabled').count())
    rl=person(real=True);print('with real login library:',title(rl))
    print('errors',errs)
finally:
    srv.shutdown();sh(f"{PG}/pg_ctl -D {D}/data stop")
