import subprocess,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
html,dur,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]; FPS=30
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),'-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
    pg.goto(Path(html).resolve().as_uri()); pg.evaluate('document.fonts.ready')
    for i in range(round(dur*FPS)):
        pg.evaluate(f'seek({i/FPS})'); ff.stdin.write(pg.screenshot(type='jpeg',quality=95))
    b.close()
ff.stdin.close(); sys.exit(ff.wait())
