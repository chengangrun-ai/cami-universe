from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport={'width': 800, 'height': 600})
    pg.goto('http://127.0.0.1:8766/index.html'); pg.wait_for_timeout(1000)
    pg.evaluate("() => { location.hash = '#/orbit'; }"); pg.wait_for_timeout(2200)
    print(pg.evaluate('() => window.__orbitDbg()'))
    pg.screenshot(path=r'C:\Users\Administrator\Desktop\vibe C工作项目\CAMI个人网站\assets\_preview\core-test.png')
    b.close()
