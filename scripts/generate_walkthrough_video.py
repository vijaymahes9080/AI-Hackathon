"""Generate the 30-second 1920x1080 Walkthrough Video for Team Solve Marker."""

from __future__ import annotations

import asyncio
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"d:\current project\AI")
MANIFEST_PATH = ROOT / "docs" / "video" / "project-manifest.json"
OUT_VIDEO = ROOT / "docs" / "Innodata_Track1_Walkthrough_30s.mp4"
PIPELINE_IMG = ROOT / "docs" / "assets" / "pipeline_overview.png"

W, H = 1920, 1080
FPS = 30

# Clean Light-Theme Studio Palette
BG = (248, 250, 252)
WHITE = (255, 255, 255)
NAVY = (15, 39, 71)
TEAL = (13, 148, 136)
BLUE = (37, 99, 235)
SLATE = (31, 41, 55)
MUTED = (75, 85, 99)
BORDER = (203, 213, 225)
TINT_BLUE = (239, 246, 255)
TINT_TEAL = (240, 253, 250)


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        Path(r"C:\Windows\Fonts") / name,
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"C:\Windows\Fonts\arial.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


F_HERO = load_font("segoeuib.ttf", 64)
F_TITLE = load_font("segoeuib.ttf", 48)
F_HEAD = load_font("segoeuib.ttf", 32)
F_BODY = load_font("segoeui.ttf", 28)
F_SMALL = load_font("segoeui.ttf", 22)
F_MONO = load_font("consola.ttf", 24)
F_SUB = load_font("segoeuib.ttf", 28)


def ease_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def draw_rounded_card(draw: ImageDraw.ImageDraw, xy, fill, outline=BORDER, width=2, radius=20):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def draw_chrome(draw: ImageDraw.ImageDraw, global_t: float, total_t: float, tag: str, title: str, subtitle_text: str):
    # Top accent bar & progress bar
    draw.rectangle([0, 0, W, 10], fill=TEAL)
    prog_w = int(W * min(1.0, global_t / total_t))
    draw.rectangle([0, 10, prog_w, 16], fill=NAVY)

    # Header tag & title
    draw.text((90, 52), tag.upper(), font=F_SMALL, fill=TEAL)
    draw.text((90, 88), title, font=F_TITLE, fill=NAVY)
    draw.line([(90, 158), (W - 90, 158)], fill=BORDER, width=2)

    # Synchronized subtitle bar
    draw_rounded_card(draw, [140, 952, W - 140, 1032], fill=NAVY, outline=NAVY, radius=16)
    bbox = draw.textbbox((0, 0), subtitle_text, font=F_SUB)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, 974), subtitle_text, font=F_SUB, fill=WHITE)


def render_scene_frame(scene_idx: int, local_t: float, scene_dur: float, global_t: float, total_t: float, scene: dict, hero_img: Image.Image | None) -> np.ndarray:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    p = ease_out(min(1.0, local_t / 0.8))

    if scene_idx == 0:
        draw_chrome(draw, global_t, total_t, "Innodata AI Hackathon • Track 1", "Team Solve Marker", scene["narration"])
        y_off = int((1.0 - p) * 40)
        draw_rounded_card(draw, [90, 210 + y_off, W - 90, 480 + y_off], fill=WHITE, outline=TEAL, width=3)
        draw.text((140, 250 + y_off), "Automated Harbor v0.25.x Coding Task Factory", font=F_HERO, fill=NAVY)
        draw.text((140, 345 + y_off), "Verifiable Feature-Development Benchmarks from pallets/click", font=F_HEAD, fill=TEAL)
        draw.text((140, 405 + y_off), "Multi-LLM Router: Claude • OpenAI • Gemini • Ollama • Offline", font=F_BODY, fill=SLATE)

        draw_rounded_card(draw, [90, 530 + y_off, 930, 860 + y_off], fill=TINT_BLUE, outline=BLUE, width=2)
        draw.text((140, 570 + y_off), "Team Name: Solve Marker", font=F_HEAD, fill=NAVY)
        draw.text((140, 635 + y_off), "Leader: Vijay pradhap S", font=F_BODY, fill=SLATE)
        draw.text((140, 690 + y_off), "Members: Maheswari M, Rajeshwari M", font=F_BODY, fill=SLATE)

        draw_rounded_card(draw, [980, 530 + y_off, W - 90, 860 + y_off], fill=TINT_TEAL, outline=TEAL, width=2)
        draw.text((1030, 570 + y_off), "Target Baseline", font=F_HEAD, fill=NAVY)
        draw.text((1030, 635 + y_off), "Repo: pallets/click @ 8.1.8", font=F_BODY, fill=SLATE)
        draw.text((1030, 690 + y_off), "Commit: 934813e4d421071a...", font=F_MONO, fill=TEAL)

    elif scene_idx == 1:
        draw_chrome(draw, global_t, total_t, "01 • Baseline & Static Analysis", scene["title"], scene["narration"])
        draw_rounded_card(draw, [90, 210, 880, 880], fill=WHITE, outline=BORDER, width=2)
        bullets = [
            ("Verified Commit Pin", "Clones pallets/click @ tag 8.1.8 (40-char SHA)"),
            ("AST Symbol Indexing", "Extracts public classes & functions across src/click/"),
            ("Regression Inventory", "Collects pass_to_pass pytest node IDs"),
            ("Zero Leakage Spec", "instruction.md hides reference patches completely"),
        ]
        for i, (bh, bb) in enumerate(bullets):
            if local_t >= i * 0.6:
                yy = 250 + i * 150
                draw.rectangle([130, yy + 6, 142, yy + 96], fill=TEAL if i % 2 == 0 else BLUE)
                draw.text((168, yy), bh, font=F_HEAD, fill=NAVY)
                draw.text((168, yy + 46), bb, font=F_SMALL, fill=SLATE)
        if hero_img is not None:
            draw_rounded_card(draw, [930, 210, W - 90, 880], fill=WHITE, outline=TEAL, width=2)
            resized = hero_img.resize((840, 472), Image.Resampling.LANCZOS)
            img.paste(resized, (960, 305))

    elif scene_idx == 2:
        draw_chrome(draw, global_t, total_t, "02 • 5-Axis Task Synthesis", scene["title"], scene["narration"])
        axes = [
            ("01 • Parameter Resolution", "Multi-prefix auto_envvar_prefix fallback"),
            ("02 • Custom ParamType", "click.DelimitedList typed list parser"),
            ("03 • Command Routing", "click.Group.add_alias subcommand routing"),
            ("04 • Output Formatting", "HelpFormatter.get_structured_sections()"),
            ("05 • Lifecycle Hooks", "Context.call_on_error() exception hook"),
        ]
        for i, (at, ab) in enumerate(axes):
            if local_t >= i * 0.55:
                yy = 205 + i * 136
                draw_rounded_card(draw, [90, yy, 1180, yy + 114], fill=WHITE, outline=TEAL if i % 2 == 0 else BLUE, width=2)
                draw.text((130, yy + 18), at, font=F_HEAD, fill=NAVY)
                draw.text((130, yy + 62), ab, font=F_BODY, fill=SLATE)
        draw_rounded_card(draw, [1230, 205, W - 90, 870], fill=TINT_BLUE, outline=BLUE, width=2)
        draw.text((1275, 245), "Multi-LLM Router", font=F_HEAD, fill=NAVY)
        for j, prov in enumerate(["Anthropic Claude", "OpenAI GPT", "Google Gemini", "Local Ollama", "Offline AST Mode"]):
            draw_rounded_card(draw, [1275, 320 + j * 100, W - 135, 395 + j * 100], fill=WHITE, outline=TEAL, width=2, radius=12)
            draw.text((1310, 340 + j * 100), prov, font=F_BODY, fill=SLATE)

    elif scene_idx == 3:
        draw_chrome(draw, global_t, total_t, "03 • Automated Verification", scene["title"], scene["narration"])
        draw_rounded_card(draw, [90, 205, W - 90, 880], fill=(17, 24, 39), outline=NAVY, width=3)
        lines = [
            ("$ taskfactory generate --repo-path repos/click --provider offline --count 5 --validate --mutate", (147, 197, 253)),
            ("", WHITE),
            ("[PASS] task_01_multi_auto_envvar_prefix : nop=0.0 | oracle=1.0 | mut=True", (52, 211, 153)),
            ("[PASS] task_02_delimited_list_param_type : nop=0.0 | oracle=1.0 | mut=True", (52, 211, 153)),
            ("[PASS] task_03_group_command_aliases     : nop=0.0 | oracle=1.0 | mut=True", (52, 211, 153)),
            ("[PASS] task_04_structured_help_formatter : nop=0.0 | oracle=1.0 | mut=True", (52, 211, 153)),
            ("[PASS] task_05_context_error_hook        : nop=0.0 | oracle=1.0 | mut=True", (52, 211, 153)),
            ("", WHITE),
            ("[REPORT] Unit Tests: 3 passed | Harbor Packages: 5/5 Verified (100%)", (250, 204, 21)),
        ]
        for i, (line_txt, col) in enumerate(lines):
            if local_t >= i * 0.45 and line_txt:
                draw.text((140, 250 + i * 64), line_txt, font=F_MONO, fill=col)

    else:
        draw_chrome(draw, global_t, total_t, "04 • Submission Ready", scene["title"], scene["narration"])
        draw_rounded_card(draw, [90, 220, W - 90, 560], fill=WHITE, outline=TEAL, width=3)
        draw.text((140, 270), "GitHub Repository", font=F_HEAD, fill=TEAL)
        draw.text((140, 330), "https://github.com/vijaymahes9080/AI-Hackathon", font=F_TITLE, fill=NAVY)
        draw.text((140, 420), "Includes: taskfactory CLI • 5 Harbor v0.25.x Packages • Validation Logs • Technical Report", font=F_BODY, fill=SLATE)

        draw_rounded_card(draw, [90, 600, 930, 870], fill=TINT_TEAL, outline=TEAL, width=2)
        draw.text((140, 645), "Round 1 PPTX QA Score", font=F_HEAD, fill=NAVY)
        draw.text((140, 715), "193 / 200  [MASTER+]", font=F_HERO, fill=TEAL)

        draw_rounded_card(draw, [980, 600, W - 90, 870], fill=TINT_BLUE, outline=BLUE, width=2)
        draw.text((1030, 645), "Task Validation Rate", font=F_HEAD, fill=NAVY)
        draw.text((1030, 715), "5 / 5  (100% Pass)", font=F_HERO, fill=BLUE)

    return np.array(img)


async def _synth_edge_tts(text: str, out_mp3: Path) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text, voice="en-US-AndrewNeural", rate="+6%")
    await comm.save(str(out_mp3))


def synth_voiceover(text: str, out_audio: Path) -> Path:
    try:
        asyncio.run(_synth_edge_tts(text, out_audio))
        if out_audio.exists() and out_audio.stat().st_size > 0:
            return out_audio
    except Exception as exc:
        print(f"[WARN] edge-tts failed ({exc}); falling back to Windows SAPI.")
    wav_path = out_audio.with_suffix(".wav")
    ps = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        f"$s.SetOutputToWaveFile('{wav_path}'); "
        f"$s.Speak('{text.replace(chr(39), '')}'); "
        "$s.Dispose()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    return wav_path


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    scenes = manifest["scenes"]
    total_t = float(manifest["duration_sec"])
    hero_img = Image.open(PIPELINE_IMG).convert("RGB") if PIPELINE_IMG.exists() else None

    from moviepy import AudioFileClip, CompositeAudioClip, VideoClip

    with tempfile.TemporaryDirectory(prefix="vid_tts_") as tmp:
        tmp_dir = Path(tmp)
        audio_clips = []
        for idx, sc in enumerate(scenes):
            aud_file = synth_voiceover(sc["narration"], tmp_dir / f"scene_{idx}.mp3")
            clip = AudioFileClip(str(aud_file))
            max_dur = (sc["end_sec"] - sc["start_sec"]) - 0.15
            if clip.duration > max_dur:
                clip = clip.subclipped(0, max_dur)
            audio_clips.append(clip.with_start(sc["start_sec"]))

        mixed_audio = CompositeAudioClip(audio_clips).with_duration(total_t)

        def make_frame(t: float) -> np.ndarray:
            for idx, sc in enumerate(scenes):
                if sc["start_sec"] <= t < sc["end_sec"] or idx == len(scenes) - 1:
                    return render_scene_frame(
                        idx,
                        t - sc["start_sec"],
                        sc["end_sec"] - sc["start_sec"],
                        t,
                        total_t,
                        sc,
                        hero_img,
                    )
            return render_scene_frame(0, 0.0, 5.0, 0.0, total_t, scenes[0], hero_img)

        video = VideoClip(make_frame, duration=total_t).with_audio(mixed_audio)
        OUT_VIDEO.parent.mkdir(parents=True, exist_ok=True)
        video.write_videofile(
            str(OUT_VIDEO),
            fps=FPS,
            codec="libx264",
            audio_codec="aac",
            preset="medium",
            threads=4,
        )
        mixed_audio.close()
        for c in audio_clips:
            c.close()

    print(f"[VIDEO] Generated {OUT_VIDEO} ({OUT_VIDEO.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
