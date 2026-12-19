# stick-couple-2d (WIP, Dec 16 2026)
"Before marriage vs After marriage" style (user reference: AI image-to-video meme): white round heads with thick black
outline, detailed eyes (heavy lids, brows, lashes for her, bloodshot for shock), thin black limbs, white body for him +
maroon cap, black dress + bun for her. Simple colours: black/white characters, only cap maroon + one orange caption word.
Top label: black rounded box, white Inter. Bottom karaoke: Anton, black stroke, current word orange.
Backgrounds = photoreal empty rooms from Gemini (user makes them from prompts) saved as bg1/bg2/bg3.png; placeholder
drawn room otherwise. `anim.py` draws every frame with cairo and pipes to ffmpeg (fast, CPU). Word timings were read
from the reference's on-screen karaoke (Hugging Face is blocked here, so no whisper models).
