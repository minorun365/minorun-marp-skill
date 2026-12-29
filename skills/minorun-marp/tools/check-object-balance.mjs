#!/usr/bin/env node
// 本文の流れに置いた「物」（画像・引用の窓・吹き出し・表・箱）と、その前後の文字との余白の釣り合いを測る。
// 吹き出し（.bubble.tail-l / tail-r / tail-d）と、それが指す画像の間が離れすぎ・近すぎでないかも測る。
//
//   node tools/check-object-balance.mjs deck.md [--all] [--theme path/to/theme.css]
//
// 判定（1280×720 換算の px）:
//   OBJ-TIGHT   物と前後の文字の間が 36px 未満（段落どうしは約1行空くのに、物の前後だけ詰まる）
//   OBJ-UNEVEN  物の上と下の余白の差が 16px を超える（上だけ・下だけ詰まって見える）
//   BOTTOM-NEAR 中身の下端が、テーマの下の余白の8割より下まで入り込んでいる（minorun-glass だけ。下の余白が広いテーマでは、32px の基準だと画像が下端に迫って見えるページを通してしまう）
//   BUBBLE-FAR  吹き出しの本体と、指している画像の端が 64px より離れている（何を指すか分からない）
//   BUBBLE-NEAR 吹き出しの本体と画像の端が 48px 未満（しっぽの先が画像にくっついて見える）
//
// 文字の位置は段落の箱ではなく文字そのもの（Range の矩形）で測る。行の高さの上下の余りを含めると、
// 見た目より余白が広く出て詰まりを見逃す。
// テーマは原稿の theme: から、このスクリプトの隣の ../theme/<名前>.css を引く。別の場所なら --theme で渡す。
import { execFileSync, execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

// puppeteer-core は marp-cli に同梱されているものを借りる。場所が違うときは MARP_NODE_MODULES で指定する
const globalRoot = process.env.MARP_NODE_MODULES
  || path.join(execSync('npm root -g').toString().trim(), '@marp-team/marp-cli/node_modules/');
const require = createRequire(globalRoot.endsWith('/') ? globalRoot : globalRoot + '/');
const puppeteer = require('puppeteer-core');
const CHROME = process.env.CHROME_PATH || (process.platform === 'darwin'
  ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
  : process.platform === 'win32'
    ? 'C:/Program Files/Google/Chrome/Application/chrome.exe'
    : '/usr/bin/google-chrome');

const args = process.argv.slice(2);
const showAll = args.includes('--all');
const themeAt = args.indexOf('--theme');
const deckArg = args.find((a, i) => !a.startsWith('--') && i !== themeAt + 1 || (themeAt < 0 && !a.startsWith('--')));
if (!deckArg) { console.error('使い方: node tools/check-object-balance.mjs deck.md [--all] [--theme theme.css]'); process.exit(2); }
const deck = path.resolve(deckArg);
const here = path.dirname(fileURLToPath(import.meta.url));
const themeName = (fs.readFileSync(deck, 'utf8').match(/^theme:\s*(\S+)/m) || [])[1];
const themeCss = themeAt >= 0 ? path.resolve(args[themeAt + 1]) : path.join(here, '..', 'theme', `${themeName}.css`);
if (!fs.existsSync(themeCss)) { console.error(`テーマが見つからない: ${themeCss}（--theme で指定する）`); process.exit(2); }

// 画像の相対パスを解決させるため、HTML はデッキと同じフォルダへ書き出し、終わったら消す
const html = path.join(path.dirname(deck), `.objbal-${process.pid}.html`);
process.on('exit', () => { try { fs.unlinkSync(html); } catch {} });
execFileSync('marp', ['--no-stdin', '--html', '--theme', themeCss, '--allow-local-files', deck, '-o', html], { stdio: 'ignore' });

const browser = await puppeteer.launch({ executablePath: CHROME, headless: true, args: ['--allow-file-access-from-files'] });
const page = await browser.newPage();
await page.setViewport({ width: 1280, height: 720 });
await page.goto('file://' + html, { waitUntil: 'networkidle0' });
const broken = await page.evaluate(() => [...document.images].filter((m) => !m.naturalWidth).map((m) => m.getAttribute('src')));
if (broken.length) { console.log('画像が読めない:', broken.join(', ')); await browser.close(); process.exit(2); }

const results = await page.evaluate((glass) => {
  const out = [];
  const secs = [...document.querySelectorAll('section[id]')];
  const textRect = (el) => {
    const r = document.createRange(); r.selectNodeContents(el);
    const rs = [...r.getClientRects()].filter((x) => x.width > 1 && x.height > 1);
    if (!rs.length) return el.getBoundingClientRect();
    return { top: Math.min(...rs.map((x) => x.top)), bottom: Math.max(...rs.map((x) => x.bottom)) };
  };
  secs.forEach((sec, i) => {
    const sr = sec.getBoundingClientRect(); const k = sr.width / 1280;
    const flow = [...sec.children].filter((c) => {
      const cs = getComputedStyle(c);
      if (cs.position === 'absolute' || cs.position === 'fixed' || cs.display === 'none') return false;
      if (['STYLE', 'HEADER', 'FOOTER', 'SCRIPT'].includes(c.tagName)) return false;
      if (c.tagName === 'H1' || c.tagName === 'H2') return true;
      return c.getBoundingClientRect().height > 2;
    });
    const isText = (c) => /^(P|H[1-6]|UL|OL)$/.test(c.tagName) && !c.querySelector('img');
    const box = (c) => (isText(c) ? textRect(c) : c.getBoundingClientRect());
    flow.forEach((c, j) => {
      if (isText(c) || c.tagName === 'H1') return;
      const me = box(c);
      const prev = flow[j - 1]; const next = flow[j + 1];
      const up = prev && isText(prev) && prev.tagName !== 'H1' ? (me.top - box(prev).bottom) / k : null;
      const down = next && isText(next) ? (box(next).top - me.bottom) / k : null;
      const label = (c.className || c.tagName).toString().slice(0, 24);
      out.push({ page: i + 1, kind: 'obj', label, up, down });
    });
    // 中身がページの下端・右端からはみ出していないか。下端・右端から 32px 以内に入った物も止める
    flow.forEach((c) => {
      if (c.tagName === 'H1' || c.tagName === 'H2') return;
      const r = c.getBoundingClientRect();
      const bottom = (sr.bottom - r.bottom) / k; const right = (sr.right - r.right) / k;
      if (bottom < 32 || right < 32) {
        out.push({ page: i + 1, kind: 'over', label: (c.className || c.tagName).toString().slice(0, 24), bottom, right });
      } else if (glass && !/crosshead|top|end|profile/.test(sec.className)) {
        const pad = parseFloat(getComputedStyle(sec).paddingBottom) || 0;
        if (bottom < pad * 0.8) out.push({ page: i + 1, kind: 'low', label: (c.className || c.tagName).toString().slice(0, 24), bottom, need: pad * 0.8 });
      }
    });
    // 文字が挿絵（img.ill）に重なっていないか。高さの重なる行と挿絵の横の間が 24px 未満なら止める
    sec.querySelectorAll('img.ill').forEach((m) => {
      const ir = m.getBoundingClientRect();
      sec.querySelectorAll('p, li, h1, td').forEach((t) => {
        const rg = document.createRange(); rg.selectNodeContents(t);
        [...rg.getClientRects()].filter((x) => x.width > 1).forEach((x) => {
          const gapX = Math.max(ir.left - x.right, x.left - ir.right) / k; const overY = x.bottom > ir.top && x.top < ir.bottom;
          if (overY && gapX < 24) out.push({ page: i + 1, kind: 'ill', gap: gapX, text: (t.textContent || '').trim().slice(0, 16) });
        });
      });
    });
    const imgs = [...sec.querySelectorAll('img')].map((m) => m.getBoundingClientRect()).filter((r) => r.width > 120);
    sec.querySelectorAll('.bubble.tail-l, .bubble.tail-r, .bubble.tail-d').forEach((b) => {
      const br = b.getBoundingClientRect(); const left = b.classList.contains('tail-l');
      const down = b.classList.contains('tail-d'); // しっぽを下辺へ回して真下の画像を指す吹き出しは、縦の距離を測る
      let best = null;
      imgs.forEach((r) => {
        let gap;
        if (down) {
          if (r.right < br.left || r.left > br.right) return;
          gap = r.top - br.bottom;
        } else {
          if (r.bottom < br.top || r.top > br.bottom) return;
          gap = left ? br.left - r.right : r.left - br.right;
        }
        if (gap > -5 && (best === null || gap < best)) best = gap;
      });
      if (best !== null) out.push({ page: i + 1, kind: 'bubble', gap: best / k });
    });
  });
  return out;
}, (themeName || '').startsWith('minorun-glass'));
await browser.close();

let ng = 0;
for (const r of results) {
  const flags = [];
  if (r.kind === 'ill') {
    flags.push('ILL-OVERLAP');
  } else if (r.kind === 'low') {
    flags.push('BOTTOM-NEAR');
  } else if (r.kind === 'over') {
    flags.push(r.bottom < 0 || r.right < 0 ? 'OVERFLOW' : 'EDGE-NEAR');
  } else if (r.kind === 'obj') {
    if (r.up !== null && r.up < 36) flags.push('OBJ-TIGHT(上)');
    if (r.down !== null && r.down < 36) flags.push('OBJ-TIGHT(下)');
    if (r.up !== null && r.down !== null && Math.abs(r.up - r.down) > 16) flags.push('OBJ-UNEVEN');
  } else if (r.gap > 64) flags.push('BUBBLE-FAR');
  else if (r.gap < 48) flags.push('BUBBLE-NEAR');
  if (flags.length) ng++;
  if (flags.length || showAll) {
    const d = r.kind === 'low' ? `${r.label} 下端まで=${r.bottom.toFixed(0)}px（${r.need.toFixed(0)}px以上）。画像や図の高さを下げる` : r.kind === 'ill' ? `「${r.text}」と挿絵の横の間 ${r.gap.toFixed(0)}px（24px以上）` : r.kind === 'over' ? `${r.label} 下端まで=${r.bottom.toFixed(0)} 右端まで=${r.right.toFixed(0)}` : r.kind === 'obj'
      ? `${r.label} 上=${r.up === null ? '-' : r.up.toFixed(0)} 下=${r.down === null ? '-' : r.down.toFixed(0)}`
      : `吹き出し→画像 ${r.gap.toFixed(0)}px`;
    console.log(`p${r.page}: ${flags.join(' ') || 'ok'}  ${d}`);
  }
}
console.log(ng ? `NG ${ng}件` : 'OK');
process.exit(ng ? 1 : 0);
