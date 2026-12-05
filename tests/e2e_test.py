#!/usr/bin/env python3
"""End-to-end test: opens dist/gt1000-editor.html in Chromium with a mocked Web MIDI
(wired to the GT-1000 simulator built into the editor) and checks the SysEx messages
that reach the "unit".

Requires: pip install playwright && python -m playwright install chromium
Usage:    node scripts/build-html.mjs && python tests/e2e_test.py
Optional CHROME=/path/to/chrome to use a system browser.
"""
import asyncio, os, pathlib, tempfile
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = (ROOT / 'dist' / 'gt1000-editor.html').as_uri()

# Fake Web MIDI: two "GT-1000" ports wired to the simulator (the editor's Sim class).
MOCK = r"""
(()=>{
 const inp={id:'in1',name:'GT-1000 MIDI 1',type:'input',onmidimessage:null};
 const inp2={id:'in2',name:'GT-1000 DAW CTRL',type:'input',onmidimessage:null};
 const out={id:'out1',name:'GT-1000 MIDI 1',type:'output',send(m){
   if(!window.__ms){window.__ms=new Sim();window.__ms.onmidimessage=e=>inp.onmidimessage&&inp.onmidimessage(e)}
   window.__ms.send(Array.from(m)); }};
 const out2={id:'out2',name:'GT-1000 DAW CTRL',type:'output',send(){}};
 navigator.requestMIDIAccess=async(o)=>{ window.__sysex=!!(o&&o.sysex);
   return {inputs:new Map([['in2',inp2],['in1',inp]]),outputs:new Map([['out2',out2],['out1',out]]),onstatechange:null}; };
})();
"""

def addr(*b):
    v = 0
    for x in b: v = v * 128 + x
    return v

async def mdrag(pg, src, dst, tx=None, ty=None, modifiers=()):
    """Drag with real mouse moves (Playwright's drag_to can be too short to start an HTML5 drag)."""
    await src.scroll_into_view_if_needed(); sb = await src.bounding_box(); db = await dst.bounding_box()
    sx, sy = sb['x'] + sb['width'] / 2, sb['y'] + sb['height'] / 2
    ex = db['x'] + (tx if tx is not None else db['width'] / 2); ey = db['y'] + (ty if ty is not None else db['height'] / 2)
    for m in modifiers: await pg.keyboard.down(m)
    await pg.mouse.move(sx, sy); await pg.mouse.down()
    await pg.mouse.move(sx - 10, sy + 2, steps=3); await pg.mouse.move(ex, ey, steps=10); await pg.mouse.up()
    for m in modifiers: await pg.keyboard.up(m)
    await pg.wait_for_timeout(400)

def check(cond, msg):
    print(('ok   ' if cond else 'FAIL ') + msg)
    if not cond: check.fails += 1
check.fails = 0

async def main():
    tmp = pathlib.Path(tempfile.mkdtemp())
    async with async_playwright() as p:
        kw = {'args': ['--no-sandbox']}
        if os.environ.get('CHROME'): kw['executable_path'] = os.environ['CHROME']
        br = await p.chromium.launch(**kw)
        ctx = await br.new_context(viewport={'width': 1400, 'height': 900}, accept_downloads=True)
        await ctx.add_init_script(MOCK)
        pg = await ctx.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(HTML)
        await pg.wait_for_timeout(300)
        mem = lambda a: pg.evaluate(f'window.__ms.mem.get({a})')
        status = lambda: pg.text_content('#status')

        check(await pg.input_value('#inSel') == 'in1' and await pg.input_value('#outSel') == 'out1', 'GT-1000 ports selected automatically')
        check(await pg.evaluate('window.__sysex'), 'requests MIDI access with sysex')

        await pg.click('#btnConnect')
        await pg.wait_for_function("document.querySelector('#status').textContent.startsWith('Patch read')", timeout=60000)
        check('GT-1000' in await pg.text_content('#devname'), 'identification (Identity Reply)')

        await pg.click('.tile.sel .led'); await pg.wait_for_timeout(200)
        check(await mem(addr(0x10, 0, 0x12, 0)) == 0, 'COMP SW off at 10 00 12 00')
        await pg.select_option('#panel select', '3'); await pg.wait_for_timeout(200)
        check(await mem(addr(0x10, 0, 0x12, 1)) == 3, 'COMP TYPE at 10 00 12 01')

        await pg.click('.tile:has(.t:text-is("DLY1"))')
        k = pg.locator('.prm:has(label:text-is("TIME")) .knob')
        await k.evaluate("e=>e.setValue(1234)"); await pg.wait_for_timeout(200)
        nib = [await mem(addr(0x10, 0, 0x1D, i)) for i in range(1, 5)]
        check(nib == [0, 4, 13, 2], 'DELAY1 TIME=1234 as 4 nibbles')

        await pg.click('.tile:has(.t:text-is("FX1"))')
        await pg.select_option('.prm:has(label:text-is("FX1 TYPE")) select', '15'); await pg.wait_for_timeout(300)
        check(await pg.text_content('#panel h3') == 'PITCH SHIFTER', 'FX1 → Pitch Shifter shows the right block')
        await pg.select_option('.prm:has(label:text-is("FX1 TYPE")) select', '27'); await pg.wait_for_timeout(300)
        check(await pg.text_content('#panel h3') == 'DEFRETTER BASS', 'FX1 → Defretter Bass (extension block)')

        await pg.fill('#pname', 'TESTE LINUX'); await pg.press('#pname', 'Tab')
        await pg.click('#btnWrite'); await pg.select_option('#dlg select', '7'); await pg.click('#dlgOk')
        await pg.wait_for_function("/Written|name check/.test(document.querySelector('#status').textContent)", timeout=60000)
        check('verified' in await status(), 'write to U02-3 and verify')
        ub = addr(0x20, 0, 0, 0) + 7 * 16384
        check(await mem(ub + 0x900 + 1) == 3, 'data stored in user memory')

        await pg.click('#btnNames')
        await pg.wait_for_function("document.querySelector('#status').textContent==='List read.'", timeout=120000)
        await pg.click('#plist div:nth-child(3)')
        await pg.wait_for_function("document.querySelector('#status').textContent.startsWith('Patch read (U01-3')", timeout=60000)
        check(await pg.input_value('#pname') == 'LEAD SOLO', 'select a patch from the list')
        await pg.click('#plist div:nth-child(8)')
        await pg.wait_for_function("document.querySelector('#status').textContent.startsWith('Patch read (U02-3')", timeout=60000)
        check(await pg.input_value('#pname') == 'TESTE LINUX', 'written patch reads back')

        await pg.click('.tile:has(.t:text-is("CMP"))')
        await pg.click('#chaintools button:nth-of-type(2)'); await pg.wait_for_timeout(600)
        first = await pg.eval_on_selector_all('#chain .tile .t', 'e=>e.slice(0,2).map(x=>x.textContent)')
        check(first == ['DS1', 'CMP'], 'move a block in the chain')

        async with pg.expect_download() as d: await pg.click('#btnSave')
        jf = tmp / 'p.gt1000.json'; await (await d.value).save_as(jf)
        async with pg.expect_download() as d: await pg.click('#btnSyx')
        sf = tmp / 'p.syx'; await (await d.value).save_as(sf)
        b = sf.read_bytes(); msgs = b.split(b'\xf7')[:-1]
        check(all((128 - sum(m[8:-1]) % 128) % 128 == m[-1] for m in msgs), f'.syx with {len(msgs)} messages and valid checksums')

        await pg.fill('#pname', 'OUTRO'); await pg.press('#pname', 'Tab')
        await pg.set_input_files('#file', str(jf)); await pg.wait_for_timeout(400)
        if await pg.is_visible('#dlg'): await pg.click('#dlgNo')
        check(await pg.input_value('#pname') == 'TESTE LINUX', 'open .gt1000.json')
        await pg.fill('#pname', 'OUTRO'); await pg.press('#pname', 'Tab')
        await pg.set_input_files('#file', str(sf)); await pg.wait_for_timeout(400)
        if await pg.is_visible('#dlg'): await pg.click('#dlgNo')
        check(await pg.input_value('#pname') == 'TESTE LINUX', 'open .syx')

        for t in ['master', 'common', 'adv']:
            await pg.click(f'#tabs button[data-tab={t}]'); await pg.wait_for_timeout(150)
            check(await pg.eval_on_selector_all('#panel .prm', 'e=>e.length') >= 3, f'tab {t}')
        # CTL/EXP
        await pg.click('#tabs button[data-tab=assign]'); await pg.wait_for_timeout(150)
        check(await pg.eval_on_selector_all('table.ctl tr', 'e=>e.length') > 6, 'CTL/EXP: CONTROL FUNCTION table')
        for sub, minimum in [('MANUAL FUNCTION', 2), ('ASSIGN', 8), ('PATCH MIDI', 20), ('CONTROL LED COLOR', 10)]:
            await pg.click(f'.subnav button:text-is("{sub}")'); await pg.wait_for_timeout(150)
            n = await pg.eval_on_selector_all('#panel .prm, table.ctl tr', 'e=>e.length')
            check(n >= minimum, f'CTL/EXP: {sub} ({n})')
        await pg.click('.subnav button:text-is("CONTROL FUNCTION")')
        sel = pg.locator('table.ctl select').first
        await sel.select_option(index=3); await pg.wait_for_timeout(150)
        off = await pg.evaluate("(()=>{const g=window.__gt;const p=g.DEFS.PatchCommon.params.find(p=>p.name.startsWith('Num1 Function'));return p.off})()")
        check(await mem(addr(0x10, 0, 0, 0) + off) == 3, 'CTL/EXP edit sent to the unit')

        # chain drag & drop + click-again toggle
        await pg.click('#tabs button[data-tab=fx]')
        await pg.click('.tile:has(.t:text-is("NS1"))')
        src = pg.locator('.tile:has(.t:text-is("NS1"))'); dst = pg.locator('#chain .tile').first
        await mdrag(pg, src, dst, 5, 50)
        first = await pg.eval_on_selector_all('#chain .tile .t', 'e=>e[0].textContent')
        check(first == 'NS1', f'drag a pedal to the start of the chain ({first})')
        # drop a pedal into an empty parallel branch (DIV 2, branch A)
        await pg.locator('#chain .gap').first.scroll_into_view_if_needed()
        await mdrag(pg, pg.locator('.tile:has(.t:text-is("LOOPER"))'), pg.locator('#chain .gap').first)
        inside = await pg.evaluate("(()=>{const cv=window.__gt.DATA[window.__gt.SUBN.efct.key];const g=window.__gt;const p0=g.DEFS.PatchEfct.params.find(p=>p.name==='CHAIN ELEMENT1').off;const a=Array.from(cv.slice(p0,p0+49));return a.indexOf(26)===a.indexOf(38)+1})()")
        check(inside, 'drop a pedal into an empty DIV branch')
        check(await pg.eval_on_selector_all('#chain .br .tile .t', 'e=>e.map(x=>x.textContent).includes("LOOPER")'), 'pedal drawn inside the parallel branch')
        await pg.click('.tile:has(.t:text-is("NS1"))')
        on1 = await pg.locator('.tile:has(.t:text-is("NS1"))').evaluate('e=>e.classList.contains("on")')
        await pg.click('.tile:has(.t:text-is("NS1"))'); await pg.wait_for_timeout(150)
        on2 = await pg.locator('.tile:has(.t:text-is("NS1"))').evaluate('e=>e.classList.contains("on")')
        check(on1 != on2, 'click a selected pedal again toggles it')

        # PRESET and PEDALBOARD banks
        await pg.click('.ptabs button[data-bank=preset]'); await pg.wait_for_timeout(150)
        check(await pg.eval_on_selector_all('#plist div', 'e=>e.length') == 250, 'PRESET list (250)')
        await pg.click('.ptabs button[data-bank=pedal]')
        await pg.wait_for_function("document.querySelector('#status').textContent.startsWith('Patch read (PEDALBOARD')", timeout=60000)
        check(await pg.text_content('#pnum') == 'PDLBRD' and await pg.input_value('#pname') == 'PEDALBOARD', 'PEDALBOARD mode loads the pedalboard area')
        ctlm = await pg.evaluate("(()=>{const g=window.__gt;const s=g.SYS.find(x=>x.def==='SystemControl');return s.addr+g.DEFS.SystemControl.params.find(p=>p.name==='CONTROL MODE').off})()")
        check(await mem(ctlm) == 2, 'CONTROL MODE set to PEDALBOARD')
        await pg.click('.tile:has(.t:text-is("CMP"))'); await pg.select_option('#panel select', '5'); await pg.wait_for_timeout(200)
        check(await mem(addr(0x28, 0, 0x12, 1)) == 5, 'PEDALBOARD edits go to 28 00 12 01')
        await pg.click('.ptabs button[data-bank=user]')
        await pg.wait_for_function("document.querySelector('#status').textContent.startsWith('Patch read (U')", timeout=60000)
        check(await mem(ctlm) == 0, 'back to USER sets CONTROL MODE to MEMORY')

        # WRITE › CLEAR
        await pg.click('#btnWrite'); await pg.check('#dlg input[value=clear]'); await pg.select_option('#dlg select', '9'); await pg.click('#dlgOk')
        await pg.wait_for_function("/Written|name check/.test(document.querySelector('#status').textContent)", timeout=60000)
        ub9 = addr(0x20, 0, 0, 0) + 9 * 16384
        nm9 = ''.join([chr(await mem(ub9 + i)) for i in range(10)])
        check(nm9 == 'INIT PATCH' and await mem(ub9 + 0x900) == 0, 'CLEAR writes INIT PATCH with effects off')

        # LIBRARIAN
        await pg.click('#fnLib')
        await pg.click('.libbar button:text("Import")'); await pg.click('#dlg .menu-list button:text("From GT-1000")')
        await pg.fill('#dlg input[type=text]', 'BACKUP'); await pg.click('#dlgOk')
        await pg.wait_for_function("['Completed.','Concluído.'].includes(document.querySelector('#status').textContent)", timeout=240000)
        cnt = await pg.evaluate('window.__gt.LIB.sets[0].patches.length')
        check(cnt == 251, f'import all user patches + PEDALBOARD into a liveset ({cnt})')
        check((await pg.evaluate('window.__gt.LIB.sets[0].patches[7].name')) == 'TESTE LINUX', 'imported patch names')
        await pg.click('.libbar button:text-is("CREATE LIVESET")'); await pg.fill('#dlg input[type=text]', 'MY SET'); await pg.click('#dlgOk')
        await pg.click('.lset:has-text("BACKUP")')
        await pg.click('.lp:nth-of-type(1)'); await pg.click('.lp:nth-of-type(3)', modifiers=['Control'])
        await mdrag(pg, pg.locator('.lp:nth-of-type(1)'), pg.locator('.lset:has-text("MY SET")'))
        check(await pg.evaluate('window.__gt.LIB.sets[1].patches.map(p=>p.name).join("|")') == 'CLEAN SHIMMER|LEAD SOLO', 'drag 2 selected patches into another liveset')
        await pg.click('.lset:has-text("MY SET")'); await pg.click('.lp:nth-of-type(2)'); await pg.keyboard.press('Delete'); await pg.click('#dlgOk'); await pg.wait_for_timeout(200)
        check(await pg.evaluate('window.__gt.LIB.sets[1].patches.length') == 1, 'Delete key removes a patch')
        await pg.evaluate("document.querySelector('#status').textContent=''")
        await mdrag(pg, pg.locator('.lp').nth(0), pg.locator('.dp').nth(4)); await pg.click('#dlgOk')
        await pg.wait_for_function("document.querySelector('#status').textContent==='Completed.'", timeout=60000)
        ub4 = addr(0x20, 0, 0, 0) + 4 * 16384
        check(''.join([chr(await mem(ub4 + i)) for i in range(13)]) == 'CLEAN SHIMMER', 'drop a liveset patch on the GT-1000 list writes it')
        await pg.wait_for_timeout(500)
        await pg.click('.libbar button:text("Export")')
        await pg.wait_for_selector('#dlg[open] .menu-list button')
        async with pg.expect_download() as d:
            await pg.click('#dlg .menu-list button:text("To file")')
        lf = tmp / 'set.gt1000set.json'; await (await d.value).save_as(lf)
        await pg.set_input_files('#libView input[type=file]', str(lf)); await pg.wait_for_timeout(500)
        check(await pg.evaluate('window.__gt.LIB.sets.length') == 3, 'liveset file export/import')
        await pg.reload(); await pg.wait_for_timeout(800)
        check(await pg.evaluate('window.__gt.LIB.sets.length') == 3, 'library persists after reload')
        await pg.click('#btnConnect')
        await pg.wait_for_function("document.querySelector('#status').textContent.startsWith('Patch read')", timeout=60000)

        # MENU › ALL DATA BACKUP
        await pg.click('#btnMenu')
        async with pg.expect_download(timeout=240000) as d:
            await pg.click('#dlg button:text-is("TO FILE")')
        bf = tmp / 'all.gt1000backup.json'; await (await d.value).save_as(bf)
        import json as _j
        bk = _j.loads(bf.read_text())
        check(len(bk['user']) == 250 and bk['pedalboard'] and len(bk['system']) >= 8, 'all-data backup file')
        bk['user'] = bk['user'][:3]; bf.write_text(_j.dumps(bk))   # keep the restore test short
        await pg.evaluate("window.__ms.names[0]='CHANGED NAME    '")
        await pg.evaluate("(()=>{const a=window.__gt.A4(0x20,0,0,0);for(let i=0;i<16;i++)window.__ms.mem.set(a+i,'CHANGED NAME    '.charCodeAt(i))})()")
        await pg.click('#btnMenu')
        async with pg.expect_file_chooser() as fc:
            await pg.click('#dlg button:text-is("FROM FILE")')
        await (await fc.value).set_files(str(bf)); await pg.wait_for_timeout(300)
        await pg.click('#dlgOk')
        await pg.wait_for_function("document.querySelector('#status').textContent==='Completed.'", timeout=240000)
        check(''.join([chr(await mem(addr(0x20, 0, 0, i))) for i in range(13)]) == 'CLEAN SHIMMER', 'all-data restore writes patches back')
        await pg.click('#fnEditor')
        await pg.click('#tabs button[data-tab=sys]'); await pg.click('#panel .ptools button'); await pg.wait_for_timeout(800)
        check(await pg.eval_on_selector_all('#panel .prm', 'e=>e.length') > 5, 'system tab (read from unit)')

        # rotary knob: mouse wheel and keyboard
        await pg.click('#tabs button[data-tab=fx]'); await pg.click('.tile:has(.t:text-is("REV"))')
        kn = pg.locator('#panel .knob').first
        before = await kn.evaluate('e=>e.getValue()')
        await kn.focus(); await pg.keyboard.press('ArrowUp'); await pg.keyboard.press('ArrowUp')
        await kn.hover(); await pg.mouse.wheel(0, -100); await pg.wait_for_timeout(150)
        check(await kn.evaluate('e=>e.getValue()') > before, 'knob responds to keyboard and mouse wheel')
        box = await kn.bounding_box(); v0 = await kn.evaluate('e=>e.getValue()')
        await pg.mouse.move(box['x']+20, box['y']+20); await pg.mouse.down(); await pg.mouse.move(box['x']+20, box['y']-40, steps=5); await pg.mouse.up()
        check(await kn.evaluate('e=>e.getValue()') > v0, 'knob responds to dragging')
        # Portuguese UI via ?lang=pt
        await pg.goto(HTML + '?lang=pt'); await pg.wait_for_timeout(300)
        check(await pg.text_content('#btnConnect') == 'Ligar' and await pg.text_content('#status') == 'Pronto.', 'Portuguese UI (?lang=pt)')
        await pg.select_option('#langSel', 'en'); await pg.wait_for_timeout(400)
        check(await pg.text_content('#btnConnect') == 'Connect', 'language selector back to English')
        check(not errs, 'no JavaScript errors' + ('' if not errs else ': ' + '; '.join(errs)))
        await br.close()
    if check.fails:
        raise SystemExit(f'{check.fails} test(s) failed')
    print('all tests passed')

asyncio.run(main())
