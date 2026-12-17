const { chromium } = require('playwright');
(async () => {
  const [,, scene, dur, fps, out, only] = process.argv; const V = process.env.VERT === '1';
  const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
  const p = await b.newPage({viewport: V ? {width: 1080, height: 1920} : {width: 1920, height: 1080}});
  p.on('console', m => console.log('PAGE', m.text())); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('file://' + __dirname + '/scene.html?s=' + scene + (V ? '&v=1' : '')); await p.waitForFunction('window.ready');
  const fs = require('fs'); fs.mkdirSync(out, {recursive: true});
  const N = Math.round(dur * fps);
  const list = only ? only.split(',').map(Number) : [...Array(N).keys()];
  for (const i of list) {
    await p.evaluate(t => window.drawFrame(t), i / fps);
    await p.screenshot({path: `${out}/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92});
  }
  await b.close();
})();
