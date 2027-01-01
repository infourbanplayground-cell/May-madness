"""HEADLINERS: one night's look, from brand/headliners/looks-src/n<N>.css to looks/n<N>/.

  python3.13 ops/build-headliners-looks.py 1        -> look.css, look.json, band.webp, art.jpg, faces

`&` is [data-night="N"]. The header comment holds the SCOPES: for each, a selector and the
fifteen colour channels. Every token that is built from channels is written out again
inside the scope (a custom property is resolved where it is declared, so setting only
the channel would leave the old colour in place).
"""
import hashlib, importlib.util, json, os, re, shutil, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n = int(sys.argv[1]); B = os.path.join(H, "brand", "headliners")
s = importlib.util.spec_from_file_location("app", os.path.join(H, "build-headliners-app.py")); app = importlib.util.module_from_spec(s); s.loader.exec_module(app); app.theme()
src = open(os.path.join(B, "looks-src", f"n{n}.css")).read(); a, b = src.index("{"), src.index("} */") + 1
sc = json.loads(src[a:b]); css = src[b + 3:]; at = f'[data-night="{n}"]'; out = ""
for v in sc.values():
    sel = v.pop("sel").replace("&", at); out += f"{sel} {{ " + " ".join(f"--c-{k}: {x};" for k, x in v.items()) + app.theme.comp + "\n color: rgb(var(--c-fg)); }\n"
O = os.path.join(B, "looks", f"n{n}"); os.makedirs(O, exist_ok=True)
if "/* use base */" in css: css = open(os.path.join(B, "looks-src", "base.css")).read() + css
css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
# html:not(#mh) carries an id's weight, so a look outranks the season's own shapes in any order
css = re.sub(r"&(?=[.\s>:\[])", "html:not(#mh) " + at, css)
css = re.sub(r"(--mn-font-[a-z]+)", r"\1", css)
open(os.path.join(O, "look.css"), "w").write(out + css)
for f in set(re.findall(r"url\('([\w-]+)\.woff2'\)", css)): shutil.copy(os.path.join(H, "brand/themes-vol11/fonts", f + ("" if f.endswith("-arabic") else "-latin") + ".woff2"), os.path.join(O, f + ".woff2"))
P = os.path.join(B, "looks-src", f"n{n}")      # the 3D parts (ops/headliners-sets3d.py), kept as pictures
for f in (os.listdir(P) if os.path.isdir(P) else []): shutil.copy(os.path.join(P, f), os.path.join(O, f))
J = os.path.join(B, "looks-src", f"n{n}.jsx"); js = None      # the night's own objects for the tables and the knockout
if os.path.exists(J):
    js = subprocess.run(["node", "-e", "const fs=require('fs'),vm=require('vm'),c={console};c.window=c;c.self=c;vm.createContext(c);vm.runInContext(fs.readFileSync('ops/vendor/babel-standalone-7.29.12.min.js','utf8'),c);process.stdout.write('(()=>{'+c.Babel.transform(fs.readFileSync(0,'utf8'),{presets:['react'],sourceType:'script',comments:false}).code+'})();')"], input=open(J).read(), capture_output=True, text=True, check=True, cwd=H).stdout
    open(os.path.join(O, "look.js"), "w").write(js)
json.dump({**({"js": hashlib.sha256(js.encode()).hexdigest()[:8]} if js else {}), **({"heads": 1} if "hl-head" in css else {}), **({"big": 1} if "hl-big" in css else {}), **({"prints": 1} if os.path.isdir(os.path.join(O, "p")) else {}), **({"hp": 1} if os.path.isdir(os.path.join(O, "h")) else {})}, open(os.path.join(O, "look.json"), "w"))
subprocess.run(["node", os.path.join(H, "ops", "render-headliners-look-art.mjs"), str(n)], check=True)
print("look", n, {f: os.path.getsize(os.path.join(O, f)) // 1024 for f in sorted(os.listdir(O)) if f != "p"}, "KB")
