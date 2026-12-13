# SHADOW FILES

An isolated long-form mystery video pipeline inside NOVA FACTS. Existing NOVA FACTS
scripts and workflows are not modified.

## First version
- English mystery narration generated with the existing Gemini integration.
- Recurring character NOX: round white head, cyan eyes, dark navy detective coat,
  cyan pendant and minimalist black stickman body.
- Edge TTS narration and AI-generated scene illustrations.
- Existing FFmpeg renderer adds camera movement, transitions, captions and audio.
- Outputs a 16:9 MP4, thumbnail, script and YouTube metadata as a workflow artifact.

Animation note: this first version is a cinematic motion-comic using AI-generated
still scenes with camera moves and transitions. It is not frame-by-frame Pivot
Animator output. The workflow is manual and does not publish to YouTube.

## Run
1. Add GEMINI_API_KEY under Settings → Secrets and variables → Actions.
2. Optional: add POLLINATIONS_API_KEY and Cloudflare credentials if configured.
3. Open Actions → SHADOW FILES — Generate mystery episode.
4. Select Run workflow and enter an episode title.
5. Download the shadow-files-episode-001 artifact.

The workflow reuses main.py and render.py and leaves existing daily and weekly
NOVA FACTS workflows unchanged.
