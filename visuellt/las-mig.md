# Visuell genomgång av videor (metod från The Pioneer School, 2026-12)

Sparat från arbetsmappen innan den raderades. Skripten är skrivna för ett enskilt uppdrag och kan behöva anpassas.

- `kompakt.py` — gör transkriptionen till en komp-fil med en rad per minut, `[h:mm] text`.
- `gor-kontaktark.py` — bildrutor (ffmpeg `fps=1/20,scale=400:-2`) till kontaktark 4×5 med tidsstämplar (PIL). Arkens stämplar ligger ca 10 s före videotiden.
- `hd-bild.sh <video-ID> <h:mm:ss> <utfil>` — tar en enskild bildruta i 720p/1080p direkt från YouTube (`yt-dlp -g` + `ffmpeg -ss`), utan att ladda ned videon.
- `kontrollera-citat.py` — kontrollerar `Citat:`-rader i anteckningar mot komp-filerna.
- `instruktion.md` — instruktionen till de läsande underagenterna (tretton rubriker, citatregler, bilduttag).

Videon laddas ned som video-only ≤360p (`yt-dlp -f "bv*[height<=360][ext=mp4]/bv*[height<=360]/b[height<=360]"`) för kontaktarken och raderas efteråt.
