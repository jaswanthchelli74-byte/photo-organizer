# Photo Organizer
# Copies photos from the "test_photos" folder into "organized_photos/YYYY-MM"
# folders. It uses the date the photo was TAKEN (from EXIF data) when it can,
# and the file's last-modified date when it can't. Exact duplicates are skipped.
# Only the Python standard library is used.

from pathlib import Path
from datetime import datetime
import hashlib
import shutil
import struct

# Folders are next to this script, so it works from IDLE on any computer.
folder = Path(__file__).resolve().parent / "test_photos"
output = folder.parent / "organized_photos"
image_extensions = {".jpg", ".jpeg", ".png", ".webp"}


def get_exif_date(file):
    """Return the capture date (datetime) of a JPEG, or None if not found."""
    try:
        with file.open("rb") as f:
            data = f.read(256 * 1024)  # EXIF is always near the start
        if data[:2] != b"\xff\xd8":  # not a JPEG
            return None
        pos = 2
        while pos + 4 <= len(data):
            if data[pos] != 0xFF:
                return None
            marker = data[pos + 1]
            length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
            if marker == 0xE1 and data[pos + 4:pos + 10] == b"Exif\x00\x00":
                return read_tiff_date(data[pos + 10:pos + 2 + length])
            if marker == 0xDA:  # start of image data, no EXIF found
                return None
            pos += 2 + length
    except Exception:
        return None
    return None


def read_tiff_date(tiff):
    """Look inside the EXIF block for the DateTimeOriginal tag (0x9003)."""
    endian = "<" if tiff[:2] == b"II" else ">"

    def u16(offset):
        return struct.unpack(endian + "H", tiff[offset:offset + 2])[0]

    def u32(offset):
        return struct.unpack(endian + "I", tiff[offset:offset + 4])[0]

    def find_tag(ifd_offset, wanted):
        count = u16(ifd_offset)
        for i in range(count):
            entry = ifd_offset + 2 + i * 12
            if u16(entry) == wanted:
                return entry
        return None

    # Step 1: the main directory points to the EXIF directory (tag 0x8769)
    pointer = find_tag(u32(4), 0x8769)
    if pointer is None:
        return None
    exif_ifd = u32(pointer + 8)
    # Step 2: inside it, find DateTimeOriginal
    entry = find_tag(exif_ifd, 0x9003)
    if entry is None:
        return None
    text_offset = u32(entry + 8)
    text = tiff[text_offset:text_offset + 19].decode("ascii")
    return datetime.strptime(text, "%Y:%m:%d %H:%M:%S")


def file_hash(file):
    """A fingerprint of the file content. Same content = same hash."""
    sha = hashlib.sha256()
    with file.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            sha.update(chunk)
    return sha.hexdigest()


def main():
    if not folder.is_dir():
        print("Folder not found:", folder)
        print("Create a 'test_photos' folder next to organizer.py and add photos.")
        return

    copied = 0
    duplicates = []
    already_there = 0
    from_exif = 0
    from_modified = 0
    seen = {}  # hash -> name of the first file with that content

    print("Organizing photos from:", folder)
    for file in sorted(folder.iterdir()):
        if not (file.is_file() and file.suffix.lower() in image_extensions):
            continue

        # 1. Skip exact duplicates (same content, even if the name differs)
        digest = file_hash(file)
        if digest in seen:
            print("Duplicate of", seen[digest], "- skipped:", file.name)
            duplicates.append(file.name)
            continue
        seen[digest] = file.name

        # 2. Pick the date: photo taken date first, last-modified as backup
        date = get_exif_date(file)
        if date:
            source = "photo date"
            from_exif += 1
        else:
            date = datetime.fromtimestamp(file.stat().st_mtime)
            source = "modified date"
            from_modified += 1
        month = date.strftime("%Y-%m")

        # 3. Copy into the month folder. Never overwrite an existing file.
        target_folder = output / month
        target_folder.mkdir(parents=True, exist_ok=True)
        target = target_folder / file.name
        try:
            with file.open("rb") as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)
        except FileExistsError:
            print("Already exists, skipped:", file.name)
            already_there += 1
        else:
            print("Copied:", file.name, "->", month, "(" + source + ")")
            copied += 1

    # Summary
    print()
    print("===== Summary =====")
    print("Photos copied:           ", copied)
    print("  sorted by photo date:  ", from_exif)
    print("  sorted by modified date:", from_modified)
    print("Duplicates skipped:      ", len(duplicates))
    for name in duplicates:
        print("   -", name)
    print("Already in output:       ", already_there)
    print("Output folder:", output)


main()
