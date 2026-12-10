"""Перевод сайта на новый домен: python3 switch_domain.py REPO СТАРЫЙ НОВЫЙ  (пример: . evakuator04.com evakuator04.com)
Меняет домен во всех исходниках (кроме kz-proxy и dist), старый оставляет в CORS, пересобирает сайт и проверяет, что в dist не осталось старого домена."""
import sys, pathlib, re, subprocess
R, OLD, NEW = pathlib.Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
EXT = {".py", ".js", ".json", ".html", ".md", ".txt", ".xml", ".css"}
changed = []
for p in R.rglob("*"):
    if not p.is_file() or p.suffix not in EXT: continue
    rel = p.relative_to(R).parts
    if rel[0] in ("dist", "kz-proxy", ".git", "node_modules"): continue
    s = p.read_text(encoding="utf-8")
    if OLD not in s: continue
    s2 = s.replace(OLD, NEW)
    if p.name == "_lib.js" and "const ORIGINS" in s2:   # старые адреса тоже пускаем к API
        s2 = re.sub(r'const ORIGINS = \[([^\]]*)\];', lambda m: 'const ORIGINS = [%s, "https://www.%s", "https://%s", "https://stats.%s"];' % (m.group(1), OLD, OLD, OLD), s2, count=1)
    p.write_text(s2, encoding="utf-8"); changed.append(str(p.relative_to(R)))
print("изменено:", *changed, sep="\n  ")
subprocess.run([sys.executable, "src/build.py"], cwd=R, check=True, stdout=subprocess.DEVNULL)
left = [str(f.relative_to(R)) for f in (R / "dist").rglob("*") if f.is_file() and f.suffix in EXT and OLD in f.read_text(encoding="utf-8", errors="ignore")]
print("в dist старый домен остался в:", left or "нигде")
