"""The graphics-chip globe has to agree with the processor one, and hand back to it when it can't run."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
SETUP = '''()=>new Promise(done=>{let c=document.createElement('canvas');c.width=1024;c.height=512;let k=c.getContext('2d');
 ['#f00','#0f0','#00f','#ff0'].forEach((v,i)=>{k.fillStyle=v;k.fillRect(i*256,0,256,256);k.fillStyle=['#0ff','#f0f','#fff','#840'][i];k.fillRect(i*256,256,256,256)});
 let img=new Image();img.onload=()=>{window.testMap=img;done()};img.src=c.toDataURL()})'''
# Average colour difference between the two renderers, inside the disc and away from its edge.
DIFF = '''rotation=>{let n=256,read=draw=>{let c=document.createElement('canvas');c.width=c.height=n;let k=c.getContext('2d');draw(k);return k.getImageData(0,0,n,n).data};
 let g=gpuGlobe(testMap,n,rotation);if(!g)return null;let a=read(k=>k.drawImage(g.canvas,0,g.sy,g.n,g.n,0,0,n,n)),b=read(k=>k.drawImage(projectedGlobe(testMap,100,rotation),0,0,n,n));
 let sum=0,count=0;for(let y=0;y<n;y++)for(let x=0;x<n;x++){if(Math.hypot(x-n/2,y-n/2)>n/2-4)continue;let d=(y*n+x)*4;for(let j=0;j<3;j++)sum+=Math.abs(a[d+j]-b[d+j]);count+=3}return sum/count}'''
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox', '--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text())
    page.evaluate(SETUP)
    page.evaluate('gpuStrict=false;gpu=undefined')
    for rotation in [0, 0.7, 2.5, 4.0, -1.3]:
        diff = page.evaluate(DIFF, rotation)
        assert diff is not None, 'no WebGL in this browser'
        assert diff < 8, (rotation, diff)
    # A real globe on screen still draws after the context goes, by falling back.
    page.evaluate('()=>{renderMap=testMap;globe(400,300,200)}')
    page.evaluate("gpu.gl.getExtension('WEBGL_lose_context').loseContext()")
    assert page.evaluate('gpuGlobe(testMap,256,0)') is None
    painted = page.evaluate('()=>{x.clearRect(0,0,1200,750);renderMap=testMap;globe(400,300,200);return x.getImageData(400,300,1,1).data[3]}')
    assert painted > 0
    # No graphics chip at all: same story.
    page.evaluate('()=>{HTMLCanvasElement.prototype.old=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,o){return k==="webgl"?null:this.old(k,o)};gpu=undefined}')
    assert page.evaluate('gpuGlobe(testMap,256,0)') is None
    assert not errors, errors
    browser.close()
print('Passed: graphics-chip globe matches the processor one, and both fallbacks work.')
