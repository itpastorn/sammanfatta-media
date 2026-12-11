import re, sys
src, dst = sys.argv[1], sys.argv[2]
rows = {}
order = []
for line in open(src, encoding="utf-8"):
    m = re.match(r"\((\d\d):(\d\d):(\d\d)\)\s*(.*)", line.strip())
    if not m:
        if order and line.strip():
            rows[order[-1]].append(line.strip())
        continue
    h, mi, s, txt = int(m[1]), int(m[2]), int(m[3]), m[4]
    key = h * 60 + mi
    if key not in rows:
        rows[key] = []
        order.append(key)
    rows[key].append(txt)
with open(dst, "w", encoding="utf-8") as f:
    for k in order:
        f.write("[%d:%02d] %s\n" % (k // 60, k % 60, " ".join(rows[k])))
print(len(order), "rader")
