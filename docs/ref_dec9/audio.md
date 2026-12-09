# Audio + pacing report (reference A = medieval levels, B = army mission)

Method: ffmpeg ebur128/silencedetect/spectrograms, librosa pyin (F0), voice-band (300-3000 Hz) syllable-nuclei count, HPSS onsets, high-band (>4 kHz) energy at detected cuts. I could not listen to the audio, so the voice-style and SFX guesses come from the numbers and the matching frames.

## 1. Voice
| | A (quality bar) | B (army) | Ours (cycle01, Kokoro am_liam, tempo 1.12, pitch +4.5) |
|---|---|---|---|
| Sex | male, pitched up | male, pitched up a bit more | male, pitched up |
| F0 median | ~163 Hz (p10 122, p90 250) | ~176 Hz (wider range, more "acted") | ~158 Hz |
| Rate | 4.7 syllables/s (~3.3 words/s, ~200 wpm) | 4.8 syl/s (~3.4 w/s) | 4.6 syl/s |
| Pauses > 0.1 s (at -25 dB) | **2 in 93 s** (0.23-0.28 s) | 13 in 54 s, mean 0.14 s, max 0.23 s | ~0.15 s pad + an inner gap on EVERY line (45 lines = 45+ pauses) |
| Loudness range | LRA 2.0 LU (heavily compressed, flat) | LRA 2.4 LU | not measured |

- Style: a fast, upbeat YouTube story narrator speaking in the first person ("I looked through my binoculars", "I am"). The voice is very even and almost never breathes, which points to a TTS voice (ElevenLabs-type) put through a strong compressor. There is no whisper and no slowing down; the energy stays the same from start to end.
- Compared with ours: **pitch and syllable rate already match A** (158 vs 163 Hz, 4.6 vs 4.7 syl/s). The real gap is **flow**: the references keep talking without breaks (one take, sentences run straight into each other), while ours stops briefly on every line because each line is its own clip plus a pad. B is a little higher (+~1 semitone over ours) and more expressive: the pitch range is wider and the dialogue lines are acted, for example "don't cross, it's a trap!" and "hold up".

## 2. Music
- **A:** a music bed plays the whole time and sits close to the voice. The voice-band dynamic range is only ~15.6 dB (B's is 34 dB), so the bed is about **-10 to -13 dB under the voice peaks** and fills the mids.
  - The spectrogram shows sustained tonal lines at ~400-700 Hz and a pulse near 108 BPM, which reads as a light fantasy/adventure loop (pads and plucks). The bed never stops and has no build at story beats.
  - The one break is a hard near-silence at **63.2-65.5 s**, the cut into the in-video sponsor card (FLASHLOOP.AI). After it the same bed comes back.
- **B:** a steady kick/sub-bass pulse every ~0.77 s (**~78 BPM**) runs from 0 to 50 s, the same bar the whole time. That is a tense, minimal military/trap suspense beat that lives mostly below 150 Hz (low band median -20 dB, louder than A's -35 dB). The voice band stays clean (bed about -20 dB or more under the voice in the mids).
  - **Change at the twist:** at ~50.5 s ("I am", the reveal) it cuts to a meme outro: a loud bass-boosted boom/drop with dense mids (the sub band goes white in the spectrogram), over a sunglasses kid and a Lamborghini. Peak -1.4 dBFS there, louder than the rest.
- Lesson: the music does not follow the story beat by beat. One loop carries the whole video and there is ONE hard change at the twist (B) or at the ad break (A).

## 3. SFX / transients
- Onset peaks: A 68 strong percussive events (0.07, 4.76, 13.26, 16.72, 26.35, 33.20, 48.34, 72.19, 84.29, 91.18 ...); B 39 (4.39, 9.75, 12.70, 22.04, 30.70, 38.15, 46.56, 49.11 ...). On the frames almost all of them land on **hard consonants of the narration or the music pulse**, not on clear on-screen actions. Examples: "strong", "town" and "Level 999" in A; "binoculars", "snapped", "I am" in B.
- **No whoosh on cuts in either video:** the high-band (>4 kHz) rise at the ~54 cuts in A is 10.2 dB, the same as at random times (10.3); in B it is 8.0 vs 11.0. The cuts are clean.
- Likely SFX, judged from the frames:
  - **A:** a big impact or boom on frame 0 (the low end saturates at 0-1 s, the hook). There may be a soft shimmer under the swirling magic auras (the "Level N" glow rings), but it is buried in the bed.
  - **B:** the drop/boom at 50.5 s. Faint, if any: radio click/static under the walkie-talkie close-up (5-7 s), a snap at "snapped" (~12.7 s), gear rustle. These are not separable from the beat.
- Conclusion: in both videos the **voice + one music loop do ~95% of the work**. SFX are sparse: one hit on the hook, one big drop at the twist.

## 4. Loudness
| | Integrated | True peak | LRA |
|---|---|---|---|
| A | -17.3 LUFS | -3.0 dBFS | 2.0 LU |
| B | -17.1 LUFS | -1.4 dBFS | 2.4 LU |
(The re-encode may have shifted these by ~1 dB; Shorts usually go up at -14 LUFS and the platform turns them down.)

## 5. Mix recipe for bt_post.py
- **Voice:**
  - Target ~-16 LUFS for the voice stem, final mix **-14 to -15 LUFS integrated**, true peak <= -1.0 dBTP, LRA <= 3 (compressor 3:1, ~-20 dB threshold, then a limiter).
- **Flow (biggest change):**
  - Story `pad` 0.15 -> **0.04-0.06**, inner silence stop_duration 0.12 -> **0.06**.
  - Or generate the narration as ONE continuous take and split it by word times. Target: no pauses > 0.25 s except one dramatic beat before the twist.
  - Keep pitch +4.5 and tempo 1.12 for the legend series. For the army series try **+5.5 semitones, tempo 1.15** and act the dialogue lines in quotes (shouted "hold up!", radio-filtered lines; see below).
- **Music:**
  - One loop for the whole video at **-11 dB under the voice** (A-style bed), with sidechain ducking **-4 dB**, attack 20 ms, release 250 ms, 1 s fade-in.
  - **One hard change at the twist:** 0.3-0.5 s of near-silence (or a riser), then a bass drop or a new track.
  - Army: a ~75-85 BPM tense drum/sub loop that stays out of the voice band (high-pass the music's mids or EQ -4 dB at 1-3 kHz).
- **Whoosh on cuts: OFF by default.** Neither reference uses them, and a whoosh every 1.7 s gets tiring. Use one only on sky-drops and big transitions (at most 1 per 15 s).
- **SFX density:**
  - 1 hit on frame 0 (boom/impact), 1 big drop at the twist, and **2-3 diegetic SFX per 10 s** tied to what is on screen (radio squelch when the radio is shown, footsteps on gravel when walking, binocular zoom on the binocular insert).
  - SFX at -6 to -10 dB under the voice, except the hook hit and the drop (at voice level).
  - Radio dialogue: band-pass 300-3400 Hz + light distortion + a squelch at the start and end of each radio line.
- **Sound files to get for the army series** (CC0/Pixabay; the workspace can't reach these sites, so download through GitHub Actions or the user's Chrome, save in `$BT_ASSETS/sfx/army/`):
  1. radio_squelch_in.wav / radio_squelch_out.wav (walkie push-to-talk beep + click)
  2. radio_static_loop.wav (low hiss under radio lines)
  3. walkie_talkie_chatter.wav (garbled background comms)
  4. helicopter_flyby.wav + helicopter_loop.wav
  5. train_pass.wav, train_horn.wav, station_ambience.wav (railway station)
  6. footsteps_gravel_squad.wav (several men) + footsteps_gravel_single.wav
  7. footsteps_concrete_tunnel.wav (with echo)
  8. wind_mountain_loop.wav
  9. explosion_distant.wav + explosion_close.wav + debris_fall.wav
  10. birds_forest_loop.wav (calm moments before an ambush)
  11. binoculars_zoom.wav (a short mechanical zoom/whir)
  12. gun_cock_rifle.wav, gun_safety_click.wav, magazine_reload.wav (no gunfire needed for kid-friendly beats; the existing gunshot/machinegun files cover fights)
  13. tunnel_drip_echo_loop.wav (cave/tunnel ambience)
  14. bridge_creak.wav / wood_snap.wav ("snapped"-type beats)
  15. gear_rustle.wav (soldier kit movement)
  16. bass_drop_boom.wav + riser_short.wav (twist moment)
  17. one music loop: tense military drums, ~80 BPM, plus one brighter "victory" loop for the ending
