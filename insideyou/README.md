# Inside You (Zack D. Films-style realistic 3D + x-ray anatomy Shorts)

- `chars/<id>.blend`: ready characters (MakeHuman body, clothes, hair, Mixamo-named rig, anatomy fitted inside and bone-parented, x-ray materials). Built by `code/iy_build_char.py` from `cast.json`.
- `anat.blend`: Z-Anatomy / BodyParts3D anatomy (skeleton, viscera, heart). Built by `code/iy_build_anatomy.py`. Kidney, inner ear, brain and genital meshes removed (licence / YouTube).
- `sfx/`: CC0 BigSoundBank sounds (list in `sfx.txt`). `music/`: bed tracks.
- Renders run on Kaggle like the town videos: job story json has `"kind":"insideyou"` and job.json `"extra":["insideyou","mixamo"]`.

Credits for every video description:
- Anatomy: BodyParts3D, The Database Center for Life Science (CC BY-SA 2.1 JP); Z-Anatomy (CC BY-SA 4.0)
- Characters: MakeHuman / MPFB2 assets (CC0)
- Sounds: BigSoundBank (CC0)
