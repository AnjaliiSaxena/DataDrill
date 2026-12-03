from playwright.sync_api import sync_playwright
import re,os
from menuhelp import tab
exec(open('learn.py').read().split('with sync_playwright')[0])
with sync_playwright() as p:
    b=p.chromium.launch();errs=[]
    def page(w=1200,h=900,**k):
        ctx=b.new_context(viewport={'width':w,'height':h},**k);pg=ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.route(re.compile('^https://'),route);return pg
    pg=page()
    def at(d):
        pg.clock.set_fixed_time(f'{d}T10:00:00');pg.goto('file://'+os.path.abspath('preview.html'));pg.wait_for_timeout(1500)
    def state():
        day=pg.inner_text('#streakBtn').replace('\n',' ');ds=pg.evaluate("document.getElementById('day').selectedOptions[0].textContent")
        pg.click('#menuBtn');s=pg.locator('#tabs button small').all_inner_texts();pg.keyboard.press('Escape');return day,ds,s[6],s[7]
    # a first visit on any date is Day 1, and every section agrees
    for d,exp in [('2027-03-15',1),('2027-03-16',2),('2027-03-24',10),('2027-06-22',100),('2027-06-23',101)]:
        at(d);day,ds,dom,tech=state();idx=(exp-1)%100
        print(d,'|',day,'|',ds,'|',dom,'|',tech)
        assert f'Day {exp} ' in day and ds.startswith(f'#{idx+1} ') and f'Day {exp}' in ds and dom.startswith(f'Day {exp}:') and tech.startswith(f'Day {exp}:'),(d,day,ds,dom,tech)
    # all 100 topics in both lesson sections
    for t in (6,7):
        tab(pg,t);n=pg.locator('#lessonPick option').count();counts=set()
        for i in range(n):
            pg.select_option('#lessonPick',str(i));c=pg.locator('#analysis article').count();assert 5<=c<=10;counts.add(c)
        print('section',t,'topics',n,'concept counts',sorted(counts));assert n==100
    # statistics and ML follow the dataset of the day
    for t in (4,5):
        tab(pg,t);print(pg.inner_text('#menuNow'),'cards',pg.locator('#analysis article').count(),'dataset',pg.inner_text('#dsName'))
    # menu behaviour
    tab(pg,0);ex=lambda:pg.get_attribute('#menuBtn','aria-expanded')
    assert pg.is_hidden('#tabs') and ex()=='false'
    pg.click('#menuBtn');assert pg.is_visible('#tabs') and ex()=='true';print('menu items',pg.locator('#tabs button').count(),'headings',pg.locator('.menuhead').all_inner_texts())
    box=pg.locator('#menuBtn').bounding_box();sb=pg.locator('#streakBtn').bounding_box();print('menu x',round(box['x']),'calendar button x',round(sb['x']))
    pg.screenshot(path='menu.png')
    pg.mouse.click(900,600);assert pg.is_hidden('#tabs');print('closes on outside click')
    pg.click('#menuBtn');pg.keyboard.press('Escape');assert pg.is_hidden('#tabs') and pg.evaluate('document.activeElement.id')=='menuBtn';print('closes on Escape, focus returns')
    pg.focus('#menuBtn');pg.keyboard.press('Enter');pg.keyboard.press('Tab');pg.keyboard.press('Enter');print('keyboard choose ->',pg.inner_text('#menuNow'),pg.is_hidden('#tabs'))
    pg.click('#menuBtn');pg.click('#streakBtn');assert pg.is_hidden('#tabs') and pg.is_visible('#calendar');pg.click('#menuBtn');assert pg.is_hidden('#calendar') and pg.is_visible('#tabs');print('menu and calendar never both open');pg.keyboard.press('Escape')
    tab(pg,0);pg.evaluate('scrollTo(0,500)');print('menu stays on screen after scroll, y=',round(pg.locator('#menuBtn').bounding_box()['y']))
    # phone
    for w,h in [(390,800),(320,640)]:
        m=page(w,h,is_mobile=True,has_touch=True);m.goto('file://'+os.path.abspath('preview.html'));m.wait_for_timeout(1500)
        over=[]
        for t in range(8):
            tab(m,t);over.append(m.evaluate('document.documentElement.scrollWidth-document.documentElement.clientWidth'))
        tab(m,0);m.click('#menuBtn');bx=m.locator('#tabs').bounding_box();print(w,'overflow',over,'menu',round(bx['x']),round(bx['x']+bx['width']),'bottom',round(bx['y']+bx['height']))
        assert max(over)<=0 and bx['x']+bx['width']<=w and bx['y']+bx['height']<=h
        if w==390:m.screenshot(path='menu_phone.png')
    print('errors',errs);assert not errs
    print('DAYS AND MENU OK')
