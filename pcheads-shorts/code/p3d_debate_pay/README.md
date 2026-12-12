# Who Pays on a First Date? (3D debate podcast, Dec 12 2026, 40.0 s)
Built from p3d_debate_cheat (same studio/cast/beat skeleton). Blaze = TEAM GUY PAYS (orange), Bloxy = TEAM SPLIT IT (teal).
New: heart-monitor flatline screen gag (gagDog slot), sweatFlood wet overlay on the scream, contactless-waves screen gag (T.cl), 3 phone inserts with kinds req/jess/bread (PayMe notification + stamp/prop), receipt-torn-in-half wall icon, LIE paper 'PAID WITH: CHARM / BALANCE $0.00'.
Voices: ONE take per character (generations_count 1): Quibble 424 cr, Adam 286 cr. Split: split.py with sb.json/sx.json spans, then sq.py (MAXP=0.42 for joke-pause lines b2,b4,x4,x7, 0.14 for the rest). TEMPO=1.27 python3 lines.py -> 40.0 s.
Run: cat head.js body.js > scene.html; node server.js & ; 3 render jobs (0-400, 400-800, 800-1200) ~6 min; python3 post.py.
