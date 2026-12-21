// one bundle, many stills: node stills.mjs COMP OUTDIR scale f1,f2,...
import {bundle} from '@remotion/bundler'; import {selectComposition, renderStill, openBrowser} from '@remotion/renderer';
const [,, id, out, scale, fr] = process.argv; const B = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl = await bundle({entryPoint: process.cwd() + '/src/index.ts'}); const puppeteerInstance = await openBrowser('chrome', {browserExecutable: B});
const composition = await selectComposition({serveUrl, id, puppeteerInstance}); console.log('total', composition.durationInFrames);
await Promise.all(fr.split(',').map((f) => renderStill({serveUrl, composition, frame: +f, scale: +scale, output: `${out}/${String(f).padStart(4, '0')}.png`, puppeteerInstance})));
await puppeteerInstance.close({silent: true});
