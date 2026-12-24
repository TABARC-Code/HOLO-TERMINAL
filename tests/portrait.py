"""Stacked portrait: everything fits, nothing overlaps or stretches, and it stays switched off until asked."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text())
    run = page.evaluate
    page.select_option('#layout', 'compose')
    page.select_option('#format', 'portrait')
    page.wait_for_timeout(100)
    assert run('scene.height') == 750 and not page.is_checked('#stack')
    page.check('#stack')
    page.wait_for_timeout(100)
    assert run('[scene.width,scene.height]') == [1200, 2133]
    assert run('viewport().scale') == 0.9 and run('viewport().b') < 1
    for count in [1, 3, 5, 12, 40]:
        boxes = run('''n=>stackParts(Array.from({length:n},(_,i)=>({kind:'label',x:30+(i%5)*100,y:150+(i%7)*40,w:100+(i%4)*300,h:60+(i%3)*200})))
          .map(o=>[o.x,o.y,o.w,o.h])''', count)
        assert len(boxes) == count
        for i, (x, y, w, h) in enumerate(boxes):
            assert w > 0 and h > 0 and x >= 47 and x+w <= 1153 and y >= 149 and y+h <= 2133-109, (count, x, y, w, h)
            for X, Y, W, H in boxes[i+1:]:
                assert x+w <= X+.01 or X+W <= x+.01 or y+h <= Y+.01 or Y+H <= y+.01, (count, 'overlap')
    assert run('(()=>{let o={x:55,y:150,w:600,h:300};let [s]=stackParts([o]);return Math.abs(s.w/s.h-2)<1e-9 && o.w===600})()')
    # The stored layout is left alone, and dragging is off while the parts are somewhere else.
    before = run('JSON.stringify(parts)')
    box = page.locator('canvas').first.bounding_box()
    page.mouse.move(box['x']+box['width']*.5, box['y']+box['height']*.3); page.mouse.down()
    page.mouse.move(box['x']+box['width']*.7, box['y']+box['height']*.5); page.mouse.up()
    assert run('JSON.stringify(parts)') == before
    # Preset screens keep the landscape picture.
    page.select_option('#layout', 'orbit'); page.wait_for_timeout(100)
    assert run('scene.height') == 750
    saved = run('JSON.parse(JSON.stringify(state()))')
    assert saved['stack'] is True
    del saved['stack']
    run('async s=>{await apply(s)}', saved)
    assert not page.is_checked('#stack')
    assert not errors, errors
    browser.close()
print('Passed: portrait stacking fits every part, leaves the saved layout alone and stays off by default.')
