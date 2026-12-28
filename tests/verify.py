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
    check('Unique solution '+puzzle['id'],count==1 and sol==puzzle['solution'] and sum(n>0 for n in puzzle['grid'])==puzzle['clues'],f"{puzzle['clues']} clues; {count} solution")
check('Deterministic puzzle generation',generator.generate()==data)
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
    check('81 cells and nine semantic rows',page.locator('[role=gridcell]').count()==81 and page.locator('[role=row]').count()==9)
    check('Medium selected by default',page.locator('.cell.given').count()==34 and page.locator('[data-difficulty=medium]').get_attribute('aria-pressed')=='true')
    page.screenshot(path=str(EVIDENCE/'desktop-initial.png'),full_page=True,animations='disabled')
    # Lock a given while ordinary, erase and notes mode.
    cell(given).click();v=val(given);key((int(v)%9)+1).click();page.locator('#erase').click();page.locator('#notes').click();key(1).click()
    check('Given cell locked for input, erase, and notes',val(given)==v and 'given' in cell(given).get_attribute('aria-label'))
    page.locator('#notes').click();check('Given cell creates no history',page.locator('#undo').is_disabled())
    # Wrong digit from row, conflict visible then undo.
    conflict_given=next((i for i,v in enumerate(medium['grid']) if v and i//9==empty//9),None)
    assert conflict_given is not None
    fill(empty,medium['grid'][conflict_given])
    check('Both conflicting cells are highlighted',cell(empty).get_attribute('class').find('conflict')>=0 and cell(conflict_given).get_attribute('class').find('conflict')>=0)
    check('Conflicting fill advances progress but not victory',countb()=='1' and page.locator('#win').is_hidden())
    page.screenshot(path=str(EVIDENCE/'desktop-conflict.png'),full_page=True,animations='disabled')
    page.keyboard.press('Control+z')
    check('Ctrl+Z undoes wrong entry',val(empty)=='' and countb()=='0' and page.locator('.cell.conflict').count()==0)
    # Navigation and candidates.
    cell(empty).click();previous=empty;page.keyboard.press('ArrowRight')
    target=(previous//9)*9+min(8,previous%9+1)
    check('Arrow navigation and focus',cell(target).get_attribute('aria-selected')=='true' and cell(target).evaluate('e=>e===document.activeElement'))
    cell(empty).click();page.keyboard.press('n');page.keyboard.press('2');page.keyboard.press('5')
    check('Multiple notes, note rendering, unchanged fill count',sorted(cell(empty).locator('.candidate-grid span').all_text_contents()).count('2')==1 and '5' in cell(empty).locator('.candidate-grid span').all_text_contents() and countb()=='0' and page.locator('#notes').get_attribute('aria-pressed')=='true')
    page.screenshot(path=str(EVIDENCE/'desktop-notes.png'),full_page=True,animations='disabled')
    page.keyboard.press('2');check('Toggle the same candidate', '2' not in cell(empty).locator('.candidate-grid span').all_text_contents())
    page.keyboard.press('Control+z');check('Undo candidate removal','2' in cell(empty).locator('.candidate-grid span').all_text_contents())
    page.keyboard.press('Delete');check('Delete erases notes',cell(empty).locator('.candidate-grid').count()==0)
    page.locator('#undo').click();check('Undo restores erased notes',cell(empty).locator('.candidate-grid').count()==1)
    page.keyboard.press('n');page.keyboard.press(str(medium['solution'][empty]))
    check('Exit notes and enter by keyboard',val(empty)==str(medium['solution'][empty]) and countb()=='1')
    page.locator('#undo').click();check('Undo answer restores notes',cell(empty).locator('.candidate-grid').count()==1)
    page.locator('#hint').click();check('Hint enters correct digit, two remain',val(empty)==str(medium['solution'][empty]) and page.locator('#hints-left').inner_text()=='2' and 'hinted' in cell(empty).get_attribute('class'))
    page.locator('#hint').click();check('Correct cell uses no hint',page.locator('#hints-left').inner_text()=='2')
    page.screenshot(path=str(EVIDENCE/'desktop-hint.png'),full_page=True,animations='disabled')
    page.locator('#undo').click();check('Undo hint restores the budget',page.locator('#hints-left').inner_text()=='3' and cell(empty).locator('.candidate-grid').count()==1)
    # Three hints, then refuse fourth.
    empties=[i for i,n in enumerate(medium['grid']) if not n]
    for i in empties[:3]:cell(i).click();page.locator('#hint').click()
    check('Three hints per puzzle',page.locator('#hint').is_disabled() and page.locator('#hints-left').inner_text()=='0')
    page.wait_for_timeout(1200);check('Timer advances',page.locator('#timer').inner_text()!='00:00')
    page.locator('#restart').click();check('Restart resets progress, hint budget, history, puzzle and timer',countb()=='0' and page.locator('#hints-left').inner_text()=='3' and page.locator('#undo').is_disabled() and page.locator('.cell.given').count()==34 and page.locator('#timer').inner_text()=='00:00')
    # Fill entire grid, deliberately leave one error then correct.
    for i,n in enumerate(medium['solution']):
        if not medium['grid'][i]:fill(i, n if i!=empty else ((n%9)+1))
    check('Full board with conflict does not win',page.locator('#progress-text').inner_text()=='100%' and page.locator('#win').is_hidden() and page.locator('.conflict').count()>0)
    fill(empty,medium['solution'][empty])
    check('Valid full board wins',page.locator('#win').is_visible() and page.locator('.conflict').count()==0 and page.locator('#hint').is_disabled())
    end=page.locator('#timer').inner_text()
    page.wait_for_timeout(1300);check('Winning freezes timer',page.locator('#timer').inner_text()==end)
    page.screenshot(path=str(EVIDENCE/'desktop-completed.png'),full_page=True,animations='disabled')
    page.locator('#win-restart').click();check('Restart available after victory',page.locator('#win').is_hidden() and countb()=='0')
    for puz in data['puzzles']:
        choose_mode(puz['id']);check('Difficulty switching '+puz['id'],page.locator('.cell.given').count()==puz['clues'] and page.locator('#total').inner_text()==str(81-puz['clues']) and all(val(i)==str(n) for i,n in enumerate(puz['grid']) if n))
    check('No uncaught JS errors or external requests',not errors and not remote,str(errors)+str(remote))
    # Compare visual geometry and narrow view, then touch.
    for width,height in [(1440,900),(1024,768),(768,850),(760,850),(390,844),(320,720)]:
        page.set_viewport_size({'width':width,'height':height})
        geom=page.evaluate("""()=>({body:document.documentElement.scrollWidth,viewport:innerWidth,board:document.querySelector('.board').getBoundingClientRect().toJSON(),cell:document.querySelector('.cell').getBoundingClientRect().toJSON(),key:document.querySelector('.numkey').getBoundingClientRect().toJSON(),panel:document.querySelector('.workspace').getBoundingClientRect().toJSON()})""")
        check(f'Responsive width {width}px',geom['body']==width and abs(geom['board']['width']-geom['board']['height'])<1.1 and geom['key']['height']>=44 and geom['key']['width']>=44, f"board {geom['board']['width']:.1f}px, key {geom['key']['width']:.1f}×{geom['key']['height']:.1f}")
    mobile=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    mp=mobile.new_page();mp.goto(url);mp.wait_for_function("document.querySelectorAll('.cell.given').length===34")
    mp.screenshot(path=str(EVIDENCE/'mobile-initial.png'),full_page=True,animations='disabled')
    mp.locator(f'.cell[data-index="{empty}"]').tap();mp.locator(f'[data-digit="{medium["solution"][empty]}"]').tap()
    check('Touch selects cell and enters digit',mp.locator(f'.cell[data-index="{empty}"]').inner_text()==str(medium['solution'][empty]) and mp.locator('#filled').inner_text()=='1')
    mp.locator('#undo').tap();check('Touch undo',mp.locator('#filled').inner_text()=='0')
    browser.close()
server.shutdown()
report={'browser':'Chromium headless via Playwright Python (actual native HTML/CSS/JS rendering and DOM events)', 'total':len(tests),'passed':sum(t['status']=='PASS' for t in tests),'failed':sum(t['status']=='FAIL' for t in tests),'tests':tests}
(EVIDENCE/'test-results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(f"{report['passed']}/{report['total']} PASS")
