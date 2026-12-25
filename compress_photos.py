import os
import re
import json
from pathlib import Path
from PIL import Image, ImageOps

INPUT_DIR = Path("raw_images")
OUTPUT_DIR = Path("images")
MAX_SIZE = 1200
QUALITY = 80
try:
    from pillow_heif import register_heif_opener

    register_heif_opener()
    SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
except ImportError:
    SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def slugify(text: str) -> str:
    """Convert a folder or file name into a clean, lowercase, hyphenated URL-safe slug."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return cleaned or "item"


def process_image_folder(src_dir: Path, dst_dir: Path, rel_prefix: str) -> list[str]:
    """Compress all supported images directly inside src_dir into dst_dir."""
    dst_dir.mkdir(parents=True, exist_ok=True)
    saved_files: list[str] = []
    used_names: set[str] = set()

    for path in sorted(src_dir.iterdir(), key=lambda p: p.name.lower()):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        base_slug = slugify(path.stem)
        safe_name = f"{base_slug}.jpg"
        counter = 2
        while safe_name in used_names:
            safe_name = f"{base_slug}-{counter}.jpg"
            counter += 1
        used_names.add(safe_name)

        out_path = dst_dir / safe_name
        with Image.open(path) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")
            img.thumbnail((MAX_SIZE, MAX_SIZE))
            img.save(out_path, "JPEG", optimize=True, quality=QUALITY)

        rel_path = f"{rel_prefix}/{safe_name}"
        saved_files.append(rel_path)
        size_kb = os.path.getsize(out_path) / 1024
        print(f"Saved {rel_path} ({size_kb:.0f} KB)")

    return saved_files


def main() -> None:
    if not INPUT_DIR.exists():
        print(f"Input folder '{INPUT_DIR}' not found.")
        return

    OUTPUT_DIR.mkdir(exist_ok=True)
    manifest: dict[str, list[str] | dict[str, list[str]]] = {}
    total_images = 0

    for folder in sorted(INPUT_DIR.iterdir(), key=lambda p: p.name.lower()):
        if not folder.is_dir():
            continue

        folder_slug = slugify(folder.name)
        out_folder = OUTPUT_DIR / folder_slug
        subfolders = sorted(
            [p for p in folder.iterdir() if p.is_dir()],
            key=lambda p: p.name.lower(),
        )

        if subfolders:
            grouped: dict[str, list[str]] = {}

            # Include any images sitting directly in the parent folder too
            direct_images = process_image_folder(
                folder, out_folder, f"images/{folder_slug}"
            )
            if direct_images:
                grouped["highlights"] = direct_images
                total_images += len(direct_images)

            for sub in subfolders:
                sub_slug = slugify(sub.name)
                sub_images = process_image_folder(
                    sub, out_folder / sub_slug, f"images/{folder_slug}/{sub_slug}"
                )
                grouped[sub_slug] = sub_images
                total_images += len(sub_images)

            manifest[folder_slug] = grouped
        else:
            saved_files = process_image_folder(
                folder, out_folder, f"images/{folder_slug}"
            )
            manifest[folder_slug] = saved_files
            total_images += len(saved_files)

    with open("photos.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(
        f"\nUpdated photos.json successfully ({len(manifest)} folders, {total_images} images)."
    )


if __name__ == "__main__":
    main()
