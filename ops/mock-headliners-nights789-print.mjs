// Lamp glow, then the names, printed on nights 7-9: node ops/mock-headliners-nights789-print.mjs <dir> <out>
import { chromium } from "playwright"; import fs from "fs"; import path from "path"; import { execFileSync } from "child_process";
const [D, OUT] = process.argv.slice(2), b64 = f => fs.readFileSync(f).toString("base64"), F = "brand/themes-vol11/fonts/";
execFileSync("python3.13", ["-c", `
from PIL import Image, ImageFilter; import numpy as np, sys
D=sys.argv[1]
for k,sat,gain,th,amt in (("pop",1.28,1.1,.9,.25),("funk",1.25,1.12,.86,.3),("stadium",1.22,1.08,.72,.6)):
    a=np.asarray(Image.open(f"{D}/{k}.png").convert("RGB").resize((1080,1921),3)).astype(float)/255*gain; g=a@[.3,.59,.11]; a=(g[...,None]+(a-g[...,None])*sat).clip(0,1)
    hot=np.clip((a.max(-1)-th)/(1-th),0,1)[...,None]*a; f=lambda s:np.asarray(Image.fromarray((hot*255).astype("uint8")).filter(ImageFilter.GaussianBlur(s))).astype(float)/255
    a=1-(1-a)*(1-amt*.5*f(10))*(1-amt*.7*f(48)); Image.fromarray((a.clip(0,1)*255).astype("uint8")).save(f"{D}/{k}-g.jpg",quality=95)`, D]);
const font = (n, f, x = "") => `@font-face{font-family:'${n}';src:url(data:font/woff2;base64,${b64(F + f)});${x}}`;
const G = { A: ["Hassan & Muatasim", "KB7 & Ibrahim", "Riyadh & Talal", "Basil & Abood"], B: ["Mahdi & Ali", "Aamir & Aimen", "Hamza & Mustafa", "Mohammed & Muether"], C: ["Jamal & Faisal", "Faris & Qusai", "Zak & Eathar", "Idrees & Mohammed"], D: ["AlMuntaser & Said", "Mustafa & Hamed", "Said & Mossa", "Bashar & Harith"] };
const W = [3, 2, 1, 0], logo = `data:image/webp;base64,${b64("brand/headliners/logo.webp")}`, K = Object.keys(G);
const at = (x, y, w, h, c, t, st = "") => `<div class="${c}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;${st}">${t}</div>`;
// a thing nearer the lens lands further out: Z = 44 units, 40 px a unit
const far = (v, c, z) => c + (v - c) / (1 - z / 44), can = n => n.split(" & ").map((p, i) => `<span>${i ? "& " : ""}${p}</span>`).join("");
const two = n => n.split(" & ").map((p, i) => `<span>${p}${i ? "" : " &"}</span>`).join(""), wins = w => w === 1 ? "1 win" : w + " wins";
const LOOK = {
  pop: { h: () => at(44, 29, 150, 66, "t", "Pop") + at(196, 45, 172, 44, "s", "Group tables<br>Urban Playground, Muscat") + K.map((g, i) => G[g].map((n, k) => at(far(78 + k * 86.6, 208, 1.9) - 34, far(183 + i * 128, 370, 1.9) - 22, 68, 44, `n f${i}` + (k > 1 ? " out" : ""), can(n)) + at(far(78 + k * 86.6, 208, 1.53) - 38, far(241 + i * 128, 370, 1.53) - 9.5, 76, 19, "p", `<b>${g}${k + 1}</b> ${wins(W[k])}`)).join("")).join("") + `<i class="logo" style="left:42px;top:669px"></i>` + at(296, 668, 70, 38, "date", "Mon 25 Jan<br>5:30 PM"),
    css: `.t{font:400 58px/66px 'Bagel';color:#F0327C}.s{font:700 12.5px/19px 'UI';color:#8A1D4C;text-align:right;align-content:center}.n{font:400 11.8px/14.5px 'Bagel';white-space:nowrap;text-align:center;color:#fff;align-content:center}.n span{display:block}.f1{color:#4A2400}.out{color:#5B4A54}.p{font:700 11.5px/19px 'UI';text-align:center;color:#5B1638}.p b{color:#E0246C}.logo{background:#FFE6EE;width:84px;height:26px}.date{font:700 11.5px/16px 'UI';color:#FFE6EE;align-content:center}` },
  funk: { h: () => at(100, 38, 216, 76, "t", "Funk") + K.map((g, i) => { const x = i % 2 ? 212 : 30, y = i > 1 ? 394 : 212; return at(x + 14, y + 4, 90, 28, "g", "Group " + g) + at(x + 112, y + 4, 56, 28, "w", "Wins") + G[g].map((n, k) => at(x + 13, y + 34 + k * 34, 98, 33, "n" + (k > 1 ? " out" : ""), two(n)) + [0, 1, 2].filter(q => q < W[k]).map(q => at(x + 114 + q * 18, y + 43 + k * 34, 14, 14, "l", "")).join("")).join(""); }).join("") + `<i class="logo" style="left:166px;top:706px"></i>` + at(24, 697, 106, 32, "date", "Wed 27 Jan<br>5:30 PM") + at(286, 697, 106, 32, "date r", "Urban Playground<br>Muscat"),
    css: `.t{font:400 66px/76px 'Shri';text-align:center;color:#F9EBCB}.l{border-radius:50%;background:#FFA51E;mix-blend-mode:multiply;box-shadow:0 0 9px 1px #ffa51e88}.g{font:400 17px/28px 'Shri';color:#F9EBCB}.w{font:700 11.5px/29px 'UI';text-align:center;color:#F9EBCB}.n{font:700 14px/14.6px 'UI';color:#4A1C0C;align-content:center}.n span{display:block}.out{color:#8B6A52}.logo{background:#F9EBCB;width:84px;height:26px}.date{font:700 11px/15px 'UI';color:#4A1C0C;background:#F9EBCB;border-radius:6px;padding:1px 0;text-align:center}` },
  stadium: { h: () => K.map((g, i) => { const x = i % 2 ? 212 : 28, y = i > 1 ? 428 : 211; return at(x + 12, y + 4, 110, 34, "g", "Group " + g) + at(x + 134, y + 4, 40, 34, "w", "Wins") + G[g].map((n, k) => at(x + 12, y + 42 + k * 41, 120, 38, "n" + (k > 1 ? " out" : ""), two(n))).join(""); }).join("") + `<i class="logo" style="left:166px;top:682px"></i>` + at(148, 709, 120, 18, "date", "Double points") + at(20, 686, 66, 34, "date", "Mon 1 Feb<br>5:30 PM") + at(330, 686, 80, 34, "date", "Urban<br>Playground"),
    css: `.g{font:400 21px/35px 'Anton';letter-spacing:.03em;color:#0C2733}.w{font:700 11.5px/35px 'UI';text-align:center;color:#0C2733}.n{font:400 16px/17.4px 'Anton';letter-spacing:.035em;color:#F4F5EE;align-content:center}.n span{display:block}.out{color:#8FA3AB}.logo{background:#fff;width:84px;height:26px}.date{font:700 12px/16px 'UI';color:#fff;text-align:center;text-shadow:0 1px 4px #000}` } };
const b = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium" });
await Promise.all(Object.entries(LOOK).map(async ([k, L], i) => {
  const p = await b.newPage({ viewport: { width: 416, height: 740 }, deviceScaleFactor: 1080 / 416 });
  await p.setContent(`<style>${font("Bagel", "BagelFatOne-latin.woff2") + font("Shri", "Shrikhand-latin.woff2") + font("Anton", "Anton-latin.woff2") + font("UI", "FamiljenGrotesk-latin.woff2", "font-weight:400 700")}
  body{margin:0;width:416px;height:740px;overflow:hidden;position:relative;background:url(data:image/jpeg;base64,${b64(`${D}/${k}-g.jpg`)}) 0 0/416px auto}div,.logo{position:absolute;box-sizing:border-box}.logo{-webkit-mask:url(${logo}) center/contain no-repeat}
  body:after{content:"";position:absolute;inset:0;background:url(data:image/png;base64,${b64(D + "/grain.png")}) 0 0/100%;mix-blend-mode:soft-light;opacity:.3}${L.css}</style>${L.h()}`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(250);
  await p.evaluate(() => document.querySelectorAll(".n span").forEach(e => { const q = document.createRange(); q.selectNodeContents(e); const w = q.getBoundingClientRect().width, m = e.closest(".f0,.f1,.f2,.f3") ? 58 : 1e3; if (w > m) e.style.fontSize = parseFloat(getComputedStyle(e).fontSize) * m / w + "px"; }));
  const bad = await p.evaluate(() => [...document.querySelectorAll("div")].filter(e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect().width > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 6; }).map(e => e.className + ":" + e.textContent)); console.log(k, bad.length ? "SPILLS " + bad.join(" | ") : "ok");
  await p.screenshot({ path: path.join(OUT, `night-${7 + i}-${k}.jpg`), type: "jpeg", quality: 92 });
}));
await b.close();
