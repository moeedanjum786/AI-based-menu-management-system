"""Generate one consistent menu photo per available database item."""

import argparse
import base64
import multiprocessing
import os
import re
import sys
import time
from io import BytesIO
from pathlib import Path

import psycopg2
import requests
from dotenv import load_dotenv
from PIL import Image, ImageOps

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "static" / "menu_items"
API_URL = "https://api.openai.com/v1/images/generations"


STYLE_PROMPT = (
    "High-end photorealistic restaurant menu photography, appetizing and true to "
    "the named dish, realistic ingredients and portion, served in simple handmade "
    "ceramic tableware on a warm ivory tabletop, subtle evergreen and muted gold "
    "accents, soft directional window light, natural food texture, shallow depth "
    "of field, three-quarter overhead camera angle, composed as a clean 4:3 "
    "landscape menu photograph. One dish only, no people, no text, no lettering, "
    "no watermark, no logo."
)


def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def get_menu_items(limit=None):
    connection = psycopg2.connect(
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        database=os.getenv("DB_NAME", "smart_menu_db"),
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT mi.item_name, mi.description, c.cuisine_name
                FROM menu_items mi
                JOIN cuisines c ON c.cuisine_id = mi.cuisine_id
                WHERE mi.is_available = TRUE
                ORDER BY c.cuisine_name, mi.item_name
                """
            )
            items = cursor.fetchall()
    finally:
        connection.close()

    return items[:limit] if limit else items


def build_prompt(item):
    item_name, description, cuisine_name = item
    return (
        f"{STYLE_PROMPT}\n"
        f"Dish: {item_name}.\n"
        f"Description: {description or 'Traditional restaurant dish'}.\n"
        f"Cuisine: {cuisine_name}."
    )


def save_menu_image(item_name, image_bytes):
    with Image.open(BytesIO(image_bytes)) as image:
        menu_image = ImageOps.fit(
            image.convert("RGB"),
            (1200, 900),
            method=Image.Resampling.LANCZOS,
        )
        output_path = OUTPUT_DIR / f"{slugify(item_name)}.webp"
        menu_image.save(output_path, "WEBP", quality=84, method=6)

    return output_path


def generate_image(session, gemini_client, provider, item, model, quality):
    item_name = item[0]
    prompt = build_prompt(item)

    if provider == "gemini":
        interaction = gemini_client.interactions.create(
            model=model,
            input=prompt,
            response_format={
                "type": "image",
                "mime_type": "image/jpeg",
                "aspect_ratio": "4:3",
                "image_size": "1K",
            },
        )
        generated_image = interaction.output_image
        if not generated_image or not generated_image.data:
            raise ValueError("Gemini returned no image payload.")
        return save_menu_image(item_name, base64.b64decode(generated_image.data))

    response = session.post(
        API_URL,
        json={
            "model": model,
            "prompt": prompt,
            "size": "1536x1152",
            "quality": quality,
            "output_format": "webp",
            "output_compression": 82,
        },
        timeout=300,
    )
    response.raise_for_status()
    encoded_image = response.json()["data"][0]["b64_json"]
    return save_menu_image(item_name, base64.b64decode(encoded_image))


def _gemini_worker(item, model, timeout_seconds, result_pipe):
    """Generate one Gemini image in a process the parent can terminate on timeout."""
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(
            api_key=os.environ["GOOGLE_API_KEY"],
            http_options=types.HttpOptions(timeout=timeout_seconds * 1000),
        )
        image_path = generate_image(None, client, "gemini", item, model, "high")
        result_pipe.send(("ok", str(image_path)))
    except BaseException as error:
        result_pipe.send(("error", str(error), getattr(error, "code", None)))
    finally:
        result_pipe.close()


def generate_gemini_image_with_progress(item, model, timeout_seconds):
    """Run Gemini with visible progress and a hard process-level deadline."""
    context = multiprocessing.get_context("spawn")
    receive_pipe, send_pipe = context.Pipe(duplex=False)
    worker = context.Process(
        target=_gemini_worker,
        args=(item, model, timeout_seconds, send_pipe),
    )
    worker.start()
    send_pipe.close()

    deadline = time.monotonic() + timeout_seconds
    next_heartbeat = time.monotonic() + 15
    result = None
    try:
        while time.monotonic() < deadline:
            if receive_pipe.poll(0.2):
                result = receive_pipe.recv()
                break
            if not worker.is_alive():
                break
            if time.monotonic() >= next_heartbeat:
                elapsed = int(time.monotonic() - (deadline - timeout_seconds))
                print(f"    Still waiting for Gemini ({elapsed}s elapsed)...", flush=True)
                next_heartbeat = time.monotonic() + 15

        if result is None and receive_pipe.poll():
            result = receive_pipe.recv()

        if result is None and worker.is_alive():
            worker.terminate()
            worker.join(timeout=5)
            if worker.is_alive():
                worker.kill()
                worker.join()
            raise TimeoutError(
                f"Gemini did not respond within {timeout_seconds} seconds; "
                "the request was terminated. Try again later or use a shorter prompt."
            )

        worker.join(timeout=5)
        if result is None:
            raise RuntimeError(
                f"Gemini worker exited without a result (exit code {worker.exitcode})."
            )
        if result[0] == "error":
            error_message = result[1]
            if result[2]:
                error_message = f"Gemini error {result[2]}: {error_message}"
            raise RuntimeError(error_message)
        return Path(result[1])
    finally:
        receive_pipe.close()
        if worker.is_alive():
            worker.terminate()
            worker.join(timeout=5)


def main():
    load_dotenv(PROJECT_ROOT / ".env")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", choices=("openai", "gemini"), default="openai")
    parser.add_argument("--model")
    parser.add_argument("--quality", choices=("medium", "high", "xhigh", "max"), default="high")
    parser.add_argument("--limit", type=int, help="Generate only the first N available items")
    parser.add_argument(
        "--timeout",
        type=int,
        default=240,
        help="Gemini request timeout in seconds (default: 240)",
    )
    parser.add_argument("--overwrite", action="store_true", help="Regenerate images that already exist")
    args = parser.parse_args()

    model = args.model or (
        "gemini-3.1-flash-image" if args.provider == "gemini" else "gpt-image-2.5-flare"
    )
    api_key = os.getenv("GOOGLE_API_KEY") if args.provider == "gemini" else os.getenv("OPENAI_API_KEY")
    if not api_key:
        key_name = "GOOGLE_API_KEY" if args.provider == "gemini" else "OPENAI_API_KEY"
        parser.error(f"Set {key_name} in the environment before generating images.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    items = get_menu_items(args.limit)
    if not items:
        parser.error("No available menu items found in the configured database.")

    session = requests.Session()
    if args.provider == "openai":
        session.headers.update({"Authorization": f"Bearer {api_key}"})
    failures = 0

    for index, item in enumerate(items, start=1):
        item_name = item[0]
        output_path = OUTPUT_DIR / f"{slugify(item_name)}.webp"
        if output_path.exists() and not args.overwrite:
            print(f"[{index}/{len(items)}] Skip existing: {output_path.name}")
            continue

        print(f"[{index}/{len(items)}] Generating: {item_name}", flush=True)
        for attempt in range(3):
            try:
                if args.provider == "gemini":
                    generated_path = generate_gemini_image_with_progress(
                        item, model, args.timeout
                    )
                else:
                    generated_path = generate_image(
                        session, None, args.provider, item, model, args.quality
                    )
                print(f"    Saved {generated_path.relative_to(PROJECT_ROOT)}")
                break
            except requests.HTTPError as error:
                status_code = error.response.status_code if error.response else 0
                retryable = status_code == 429 or status_code >= 500
                if not retryable or attempt == 2:
                    failures += 1
                    print(f"    Failed: {error}", file=sys.stderr)
                    break
                time.sleep(2 ** attempt)
            except (requests.RequestException, KeyError, ValueError) as error:
                if attempt == 2:
                    failures += 1
                    print(f"    Failed: {error}", file=sys.stderr)
                else:
                    time.sleep(2 ** attempt)
            except Exception as error:
                status_code = getattr(error, "code", None) or getattr(error, "status_code", None)
                try:
                    status_code = int(status_code)
                except (TypeError, ValueError):
                    status_code = 0
                retryable = status_code == 429 or status_code >= 500
                if retryable and attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                failures += 1
                print(f"    Failed: {error}", file=sys.stderr)
                break

    if failures:
        raise SystemExit(f"Finished with {failures} failed attempt(s). Rerun to retry missing images.")


if __name__ == "__main__":
    main()
