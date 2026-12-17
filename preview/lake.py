"""Render the standalone lake preview. No network access or third-party dependencies."""
from pathlib import Path
from random import Random
from base64 import b64encode

here = Path(__file__).resolve().parent
rng = Random(73)
data = b64encode((here.parent / 'scripts/lake.png').read_bytes()).decode()
base = '''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="876" height="292" viewBox="0 0 876 292">
<title>Light on the lake</title>
<style>
.night{display:none}.shine{fill:#fff8dc}.crest{stroke:#fff2db}.shade{stroke:#949fce}
@media (prefers-color-scheme:dark){
.night{display:inline}.shine{fill:#f3f7ff}.crest{stroke:#cddcfe}.shade{stroke:#4f67b0}
}
@media (prefers-reduced-motion:no-preference){
.wave{animation:wave ease-in-out infinite alternate}
.glint{animation:glint ease-in-out infinite}
.star{animation:twinkle ease-in-out infinite alternate}
.meteor{animation:fly 19s linear infinite}
}
@keyframes wave{from{transform:translate(-4px,-.35px) scaleX(.82);opacity:.24}to{transform:translate(5px,.65px) scaleX(1.15);opacity:.95}}
@keyframes glint{0%,100%{opacity:.03;transform:scale(.3)}45%{opacity:1;transform:scale(1.2)}}
@keyframes twinkle{from{opacity:.28}to{opacity:1}}
@keyframes fly{0%,88%,100%{opacity:0}89%{opacity:1}95%{transform:translate(-285px,101px);opacity:0}}
</style>
<defs>
<linearGradient id="sky" x2="0" y2="1">
<stop stop-color="#080f38" stop-opacity=".99"/><stop offset=".50" stop-color="#1b2871" stop-opacity=".93"/>
<stop offset=".72" stop-color="#39397e" stop-opacity=".72"/><stop offset=".78" stop-color="#2c3985" stop-opacity=".76"/>
<stop offset="1" stop-color="#0e1951" stop-opacity=".9"/></linearGradient>
<radialGradient id="glow"><stop stop-color="#fcf7ff" stop-opacity=".58"/><stop offset=".45" stop-color="#e5e6ff" stop-opacity=".19"/><stop offset="1" stop-color="#d6d7ff" stop-opacity="0"/></radialGradient>
<linearGradient id="trail"><stop stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>
<path id="spark" d="M-3 0Q0 0 0-4Q0 0 3 0Q0 0 0 4Q0 0-3 0"/>
</defs>'''
def motion(name, t):
    return f'class="{name}" style="animation-duration:{t:.2f}s;animation-delay:-{rng.random()*t:.2f}s"'

parts = [base, f'<image width="876" height="292" xlink:href="data:image/png;base64,{data}"/>',
         '''<g class="night" fill="#fffaff">
<rect width="876" height="292" fill="url(#sky)"/>
<circle cx="727" cy="185" r="64" fill="url(#glow)"/>
<circle cx="727" cy="185" r="12.5"/>
<g class="meteor" opacity="0"><path d="M612 19L694 -10" stroke="url(#trail)" stroke-width="1.4"/><circle cx="612" cy="19" r="1.6"/></g>''']
for i in range(178):
    x,y = rng.randrange(876),rng.randrange(163)
    mark = '<use xlink:href="#spark"/>' if i%29==0 else f'<circle r="{rng.uniform(.25,.95):.2f}"/>'
    parts.append(f'<g transform="translate({x} {y})"><g {motion("star",rng.uniform(2,6))}>{mark}</g></g>')
parts.append('</g>')
for i in range(180):
    depth = rng.random()
    y = 229+depth*62
    bright = i<65
    x = rng.gauss(727,10+depth*28) if bright else rng.randrange(876)
    size = rng.uniform(2,14)*(0.4+1.4*depth)
    color = 'crest' if bright or i%2 else 'shade'
    opacity = .88 if bright else .42
    parts.append(f'<g transform="translate({x:.1f} {y:.1f})" opacity="{opacity}" class="{color}"><path {motion("wave",rng.uniform(1.6,4.7))} d="M{-size:.1f} 0q{size:.1f} {rng.uniform(-1.2,1.2):.1f} {2*size:.1f} 0" stroke-width="{.48+depth:.2f}" stroke-linecap="round" fill="none"/></g>')
    if i%6==0:
        parts.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({.4+depth:.2f})" class="shine"><g {motion("glint",rng.uniform(2,5))}><use xlink:href="#spark"/></g></g>')
parts.append('</svg>')
(here/'lake.svg').write_text('\n'.join(parts))
