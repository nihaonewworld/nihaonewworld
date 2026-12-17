"""Build self-contained animated GitHub banners, leaving the supplied PNGs intact."""
from pathlib import Path
from base64 import b64encode
from random import Random
from xml.etree import ElementTree

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
CSS = """
.blink,.smile,.wink{opacity:0}
@media (prefers-reduced-motion:no-preference){
.left{animation:blink 5.7s -1s infinite}
.right{animation:blink 4.9s -2.6s infinite}
.middle{animation:blink 6.6s -2.7s infinite}
.wink{animation:happy 13s infinite}
.smile{animation:happy 13s .05s infinite}
.breathe{transform-origin:1594px 428px;animation:breathe 5.8s ease-in-out infinite}
.feet{transform-origin:1546px 476px;animation:swing 8s ease-in-out infinite}
.wave{animation:wave ease-in-out infinite alternate}
.light{animation:glow ease-in-out infinite}
.firefly{animation:float ease-in-out infinite alternate}
}
@keyframes blink{
0%,47%,51%,100%{opacity:0}
48.3%,49.4%{opacity:1}
}
@keyframes happy{
0%,39%,49%,100%{opacity:0}
40%,48%{opacity:1}
}
@keyframes breathe{
0%,100%{transform:rotate(-.4deg)}
50%{transform:translateY(-2.6px) rotate(.55deg)}
}
@keyframes swing{
0%,20%,68%,100%{transform:rotate(0)}
30%{transform:rotate(4.5deg)}
40%{transform:rotate(-1deg)}
50%{transform:rotate(3.5deg)}
59%{transform:rotate(-.6deg)}
}
@keyframes wave{from{transform:translate(-6px,-.55px) scaleX(.68);opacity:.18}to{transform:translate(7px,.8px) scaleX(1.18);opacity:.96}}
@keyframes glow{0%,100%{opacity:.03;transform:scale(.23)}45%{opacity:1;transform:scale(1.15)}}
@keyframes float{from{transform:translate(-9px,13px);opacity:.18}to{transform:translate(13px,-15px);opacity:1}}
"""


def eyes(night, i, happy=False):
    # Each upper lid follows the individual fringe and veil edge.
    offsets = [(0, 0), (2, 2), (4, 4)] if night else [(0, 0)] * 3
    paths = [
        ('M1353 264 Q1363 244 1374 261 L1373 276 L1355 278Z',
         'M1396 265 Q1406 249 1429 268 L1427 284 L1397 283Z'),
        ('M1552 262 Q1562 242 1575 260 Q1578 280 1565 280 L1556 278Z',
         'M1602 262 Q1614 245 1636 266 Q1635 286 1616 283 Q1599 282 1602 262Z'),
        ('M1792 265 Q1805 245 1815 262 Q1817 283 1805 283 Q1793 282 1792 265Z',
         'M1841 265 Q1854 248 1874 270 Q1870 287 1853 286 Q1838 286 1841 265Z')]
    anchors = [[(1364,270,8),(1413,275,13)],[(1564,270,9),(1618,273,14)],[(1804,272,9),(1857,275,13)]]
    color = ['#42214e','#3d244a','#60203c'][i]
    parts = []
    for idx, (shape,(x,y,w)) in enumerate(zip(paths[i],anchors[i])):
        xshift = offsets[i][idx]
        arc = -10 if happy else 5
        end = 1 if idx else -1
        parts.append(f'<g transform="translate({xshift} 0)"><path d="{shape}" fill="url(#skin{i})" stroke="url(#skin{i})" stroke-width="3.6" filter="url(#soft)"/>'
                     f'<path d="M{x-w} {y-5} q{w} {arc*.72} {2*w} 0" stroke="{color}" stroke-width=".9" opacity=".22" fill="none"/>'
                     f'<path d="M{x-w} {y} q{w} {arc} {2*w} 0 q{-w} {arc+4} {-2*w} 0" fill="{color}" stroke="{color}" stroke-width="1.1"/>'
                     f'<path d="M{x+end*(w-2)} {y+1}l{end*4} -3" stroke="{color}" stroke-width="1.6" stroke-linecap="round"/></g>')
    return ''.join(parts)


def scenery(night):
    rng = Random(52)
    def motion(kind, seconds):
        return f'class="{kind}" style="animation-duration:{seconds:.2f}s;animation-delay:-{rng.random()*seconds:.2f}s"'
    for i in range(250):
        z = rng.random()
        y = 409 + 315*z
        # Reflected highlights become wider in the foreground.
        x = rng.gauss(328 if night else 362, 35+120*z) if i<100 else rng.uniform(0, 1035 if y<605 else 2172)
        size = rng.uniform(4,32)*(.48+z)
        yield f'<g transform="translate({x:.1f} {y:.1f})" opacity="{.83 if i<100 else .36}"><path {motion("wave",rng.uniform(1.5,3.6))} d="M{-size:.1f} 0q{size:.1f} {rng.uniform(-2,2):.1f} {2*size:.1f} 0" fill="none" stroke="{"#cee5ff" if night else "#fffbe6"}" stroke-width="{.8+z*1.8:.2f}" stroke-linecap="round"/></g>'
        if i%5 == 0:
            yield f'<g transform="translate({x:.1f} {y:.1f}) scale({.4+z:.1f})"><use xlink:href="#spark" {motion("light",rng.uniform(2,5))}/></g>'
    if night:
        for i in range(68):
            yield f'<g transform="translate({rng.randrange(2140)} {rng.randrange(8,150)}) scale({rng.uniform(.26,.9):.2f})"><use xlink:href="#spark" {motion("light",rng.uniform(3,8))}/></g>'
        for x,y in [(1110,440),(1195,423),(1230,480),(2072,406),(2110,499),(1995,511),(2142,465)]:
            yield f'<g transform="translate({x} {y})"><g {motion("firefly",rng.uniform(3,6))}><circle r="15" fill="url(#halo)"/><circle r="2.6" fill="#fff4aa"/></g></g>'


def build(theme):
    night = theme=='midnight'
    src = b64encode((ASSETS/f'trio-{theme}.png').read_bytes()).decode()
    skin = ['#f1d5eb','#ffdfeb','#ffd9e5'] if night else ['#ffe7e7','#ffe5db','#ffe5dc']
    gradients = ''.join(f'<linearGradient id="skin{i}" x2="0" y2="1"><stop stop-color="{"#dfaac8" if night else "#f8c5bc"}"/><stop offset=".6" stop-color="{c}"/><stop offset="1" stop-color="{c}"/></linearGradient>' for i,c in enumerate(skin))
    offset = 2 if night else 0
    rock = '#282950' if night else '#636080'
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="2172" height="724" viewBox="0 0 2172 724">
<title>Shao Siming, Whale-chan and Erii by the lake at {theme}</title>
<style>{CSS}</style>
<defs>
<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.55"/></filter>
<radialGradient id="blush"><stop stop-color="#ff7087" stop-opacity=".45"/><stop offset="1" stop-color="#ff7087" stop-opacity="0"/></radialGradient>
<image id="art" width="2172" height="724" xlink:href="data:image/png;base64,{src}"/>
{gradients}
<radialGradient id="halo"><stop stop-color="#ffdc56"/><stop offset="1" stop-color="#ff9d31" stop-opacity="0"/></radialGradient>
<path id="spark" fill="#fffdf1" d="M-6 0Q0 0 0-8Q0 0 6 0Q0 0 0 8Q0 0-6 0"/>
<radialGradient id="fade"><stop offset=".73" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>
<mask id="shoulders" maskUnits="userSpaceOnUse" x="1455" y="77" width="273" height="400">
<ellipse cx="1595" cy="261" rx="130" ry="183" fill="url(#fade)"/>
</mask>
<clipPath id="shore"><path d="M1583 515H1615V572H1583Z"/></clipPath>
<clipPath id="shoes"><path d="M1518 482 Q1532 467 1544 483L1550 479 Q1565 496 1574 496L1574 504L1570 506L1577 513L1570 521 Q1579 554 1562 557 Q1550 578 1524 570 L1522 565 Q1484 573 1493 551L1500 540L1512 514L1510 505L1517 499Z"/></clipPath>
</defs>
<use xlink:href="#art"/>
<g class="blink left">{eyes(night,0)}</g>
<g class="blink right">{eyes(night,2)}</g>
<g mask="url(#shoulders)">
<g class="breathe">
<use xlink:href="#art"/>
<g class="blink middle">{eyes(night,1)}</g>
<g class="wink">{eyes(night,1,True)}</g>
<g class="smile" transform="translate({1585+offset} 292)">
<path d="M-8-1Q0 2 8-1Q1 13-8-1" fill="#b64460" stroke="#8f3658" stroke-width=".7"/>
<path d="M-4 3Q0 1 4 3Q0 8-4 3" fill="#ff9da3"/>
<ellipse cx="-21" cy="-6" rx="13" ry="6" fill="url(#blush)"/><ellipse cx="21" cy="-6" rx="13" ry="6" fill="url(#blush)"/>
</g></g></g>
<g transform="translate({offset} 0)">
<g clip-path="url(#shoes)">
<path fill="{rock}" d="M1489 521H1580V572H1489Z"/>
<use xlink:href="#art" transform="translate(-34 -2)" clip-path="url(#shore)"/>
<path fill="{rock}" opacity=".36" d="M1490 522H1580V569H1490Z" filter="url(#soft)"/>
</g>
<g class="feet"><g clip-path="url(#shoes)"><use xlink:href="#art" x="{-offset}"/></g></g>
</g>
{''.join(scenery(night))}
</svg>'''
    ElementTree.fromstring(svg)
    (ASSETS/f'trio-{theme}.svg').write_text(svg)


if __name__ == '__main__':
    for theme in ('dawn','midnight'):
        build(theme)
