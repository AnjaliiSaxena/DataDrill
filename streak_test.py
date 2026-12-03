from menuhelp import tab
from playwright.sync_api import sync_playwright
import re,os
exec(open('learn.py').read().split('with sync_playwright')[0])
sols=lambda pg,i:pg.evaluate(f"DATASETS[+document.getElementById('day').value].questions.sql[{i}].solution")
def answer(pg,i,wrong=False):
    tab(pg,0);pg.locator('#qnav button').nth(i).click();pg.fill('#code','SELECT 1' if wrong else sols(pg,i));pg.click('#checkBtn')
btn=lambda pg:pg.inner_text('#streakBtn').replace('\n',' ')
def cal(pg):
    pg.click('#streakBtn');t=pg.inner_text('#calendar .today');f=pg.inner_text('#calendar .figures').replace('\n',' ');fires=pg.locator('#calendar .cell.hot').count();return t,f,fires
with sync_playwright() as p:
    b=p.chromium.launch();ctx=b.new_context(viewport={'width':1200,'height':900},color_scheme='dark',device_scale_factor=2);pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.route(re.compile('^https://'),route)
    def day(d):
        pg.clock.set_fixed_time(f'{d}T10:00:00');pg.goto('file://'+os.path.abspath('preview.html'));pg.wait_for_timeout(1500)
    day('2026-12-01')
    print('background on dark device:',pg.evaluate("getComputedStyle(document.body).backgroundColor"),'| start',btn(pg))
    box=pg.locator('#streakBtn').bounding_box();print('button right edge',round(box['x']+box['width']),'top',round(box['y']))
    def segment(t,n,start=0):
        tab(pg,t);k=['sql','python','dax','excel'][t]
        for i in range(start,n):
            pg.locator('#qnav button').nth(i).click();x=pg.evaluate(f"DATASETS[+document.getElementById('day').value].questions.{k}[{i}].solution")
            if t==0 and i==1:x='SELECT 1'
            pg.fill('#fx' if k=='excel' else '#code',x);pg.click('#checkBtn')
    seg=lambda:pg.inner_text('#calendar .segments').replace('\n',' ')
    segment(0,4);print('4 questions:',cal(pg),seg());pg.keyboard.press('Escape')
    segment(0,10,4);segment(1,10);segment(2,10);segment(3,9);print('39 done:',btn(pg),cal(pg),seg());pg.keyboard.press('Escape')
    segment(3,10,9);print('40 done:',btn(pg),cal(pg),seg());pg.screenshot(path='streak.png');pg.keyboard.press('Escape')
    day('2026-12-02');print('next day:',btn(pg))
    for t in range(4):segment(t,10)
    print('day 2:',btn(pg))
    day('2026-12-03');segment(0,10);segment(1,10);segment(2,10);print('day 3 only 3 segments:',btn(pg),cal(pg));pg.keyboard.press('Escape')
    day('2027-01-02');print('next month:',btn(pg),cal(pg)[1]);pg.click('#calendar [aria-label="Previous month"]');print(' prev month:',pg.inner_text('#calendar .monthbar strong'),'fires',pg.locator('#calendar .cell.hot').count(),'calendar still open',pg.is_visible('#calendar'))
    pg.set_viewport_size({'width':390,'height':800});bx=pg.locator('#calendar').bounding_box();print('phone calendar x',round(bx['x']),'right',round(bx['x']+bx['width']),'overflow',pg.evaluate('document.documentElement.scrollWidth-innerWidth'))
    print('errors',errs)
