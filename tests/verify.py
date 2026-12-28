"""Real Chromium headless automation plus exhaustive puzzle verification.
Run from project root: python tests/verify.py (requires Playwright Python + Chromium for QA only).
The delivered webpage itself has no external dependencies.
"""
import importlib.util, json, pathlib, threading, functools, http.server, os, time, hashlib
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
EVIDENCE=ROOT/'evidence'; EVIDENCE.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('generator', ROOT/'input/generate_puzzles.py')
generator=importlib.util.module_from_spec(spec); spec.loader.exec_module(generator)
data=json.loads((ROOT/'input/puzzles.json').read_text(encoding='utf8'))
tests=[]
def check(name,predicate,detail=''):
    state='PASS' if predicate else 'FAIL';tests.append(dict(test=name,status=state,detail=detail));print(state,name,detail,flush=True)
    if not predicate:raise AssertionError(name+' '+str(detail))
for puzzle in data['puzzles']:
    count,sol=generator.solve_count(puzzle['grid'])
    check('唯一解 '+puzzle['id'],count==1 and sol==puzzle['solution'] and sum(n>0 for n in puzzle['grid'])==puzzle['clues'],f"{puzzle['clues']} clues; {count} solution")
check('确定性题库',generator.generate()==data)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/solution/'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1440,'height':900},device_scale_factor=1)
    errors=[];remote=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:remote.append(r.url) if not r.url.startswith(url.split('/solution/')[0]) else None)
    page.goto(url);page.wait_for_function("document.querySelectorAll('.cell.given').length===34");page.locator('.cell').first.wait_for()
    cell=lambda i:page.locator(f'.cell[data-index="{i}"]')
    val=lambda i:cell(i).inner_text().strip()
    key=lambda n:page.locator(f'[data-digit="{n}"]')
    def fill(i,n):
        cell(i).click();key(n).click()
    def choose_mode(mode):
        page.locator('[data-difficulty="'+mode+'"]').click()
    def countb():return page.locator('#filled').inner_text()
    medium=data['puzzles'][1]; given=next(i for i,v in enumerate(medium['grid']) if v); empty=next(i for i,v in enumerate(medium['grid']) if not v)
    check('81 格与九个语义行',page.locator('[role=gridcell]').count()==81 and page.locator('[role=row]').count()==9)
    check('进阶默认题面正确',page.locator('.cell.given').count()==34 and page.locator('[data-difficulty=medium]').get_attribute('aria-pressed')=='true')
    page.screenshot(path=str(EVIDENCE/'desktop-initial.png'),full_page=True,animations='disabled')
    # Lock a given while ordinary, erase and notes mode.
    cell(given).click();v=val(given);key((int(v)%9)+1).click();page.locator('#erase').click();page.locator('#notes').click();key(1).click()
    check('已知格输入/擦除/笔记全锁定',val(given)==v and '已知' in cell(given).get_attribute('aria-label'))
    page.locator('#notes').click();check('已知格未生成历史',page.locator('#undo').is_disabled())
    # Wrong digit from row, conflict visible then undo.
    conflict_given=next((i for i,v in enumerate(medium['grid']) if v and i//9==empty//9),None)
    assert conflict_given is not None
    fill(empty,medium['grid'][conflict_given])
    check('冲突格与原格双红',cell(empty).get_attribute('class').find('conflict')>=0 and cell(conflict_given).get_attribute('class').find('conflict')>=0)
    check('错误进度与不误完成',countb()=='1' and page.locator('#win').is_hidden())
    page.screenshot(path=str(EVIDENCE/'desktop-conflict.png'),full_page=True,animations='disabled')
    page.keyboard.press('Control+z')
    check('Ctrl+Z 恢复错误',val(empty)=='' and countb()=='0' and page.locator('.cell.conflict').count()==0)
    # Navigation and candidates.
    cell(empty).click();previous=empty;page.keyboard.press('ArrowRight')
    target=(previous//9)*9+min(8,previous%9+1)
    check('方向键与焦点',cell(target).get_attribute('aria-selected')=='true' and cell(target).evaluate('e=>e===document.activeElement'))
    cell(empty).click();page.keyboard.press('n');page.keyboard.press('2');page.keyboard.press('5')
    check('多候选，笔记样式及填格不变',sorted(cell(empty).locator('.candidate-grid span').all_text_contents()).count('2')==1 and '5' in cell(empty).locator('.candidate-grid span').all_text_contents() and countb()=='0' and page.locator('#notes').get_attribute('aria-pressed')=='true')
    page.screenshot(path=str(EVIDENCE/'desktop-notes.png'),full_page=True,animations='disabled')
    page.keyboard.press('2');check('同一候选切换', '2' not in cell(empty).locator('.candidate-grid span').all_text_contents())
    page.keyboard.press('Control+z');check('撤销候选删除','2' in cell(empty).locator('.candidate-grid span').all_text_contents())
    page.keyboard.press('Delete');check('Delete 擦除候选',cell(empty).locator('.candidate-grid').count()==0)
    page.locator('#undo').click();check('撤销擦除候选',cell(empty).locator('.candidate-grid').count()==1)
    page.keyboard.press('n');page.keyboard.press(str(medium['solution'][empty]))
    check('退出笔记并用键盘填入',val(empty)==str(medium['solution'][empty]) and countb()=='1')
    page.locator('#undo').click();check('撤销答案恢复原笔记',cell(empty).locator('.candidate-grid').count()==1)
    page.locator('#hint').click();check('提示填正确且剩2',val(empty)==str(medium['solution'][empty]) and page.locator('#hints-left').inner_text()=='2' and 'hinted' in cell(empty).get_attribute('class'))
    page.locator('#hint').click();check('已正确格提示不消耗',page.locator('#hints-left').inner_text()=='2')
    page.screenshot(path=str(EVIDENCE/'desktop-hint.png'),full_page=True,animations='disabled')
    page.locator('#undo').click();check('撤销提示及恢复预算',page.locator('#hints-left').inner_text()=='3' and cell(empty).locator('.candidate-grid').count()==1)
    # Three hints, then refuse fourth.
    empties=[i for i,n in enumerate(medium['grid']) if not n]
    for i in empties[:3]:cell(i).click();page.locator('#hint').click()
    check('每题三次提示上限',page.locator('#hint').is_disabled() and page.locator('#hints-left').inner_text()=='0')
    page.wait_for_timeout(1200);check('计时前进',page.locator('#timer').inner_text()!='00:00')
    page.locator('#restart').click();check('重开清除进度、提示、历史并恢复原题面',countb()=='0' and page.locator('#hints-left').inner_text()=='3' and page.locator('#undo').is_disabled() and page.locator('.cell.given').count()==34 and page.locator('#timer').inner_text()=='00:00')
    # Fill entire grid, deliberately leave one error then correct.
    for i,n in enumerate(medium['solution']):
        if not medium['grid'][i]:fill(i, n if i!=empty else ((n%9)+1))
    check('满盘但错误绝不完成',page.locator('#progress-text').inner_text()=='100%' and page.locator('#win').is_hidden() and page.locator('.conflict').count()>0)
    fill(empty,medium['solution'][empty])
    check('合法满盘完成',page.locator('#win').is_visible() and page.locator('.conflict').count()==0 and page.locator('#hint').is_disabled())
    end=page.locator('#timer').inner_text()
    page.wait_for_timeout(1300);check('完成冻结计时',page.locator('#timer').inner_text()==end)
    page.screenshot(path=str(EVIDENCE/'desktop-completed.png'),full_page=True,animations='disabled')
    page.locator('#win-restart').click();check('完成后无障碍重开',page.locator('#win').is_hidden() and countb()=='0')
    for puz in data['puzzles']:
        choose_mode(puz['id']);check('三档切换 '+puz['id'],page.locator('.cell.given').count()==puz['clues'] and page.locator('#total').inner_text()==str(81-puz['clues']) and all(val(i)==str(n) for i,n in enumerate(puz['grid']) if n))
    check('桌面无 JS 错误及远程资源',not errors and not remote,str(errors)+str(remote))
    # Compare visual geometry and narrow view, then touch.
    for width,height in [(1440,900),(1024,768),(768,850),(760,850),(390,844),(320,720)]:
        page.set_viewport_size({'width':width,'height':height})
        geom=page.evaluate("""()=>({body:document.documentElement.scrollWidth,viewport:innerWidth,board:document.querySelector('.board').getBoundingClientRect().toJSON(),cell:document.querySelector('.cell').getBoundingClientRect().toJSON(),key:document.querySelector('.numkey').getBoundingClientRect().toJSON(),panel:document.querySelector('.workspace').getBoundingClientRect().toJSON()})""")
        check(f'响应尺寸 {width}px',geom['body']==width and abs(geom['board']['width']-geom['board']['height'])<1.1 and geom['key']['height']>=44 and geom['key']['width']>=44, f"board {geom['board']['width']:.1f}px, key {geom['key']['width']:.1f}×{geom['key']['height']:.1f}")
    mobile=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    mp=mobile.new_page();mp.goto(url);mp.wait_for_function("document.querySelectorAll('.cell.given').length===34")
    mp.screenshot(path=str(EVIDENCE/'mobile-initial.png'),full_page=True,animations='disabled')
    mp.locator(f'.cell[data-index="{empty}"]').tap();mp.locator(f'[data-digit="{medium["solution"][empty]}"]').tap()
    check('触屏选格和数字键盘',mp.locator(f'.cell[data-index="{empty}"]').inner_text()==str(medium['solution'][empty]) and mp.locator('#filled').inner_text()=='1')
    mp.locator('#undo').tap();check('触屏撤销',mp.locator('#filled').inner_text()=='0')
    browser.close()
server.shutdown()
report={'browser':'Chromium headless via Playwright Python (actual native HTML/CSS/JS rendering and DOM events)', 'total':len(tests),'passed':sum(t['status']=='PASS' for t in tests),'failed':sum(t['status']=='FAIL' for t in tests),'tests':tests}
(EVIDENCE/'test-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(f"{report['passed']}/{report['total']} PASS")
