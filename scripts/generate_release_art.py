"""Generate a reproducible release illustration with local Qwen-Image via ComfyUI.

The script intentionally supports one prompt and one seed per invocation. This
keeps the prompt, model, sampling settings, and output hash together in a small
manifest that can be reviewed before publishing. Data figures and molecular
structures are not generated here.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import time
import urllib.request
import uuid
from datetime import UTC, datetime
from pathlib import Path

DEFAULT_SERVER = "http://127.0.0.1:8188"
DEFAULT_COMFY_OUTPUT = Path(r"E:\models\_ComfyUI\output")
DEFAULT_UNET = "qwen-image-2.1-Q8_0.gguf"
DEFAULT_CLIP = "Qwen3VL-8B-Instruct-Q4_K_M.gguf"
DEFAULT_VAE = "qwen_image_2.1_vae_bf16.safetensors"


def http_json(url: str, payload: dict | None = None, *, timeout: int = 60) -> dict:
    data = None
    headers: dict[str, str] = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def build_graph(args: argparse.Namespace) -> dict:
    return {
        "1": {
            "class_type": "UnetLoaderGGUF",
            "inputs": {"unet_name": args.unet},
        },
        "2": {
            "class_type": "CLIPLoaderGGUF",
            "inputs": {"clip_name": args.clip, "type": "qwen_image"},
        },
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": args.vae}},
        "4": {
            "class_type": "QwenImage21Cache",
            "inputs": {"model": ["1", 0], "device": "auto", "dtype": "default"},
        },
        "5": {
            "class_type": "TextEncodeQwenImage21",
            "inputs": {
                "clip": ["2", 0],
                "prompt": args.prompt,
                "negative_prompt": args.negative,
                "vae": ["3", 0],
                "resolution": 1024,
            },
        },
        "6": {
            "class_type": "EmptyLatentImage",
            "inputs": {
                "width": args.width,
                "height": args.height,
                "batch_size": 1,
            },
        },
        "7": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["4", 0],
                "positive": ["5", 0],
                "negative": ["5", 1],
                "latent_image": ["6", 0],
                "seed": args.seed,
                "steps": args.steps,
                "cfg": args.cfg,
                "sampler_name": "euler",
                "scheduler": "simple",
                "denoise": 1.0,
            },
        },
        "8": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["7", 0], "vae": ["3", 0]},
        },
        "9": {
            "class_type": "SaveImage",
            "inputs": {
                "images": ["8", 0],
                "filename_prefix": f"molhands/{args.name}",
            },
        },
    }


def wait_for_image(
    server: str,
    prompt_id: str,
    *,
    timeout: int,
) -> tuple[list[dict] | None, dict]:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        history = http_json(f"{server}/history/{prompt_id}", timeout=30)
        entry = history.get(prompt_id)
        if entry:
            status = entry.get("status") or {}
            if status.get("status_str") == "error":
                return None, status
            for output in (entry.get("outputs") or {}).values():
                images = output.get("images") or []
                if images:
                    return images, status
            if status.get("completed"):
                return None, status
        time.sleep(3)
    return None, {"status_str": "timeout"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--negative", default="text, letters, watermark, logo, blur, low quality")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--name", default="molhands_release_art")
    parser.add_argument("--server", default=DEFAULT_SERVER)
    parser.add_argument("--comfy-output", type=Path, default=DEFAULT_COMFY_OUTPUT)
    parser.add_argument("--unet", default=DEFAULT_UNET)
    parser.add_argument("--clip", default=DEFAULT_CLIP)
    parser.add_argument("--vae", default=DEFAULT_VAE)
    parser.add_argument("--width", type=int, default=1536)
    parser.add_argument("--height", type=int, default=1024)
    parser.add_argument("--steps", type=int, default=25)
    parser.add_argument("--cfg", type=float, default=1.0)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--timeout", type=int, default=1800)
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    graph = build_graph(args)
    payload = {"prompt": graph, "client_id": str(uuid.uuid4())}
    started = time.monotonic()
    response = http_json(f"{args.server}/prompt", payload, timeout=120)
    prompt_id = response["prompt_id"]
    images, status = wait_for_image(args.server, prompt_id, timeout=args.timeout)
    if not images:
        raise RuntimeError(f"ComfyUI did not return an image: {json.dumps(status)}")

    first = images[0]
    source = args.comfy_output / first.get("subfolder", "") / first["filename"]
    if not source.exists():
        raise FileNotFoundError(source)
    shutil.copy2(source, args.output)

    manifest = {
        "schema_version": "molhands-release-art.v1",
        "created_at": datetime.now(UTC).isoformat(),
        "kind": "illustrative-generated-image",
        "scientific_data": False,
        "prompt": args.prompt,
        "negative_prompt": args.negative,
        "model": {
            "pipeline": "Qwen-Image-2.1 via ComfyUI",
            "unet": args.unet,
            "text_encoder": args.clip,
            "vae": args.vae,
        },
        "sampling": {
            "width": args.width,
            "height": args.height,
            "steps": args.steps,
            "cfg": args.cfg,
            "sampler": "euler",
            "scheduler": "simple",
            "seed": args.seed,
        },
        "comfy_prompt_id": prompt_id,
        "elapsed_seconds": round(time.monotonic() - started, 1),
        "output": args.output.name,
        "sha256": sha256(args.output),
    }
    args.output.with_suffix(".json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"output": str(args.output), "sha256": manifest["sha256"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
