"""Create the original desktop visual reference SVG from the fixed medium clue set.
This is design input, not a screenshot or imported asset. Standard library only.
"""
from pathlib import Path
import json,xml.sax.saxutils as x
pth=Path(__file__).parent
g=json.loads((pth/'puzzles.json').read_text(encoding='utf8'))['puzzles'][1]['grid']
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="900" viewBox="0 0 1440 900" role="img" aria-labelledby="title desc">',
'<title id="title">Jing Grid · Desktop design reference</title><desc id="desc">Original warm paper and forest green layout with Sudoku on the left and status and controls on the right.</desc>',
'<defs><filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="8" stdDeviation="12" flood-color="#304032" flood-opacity=".06"/></filter></defs>',
'<style>text{font-family:"Arial,Helvetica,sans-serif;fill:#223a32}.k{font-size:10px;font-weight:700;letter-spacing:1.75px;fill:#34795d}.muted{fill:#66776d}.num{font-family:Arial,sans-serif;font-variant-numeric:tabular-nums}</style>']
def rect(x0,y,w,h,fill='#fffdf7',stroke='none',rx=0,extra=''):
    s.append(f'<rect x="{x0}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" rx="{rx}" {extra}/>')
def text(x0,y,t,size=14,fill=None,weight=400,anchor='start',extra=''):
    s.append(f'<text x="{x0}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}"'+(f' fill="{fill}" style="fill:{fill}"' if fill else '')+f' {extra}>{x.escape(str(t))}</text>')
def line(x1,y1,x2,y2,color='#d7e0d5',width=1):
    s.append(f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{width}" fill="none"/>')
rect(0,0,1440,900,'#f4f2ea')
rect(0,0,1440,74,'#f7f5ee');line(0,74,1440,74,'#dedfd6')
for r in range(3):
    for c in range(3): rect(182+c*12,20+r*12,9,9,'#dce6d9' if r in (0,2) and c in (0,2) else '#438267',rx=2)
text(230,36,'Jing Grid',20,weight=700);text(230,51,'SUDOKU & LOGIC',9,'#66776d',700,extra='letter-spacing="2"')
text(1258,41,'● DAILY MOMENT  /  NO RUSH',10,'#66776d',600,'end',extra='letter-spacing="1.3"')
text(182,116,'● THE QUIET COLLECTION  /  LOGIC PRACTICE',11,'#34795d',700,extra='letter-spacing="1.5"')
text(182,163,'Make room for a little calm.',43,weight=700,extra='font-family="Georgia,serif"')
text(182,191,'Nine squares. A little patience, observation, and inspiration.',14,'#66776d')
text(980,138,'Difficulty  /  CHOOSE A PUZZLE',12,weight=700)
rect(980,148,278,45,'#e7e8df',rx=10);rect(1074,152,90,37,'#223a32',rx=7)
for xx,name in [(1028,'Easy'),(1119,'Medium'),(1210,'Hard')]:text(xx,176,name,14,'#fffdf6' if name=='Medium' else '#66776d',600,'middle')
rect(182,222,636,642,'#fffdf7','#dfe2d7',18,extra='filter="url(#shadow)"')
text(206,255,'PUZZLE 01',10,'#34795d',700,extra='letter-spacing="1.7"');text(206,285,'The nine squares',21,weight=700)
rect(660,255,134,25,'#f0f5ec','#dce5d7',14);text(727,271,'● Medium · 34 given',10,'#385a45',500,'middle')
ox,oy,size=237,306,526
unit=size/9
rect(ox,oy,size,size,'#fffef9','#355346',8)
for i,v in enumerate(g):
    r,c=divmod(i,9); xx,yy=ox+c*unit,oy+r*unit
    if v:rect(xx+0.7,yy+0.7,unit-1.4,unit-1.4,'#fbfbf5')
    if v:text(xx+unit/2,yy+unit/2+9,v,27,'#273a31',700,'middle',extra='class="num"')
for i in range(1,9):
    w=2 if i%3==0 else 1;color='#355346' if i%3==0 else '#c9d4c8'
    line(ox+i*unit,oy,ox+i*unit,oy+size,color,w);line(ox,oy+i*unit,ox+size,oy+i*unit,color,w)
rect(ox,oy,size,size,'none','#355346',8,extra='stroke-width="2"')
for xx,color,msg in [(207,'#263d32','Given'),(281,'#34795d','Your answers'),(382,'#b9d2b6','Notes')]:
    rect(xx,844,8,8,color,rx=2);text(xx+13,852,msg,11,'#66776d')
text(794,852,'1–9 once per row, column, and box',10,'#829084',400,'end')
# Right-hand panels
rect(840,222,418,238,'#fffdf7','#dfe2d7',18,extra='filter="url(#shadow)"')
text(861,255,'01 / STATUS',10,'#34795d',700,extra='letter-spacing="1.7"');text(861,282,'At your own pace',18,weight=700)
text(861,321,'Time',11,'#66776d');text(1063,321,'Cells filled',11,'#66776d')
text(861,357,'00:00',31,'#274b3a',600,extra='class="num"');text(1063,357,'0',31,'#274b3a',600,extra='class="num"');text(1087,356,'/ 47',16,'#7a893e',500)
line(1044,316,1044,360,'#dde2d7');text(861,387,'Progress',11,'#66776d');text(1237,387,'0%',11,'#34795d',700,'end');rect(861,395,376,7,'#e6e9df',rx=4);text(861,429,'Select an empty cell to start.',12,'#66776d')
rect(840,476,418,335,'#fffdf7','#dfe2d7',18,extra='filter="url(#shadow)"')
text(861,507,'02 / TOOLS',10,'#34795d',700,extra='letter-spacing="1.7"');text(861,534,'Make your move',18,weight=700)
for i,(label,icon,sub) in enumerate([('Undo','↶',''),('Erase','⌫',''),('Notes','✎','Off'),('Hint','✧','3')]):
    xx=861+i*96;rect(xx,550,89,56,'#f1f4ec','#dee5d8',8);text(xx+44.5,573,icon,21,'#487f62',500,'middle');text(xx+44.5,594,label,11,weight=600,anchor='middle')
    if sub:text(xx+79,561,sub,9,'#59755c',500,'end')
for i in range(9):
    r,c=divmod(i,3);xx=861+c*127;yy=617+r*49
    rect(xx,yy,120,44,'#fefef9','#dce3d8',8);text(xx+60,yy+29,i+1,24,'#3a6c52',600,'middle',extra='class="num"');text(xx+112,yy+36,9-g.count(i+1),9,'#7b897b',400,'end')
rect(861,774,376,26,'none','#d5dbd0',8);text(1049,791,'↻ Restart puzzle',12,'#69786d',600,'middle')
rect(840,821,418,43,'none','#d2dacd',12,extra='stroke-dasharray="4 3"');text(852,839,'✳',19,'#73957c');text(877,838,'Take your time.  1–9 to enter · Arrows to navigate',11,'#345d48',600);text(877,854,'N: Notes · Ctrl/⌘+Z: Undo · Del: Erase',10,'#66776d')
text(182,886,'JING GRID · 01',10,'#829084');text(1258,886,'Stay present. Every square is a small victory.',10,'#829084',400,'end')
s.append('</svg>')
(pth/'layout-reference.svg').write_text('\n'.join(s)+'\n',encoding='utf8')
