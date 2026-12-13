"""Generate a 5–10 minute SHADOW FILES stickman mystery motion-comic."""
import json, os, re, subprocess, sys
from pathlib import Path

# The workflow launches this file from shadow_files/, so expose the repository root
# to Python before importing the existing root-level pipeline modules.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

os.environ["VIDEO_FORMAT"] = "landscape"
os.environ["CONTENT_MODE"] = "facts"
os.environ["IMAGE_STYLE"] = (
    "minimalist 2D cinematic stickman mystery animation, dark navy environment, "
    "white circular-headed stickman characters, cyan accents, dramatic blue lighting, "
    "atmospheric fog, high contrast, widescreen 16:9"
)
os.environ.setdefault("VOICE", "en-US-AndrewNeural")
os.environ.setdefault("VOICE_RATE", "+0%")
os.environ.setdefault("AMBIENT_MUSIC", "on")
os.environ.setdefault("MUSIC_DIR", "music")

import main
import render

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "shadow-files"
OUT.mkdir(parents=True, exist_ok=True)
DEFAULT_TITLE = "The Room That Wasn't There"
SCENE_COUNT, CHUNK_SIZE = 36, 18
NOX_STYLE = (
    "NOX must look consistent: minimalist black stickman body, perfectly round "
    "white head, two tiny cyan glowing eyes, dark navy detective coat, small glowing "
    "cyan pendant at chest, thin simple limbs, consistent proportions. Cinematic 2D "
    "animation, dark navy palette, cyan highlights, 16:9. No text or watermark."
)

def ffmpeg(args):
    subprocess.run(args, check=True)

def create_script(title):
    prompt = f"""
Write an original English mystery story for SHADOW FILES, a cinematic stickman
YouTube channel. Episode title: "{title}". Target duration 6–8 minutes.
Return exactly {SCENE_COUNT} scenes, each with 25–35 spoken words, about
900–1,200 words total. Start with a gripping hook, build suspense through clues,
include a logical surprising twist near the ending, and finish with an unsettling
but satisfying final image. NOX is the recurring investigator. No gore or explicit
content. All events and characters must be original. Each image_prompt describes
one concrete visual moment and preserves scene continuity.
NOX design: thin black stickman body, round white head, two tiny cyan eyes,
dark navy detective coat and small cyan pendant.
Return ONLY JSON:
{{"title":"...","logline":"...","description":"...","scenes":[{{"narration":"...","image_prompt":"..."}}]}}
"""
    return main.gemini_json(prompt)

def run():
    title = re.sub(r"[^A-Za-z0-9 ,:'!?-]", "", os.getenv("EPISODE_TITLE", DEFAULT_TITLE))[:100]
    script = create_script(title or DEFAULT_TITLE)
    scenes = script.get("scenes", [])
    if len(scenes) != SCENE_COUNT:
        raise RuntimeError(f"Expected {SCENE_COUNT} scenes, got {len(scenes)}.")
    prepared = []
    for i, scene in enumerate(scenes, 1):
        narration = str(scene.get("narration", "")).strip()
        prompt = str(scene.get("image_prompt", "")).strip()
        words = len(narration.split())
        if not prompt or not 20 <= words <= 45:
            raise RuntimeError(f"Scene {i}: invalid image prompt or narration length ({words} words).")
        prepared.append({"narration": narration, "image_prompt": f"{prompt}. {NOX_STYLE}"})
    script["scenes"] = prepared
    script["title"] = script.get("title") or title
    (OUT / "script.json").write_text(json.dumps(script, ensure_ascii=False, indent=2), encoding="utf-8")

    ref_prompt = (
        "Character reference sheet for NOX, minimalist stickman detective, round white "
        "head, tiny cyan eyes, thin black limbs, dark navy detective coat, small cyan "
        "pendant, front and three-quarter views, dark navy studio background, cyan rim "
        "lighting, clean 2D animation, no text."
    )
    render.fetch_image(ref_prompt, str(OUT / "nox-reference.jpg"), 17001)
    render.MUSIC_DIR = str(ROOT / "music")

    parts = []
    for start in range(0, len(prepared), CHUNK_SIZE):
        subset = prepared[start:start + CHUNK_SIZE]
        print(f"Rendering scenes {start + 1}–{start + len(subset)} / {len(prepared)}")
        data = render.render({"voice": os.environ["VOICE"], "scenes": subset})
        part = OUT / f"part_{start // CHUNK_SIZE + 1:02d}.mp4"
        part.write_bytes(data)
        parts.append(part)

    listing = OUT / "parts.txt"
    listing.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in parts), encoding="utf-8")
    video = OUT / "shadow-files-episode-001.mp4"
    ffmpeg(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-ar", "44100", "-ac", "2", str(video)])
    seconds = render.duration(str(video))
    print(f"Rendered duration: {seconds:.1f} seconds")
    if not 300 <= seconds <= 600:
        raise RuntimeError(f"Expected a 5–10 minute video, got {seconds:.1f} seconds.")

    thumb = OUT / "thumbnail.jpg"
    ffmpeg(["ffmpeg", "-y", "-ss", "3", "-i", str(video), "-frames:v", "1",
            "-vf", "scale=1280:720,drawbox=x=0:y=470:w=1280:h=250:color=black@0.60:t=fill,"
            "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:"
            "text='THE ROOM THAT WASNT THERE':fontcolor=white:fontsize=52:borderw=3:"
            "bordercolor=black:x=(w-text_w)/2:y=535", "-q:v", "2", str(thumb)])
    metadata = {
        "channel": "SHADOW FILES",
        "title": script["title"] + " | A Stickman Mystery Story",
        "description": script.get("description", "") + "\n\nWelcome to SHADOW FILES — every shadow hides a story.\n#Stickman #MysteryStory #Animation #ShadowFiles",
        "format": "16:9",
        "duration_seconds": round(seconds, 1),
        "publishing": "Manual upload; this workflow does not publish to YouTube."
    }
    (OUT / "youtube-metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"SUCCESS: {video}")

if __name__ == "__main__":
    run()
