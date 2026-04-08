#!/usr/bin/env python3
"""
Gemini Image Generation - Nano Banana / Nano Banana Pro
Uses the google-genai SDK to generate images via Gemini API.

Models:
  - gemini-2.0-flash-exp (Nano Banana / Flash)  — fast, lower quality
  - gemini-2.5-flash-preview-04-17 (Nano Banana 2) — upgraded Flash
  - gemini-3-pro-image-preview (Nano Banana Pro)   — highest quality, slower

Usage:
  python generate.py --prompt "a cute cat" [--model gemini-2.0-flash-exp] [--output cat.png] [--size 1024x1024]

Environment:
  GEMINI_API_KEY   — required, your Google AI Studio API key

Image generation uses response_mime_type="image/png" with generate_content.
"""

import argparse
import base64
import json
import os
import sys
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Ensure the google-genai package is available
# ---------------------------------------------------------------------------
def ensure_sdk():
    try:
        from google import genai
        return genai
    except ImportError:
        print("[INFO] Installing google-genai SDK ...", file=sys.stderr)
        import subprocess
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-q", "google-genai"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        from google import genai
        return genai

# ---------------------------------------------------------------------------
# Model registry
# ---------------------------------------------------------------------------
MODELS = {
    "flash": "gemini-2.5-flash-image",
    "nano-banana": "gemini-2.5-flash-image",
    "nano-banana-2": "gemini-3.1-flash-image-preview",
    "flash-2": "gemini-3.1-flash-image-preview",
    "pro": "gemini-3-pro-image-preview",
    "nano-banana-pro": "nano-banana-pro-preview",
    "ultra": "imagen-4.0-ultra-generate-001",
    "imagen4": "imagen-4.0-generate-001",
    "imagen-fast": "imagen-4.0-fast-generate-001",
}

SIZE_MAP = {
    "256x256": "256x256",
    "512x512": "512x512",
    "768x768": "768x768",
    "1024x1024": "1024x1024",
    "1536x1536": "1536x1536",
    "2048x2048": "2048x2048",
}

# ---------------------------------------------------------------------------
# Parse aspect ratio string into w,h
# ---------------------------------------------------------------------------
def parse_size(size_str: str):
    """Parse '1024x1024' or '16:9' into (width, height)."""
    if "x" in size_str:
        w, h = size_str.lower().split("x")
        return int(w), int(h)
    # Aspect ratios – pick a reasonable pixel size
    aspect_ratios = {
        "1:1": (1024, 1024),
        "16:9": (1344, 768),
        "9:16": (768, 1344),
        "4:3": (1152, 864),
        "3:4": (864, 1152),
        "3:2": (1200, 800),
        "2:3": (800, 1200),
    }
    return aspect_ratios.get(size_str, (1024, 1024))


def main():
    parser = argparse.ArgumentParser(description="Generate images with Gemini Nano Banana / Pro")
    parser.add_argument("prompt", help="Text prompt for image generation")
    parser.add_argument("--model", "-m", default="nano-banana-2",
                        choices=list(MODELS.keys()),
                        help="Model alias (default: nano-banana-2)")
    parser.add_argument("--output", "-o", default=None,
                        help="Output file path (default: auto-generated)")
    parser.add_argument("--size", "-s", default="1024x1024",
                        help="Size as WxH or aspect ratio like 16:9 (default: 1024x1024)")
    parser.add_argument("--negative-prompt", "-n", default=None,
                        help="Negative prompt (not all models support this)")
    parser.add_argument("--api-key", default=None,
                        help="Gemini API key (or set GEMINI_API_KEY env var)")
    parser.add_argument("--json", action="store_true",
                        help="Output result as JSON to stdout")
    parser.add_argument("--timeout", type=int, default=120,
                        help="Request timeout in seconds (default: 120)")

    args = parser.parse_args()

    # API key
    api_key = args.api_key or os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY is required. Set env var or pass --api-key.", file=sys.stderr)
        sys.exit(1)

    genai = ensure_sdk()
    client = genai.Client(api_key=api_key)

    model_id = MODELS[args.model]

    # Build config
    config = {
        "response_modalities": ["TEXT", "IMAGE"],
    }

    # Output path
    if args.output:
        out_path = Path(args.output)
    else:
        timestamp = int(time.time())
        out_path = Path(f"gemini_{model_id.replace('-', '_')}_{timestamp}.png")

    out_path = out_path.expanduser().resolve()

    # If directory doesn't exist, create it
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print(f"[INFO] Model: {model_id}", file=sys.stderr)
    print(f"[INFO] Prompt: {args.prompt[:100]}{'...' if len(args.prompt) > 100 else ''}", file=sys.stderr)
    print(f"[INFO] Output: {out_path}", file=sys.stderr)
    print("[INFO] Generating...", file=sys.stderr)

    try:
        response = client.models.generate_content(
            model=model_id,
            contents=args.prompt,
            config=config,
        )
    except Exception as e:
        err_msg = str(e)
        # Check for rate limit / quota errors
        if "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg or "quota" in err_msg.lower():
            print(f"ERROR: Rate limited / quota exceeded. Free tier has stricter limits.", file=sys.stderr)
            print("  → Wait a moment and retry, or upgrade to a paid plan.", file=sys.stderr)
        elif "API_KEY" in err_msg or "permission" in err_msg.lower():
            print(f"ERROR: API key issue — {err_msg}", file=sys.stderr)
        else:
            print(f"ERROR: {err_msg}", file=sys.stderr)
        sys.exit(1)

    # Extract image data from response
    image_data = None
    text_content = ""

    if response.candidates and response.candidates[0].content:
        for part in response.candidates[0].content.parts:
            if hasattr(part, "inline_data") and part.inline_data:
                image_data = part.inline_data.data
            elif hasattr(part, "text") and part.text:
                text_content += part.text

    if not image_data:
        # Try alternative response structure
        if hasattr(response, "candidates") and response.candidates:
            candidate = response.candidates[0]
            if hasattr(candidate, "content") and candidate.content:
                for part in candidate.content.parts:
                    if hasattr(part, "inline_data") and part.inline_data and part.inline_data.data:
                        image_data = part.inline_data.data
                        break
                    elif hasattr(part, "text") and part.text:
                        text_content += part.text

    if not image_data:
        print(f"ERROR: No image data in response. Text: {text_content[:500]}", file=sys.stderr)
        sys.exit(1)

    # Decode and save
    try:
        img_bytes = base64.b64decode(image_data) if isinstance(image_data, str) else image_data
    except Exception:
        img_bytes = image_data

    with open(out_path, "wb") as f:
        f.write(img_bytes)

    file_size = out_path.stat().st_size

    if args.json:
        result = {
            "success": True,
            "model": model_id,
            "prompt": args.prompt,
            "output": str(out_path),
            "size_bytes": file_size,
            "text": text_content.strip(),
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"[OK] Image saved: {out_path}", file=sys.stderr)
        print(f"[OK] Size: {file_size:,} bytes", file=sys.stderr)
        if text_content.strip():
            print(f"[INFO] Model text: {text_content.strip()[:200]}", file=sys.stderr)
        # Print path to stdout for easy capture
        print(str(out_path))


if __name__ == "__main__":
    main()
