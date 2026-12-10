import io, os, re, shutil, subprocess, sys, time
C = os.path.dirname(os.path.abspath(__file__))
rows = []
for line in io.open(os.path.join(C, "questions.md"), encoding="utf-8"):
    m = re.match(r"^\|\s*(\d+)\s*\|\s*`([^`]+)`\s*\|\s*(.+?)\s*\|\s*$", line)
    if m:
        rows.append((int(m.group(1)), m.group(2), m.group(3)))
only = {int(x) for x in sys.argv[1:]}
out = os.path.join(C, "out"); os.makedirs(out, exist_ok=True)
for n, folder, q in rows:
    if only and n not in only:
        continue
    exe = shutil.which("claude")
    base = [exe, "-p", "--add-dir", "D:/Knowledge-OS", "--allowedTools", "Read,Grep,Glob,Skill"]
    cmd = base if n == 13 else base + ["--agent", "marketer"]
    t0 = time.time()
    try:
        r = subprocess.run(cmd, cwd=os.path.join(C, folder), capture_output=True, text=True,
                           encoding="utf-8", timeout=900, input=q)
        text, code = r.stdout + ("\n[stderr]\n" + r.stderr if r.stderr.strip() else ""), r.returncode
    except subprocess.TimeoutExpired:
        text, code = "[timeout 900 s]", -1
    io.open(os.path.join(out, f"{n:02d}.md"), "w", encoding="utf-8").write(
        f"# Случай {n} — {folder}\n\nВопрос: {q}\n\nКоманда: {' '.join(os.path.basename(x) for x in cmd)}…  код {code}, {time.time()-t0:.0f} с\n\n---\n\n{text}\n")
    print(n, code, f"{time.time()-t0:.0f}s", flush=True)
print("done", flush=True)
