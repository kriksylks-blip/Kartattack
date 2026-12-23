// Pilote le jeu dans le Chrome du Mac (sans fenêtre, WebGL par Metal) via le protocole DevTools :
// lance une course, exécute un scénario (JS dans la page, attentes, captures) et relève les erreurs de la console.
// Depuis la VM : bash ../Youtube/_commun/tools/onmac.sh bash tools/drive_mac.sh <scenario.json> <dossier_captures>
// scénario : [{ "js": "...", "wait": 1.5, "shot": "nom" }, ...]  (wait en secondes, avant la capture)
import { spawn } from 'node:child_process';
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const [scenarioPath, outDir, query = '', slot = '0', page0 = ''] = process.argv.slice(2);   // slot : décale les ports (essais en parallèle)
const steps = JSON.parse(readFileSync(scenarioPath, 'utf8'));
const PORT = 9333 + +slot, URL = `http://localhost:${8799 + +slot}/${page0.split('/').pop()}?${query || 'play=1'}`;
const chrome = spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [
  '--headless=new', '--use-angle=metal', '--enable-unsafe-swiftshader', '--hide-scrollbars', '--window-size=1280,720',
  `--remote-debugging-port=${PORT}`, `--user-data-dir=${mkdtempSync(join(tmpdir(), 'kart-'))}`, '--autoplay-policy=no-user-gesture-required', 'about:blank',
], { stdio: 'ignore' });
const sleep = (s) => new Promise((r) => setTimeout(r, s * 1000));
let pages;
for (let n = 0; n < 50; n++) { try { pages = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json(); if (pages.length) break; } catch { } await sleep(0.2); }
const page = pages.find((p) => p.type === 'page');
const ws = new WebSocket(page.webSocketDebuggerUrl);
await new Promise((r) => ws.addEventListener('open', r));
let id = 0; const wait = new Map();
const errors = [];
ws.addEventListener('message', (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') errors.push('EXCEPTION ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type)) {
    const t = m.params.args.map((a) => a.value ?? a.description ?? '').join(' ');
    if (!/no image data/.test(t)) errors.push(m.params.type.toUpperCase() + ' ' + t);
  }
});
const send = (method, params = {}) => new Promise((r) => { const i = ++id; wait.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const evalJs = async (js) => { const r = await send('Runtime.evaluate', { expression: js, returnByValue: true, awaitPromise: true }); return r.result?.result?.value ?? r.result?.exceptionDetails?.exception?.description; };
await send('Runtime.enable'); await send('Page.enable');
// ?mobile=1 : téléphone simulé (écran tactile en paysage) ; étape { "tap": [x, y] } = toucher de l'écran
if (query.includes('mobile')) {
  await send('Emulation.setDeviceMetricsOverride', { width: 844, height: 390, deviceScaleFactor: 2, mobile: true });
  await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  await send('Emulation.setEmitTouchEventsForMouse', { enabled: true, configuration: 'mobile' });
}
await send('Page.navigate', { url: URL });
// attendre le départ de la course
for (let n = 0; n < 240; n++) { if (n > 40 && !(await evalJs('!!window.KART'))) { console.log('la page ne démarre pas\n' + errors.join('\n')); ws.close(); chrome.kill(); process.exit(1); } if (['race', 'menu'].includes(await evalJs('window.KART && KART.state')) && (await evalJs('KART.state')) !== 'menu' || (query && !query.includes('play') && await evalJs('window.KART && KART.menu && document.getElementById("modeHint").textContent.includes("choisir")'))) break; await sleep(0.5); }
console.log('état', await evalJs('KART.state'));
for (const st of steps) {
  if (st.size) await send('Emulation.setDeviceMetricsOverride', { width: st.size[0], height: st.size[1], deviceScaleFactor: 2, mobile: true });   // rotation du téléphone
  if (st.tap) {
    const [x, y] = st.tap;
    await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] });
    await sleep(0.08);
    await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  }
  if (st.js) { const v = await evalJs(st.js); if (v !== undefined) console.log('js →', JSON.stringify(v).slice(0, 2000)); }
  if (st.wait) await sleep(st.wait);
  if (st.shot) {
    const r = await send('Page.captureScreenshot', { format: 'png' });
    writeFileSync(join(outDir, `drive_${st.shot}.png`), Buffer.from(r.result.data, 'base64'));
    console.log('capture', st.shot);
  }
}
console.log(errors.length ? errors.slice(0, 30).join('\n') : 'aucune erreur');
ws.close(); chrome.kill();
process.exit(0);
