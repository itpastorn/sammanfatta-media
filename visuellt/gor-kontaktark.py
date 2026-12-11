# Gör kontaktark (rutnät med tidsstämplar) för varje video i video/.
# En bildruta var 20:e sekund, 4 kolumner x 5 rader = 20 rutor per ark (6 min 40 s per ark).
# Kör: python -I -X utf8 gor-kontaktark.py [nummer ...]
import subprocess, sys, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BAS = Path(__file__).resolve().parent
VIDEO, ARK, TMP = BAS / "video", BAS / "kontaktark", BAS / "tmp-rutor"
STEG, KOL, RAD, BREDD = 20, 4, 5, 400

def tid(s):
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"

def gor(video: Path):
    nr = video.name[:2]
    ut = ARK / nr
    if (ut / "klar.txt").exists():
        print(nr, "redan klar"); return
    ut.mkdir(parents=True, exist_ok=True)
    tmp = TMP / nr
    shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-vf",
                    f"fps=1/{STEG},scale={BREDD}:-2", "-q:v", "4", str(tmp / "r%05d.jpg")], check=True)
    rutor = sorted(tmp.glob("r*.jpg"))
    try:
        font = ImageFont.truetype("arial.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    per = KOL * RAD
    for a in range(0, len(rutor), per):
        grupp = rutor[a:a + per]
        w, h = Image.open(grupp[0]).size
        ark = Image.new("RGB", (KOL * w, RAD * h), "black")
        d = ImageDraw.Draw(ark)
        for i, f in enumerate(grupp):
            x, y = (i % KOL) * w, (i // KOL) * h
            ark.paste(Image.open(f), (x, y))
            t = tid((a + i) * STEG)  # rutan r00001 = 0 s
            d.rectangle([x, y, x + 92, y + 24], fill="black")
            d.text((x + 4, y + 2), t, fill="yellow", font=font)
        start = a * STEG
        ark.save(ut / f"ark-{nr}-{start // 60:03d}min.jpg", quality=80)
    (ut / "klar.txt").write_text(f"{len(rutor)} rutor\n", encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    print(nr, len(rutor), "rutor,", -(-len(rutor) // per), "ark")

if __name__ == "__main__":
    val = set(sys.argv[1:])
    for v in sorted(VIDEO.glob("*.*")):
        if v.suffix.lower() not in (".mp4", ".webm", ".mkv") or ".part" in v.name:
            continue
        if val and v.name[:2] not in val:
            continue
        gor(v)
