# Kontrollerar citat i en anteckningsfil mot komp-filen för samma lektion.
# Kör: python -I -X utf8 kontrollera-citat.py anteckningar/notes-01-JdzZv-XMXPU.md
# Regler: varje rad med "Citat:" eller "Långt citat:" ska ha minst en [h:mm]-stämpel.
# Citat (inom raka dubbla citattecken) måste finnas ordagrant i texten från stämpelns minut
# till och med två minuter senare (blanktecken och typografiska apostrofer normaliseras).
# "Citat:" högst 25 ord. "Långt citat:" högst 90 ord (bara för påståendena a-e).
import re, sys
from pathlib import Path

BAS = Path(__file__).resolve().parent
notes = Path(sys.argv[1])
m = re.search(r"notes-(\d\d)-(.+)\.md$", notes.name)
nr, vid = m.group(1), m.group(2)
komp = (BAS / "komp" / f"komp-{nr}-{vid}.txt").read_text(encoding="utf-8").splitlines()

def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = s.replace("–", "-").replace("—", "-")
    return re.sub(r"\s+", " ", s).strip().lower()

minuter = {}
ordning = []
for rad in komp:
    mm = re.match(r"\[(\d+):(\d\d)\]\s?(.*)", rad)
    if mm:
        k = int(mm.group(1)) * 60 + int(mm.group(2))
        minuter[k] = mm.group(3); ordning.append(k)

def fonster(k):
    return norm(" ".join(minuter.get(x, "") for x in range(k, k + 3)))

n = fel = 0
for i, rad in enumerate(notes.read_text(encoding="utf-8").splitlines(), 1):
    for etikett, maxord in (("Långt citat:", 90), ("Citat:", 25)):
        if etikett not in rad:
            continue
        stamplar = [int(a) * 60 + int(b) for a, b in re.findall(r"\[(\d+):(\d\d)(?::\d\d)?\]", rad)]
        delen = rad.split(etikett, 1)[1]
        for q in re.findall(r'"([^"]+)"', delen):
            n += 1
            antal = len(q.split())
            if antal > maxord:
                fel += 1; print(f"RAD {i}: för långt ({antal} ord): {q[:60]}…"); continue
            if "..." in q or "…" in q:
                fel += 1; print(f"RAD {i}: utelämningstecken i citat: {q[:60]}…"); continue
            if not any(norm(q) in fonster(k) for k in stamplar):
                hitt = [f"{k // 60}:{k % 60:02d}" for k in ordning if norm(q) in fonster(k)]
                fel += 1; print(f"RAD {i}: MISS {stamplar and [f'{k//60}:{k%60:02d}' for k in stamplar]} -> finns vid {hitt[:3] or 'INGENSTANS'}: {q[:80]}")
        break
print(f"{notes.name}: {n} citat, {fel} fel")
