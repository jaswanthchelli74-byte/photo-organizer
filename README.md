# Photo Organizer

A small Python script that sorts photos into folders by month. It is my first portfolio project, built while learning Python.

## What it does

- Reads photos from a `test_photos` folder (.jpg, .jpeg, .png, .webp)
- Copies each one into `organized_photos/YYYY-MM/`
- Uses the date the photo was taken (EXIF) when the file has it, otherwise the file's last-modified date
- Finds exact duplicate photos (same content, even with a different name) and skips them
- Never overwrites a file that already exists
- Prints a summary at the end
- Your original photos are never changed or deleted

## Features

- Capture-date sorting: JPEG EXIF `DateTimeOriginal` is read by hand, no extra libraries
- Duplicate detection with SHA-256 hashes (`hashlib`)
- Beginner-readable code with comments
- Standard library only, nothing to install

## How to run

1. Put `organizer.py` in a folder and create a `test_photos` folder next to it
2. Copy some photos into `test_photos`
3. Run:

```
python organizer.py
```

Or open the file in IDLE and press F5.

## Example output

```
Organizing photos from: .../test_photos
Copied: a.jpg -> 2023-05 (photo date)
Duplicate of a.jpg - skipped: b_copy.jpg
Copied: c.jpg -> 2021-12 (photo date)
Copied: d.png -> 2026-12 (modified date)

===== Summary =====
Photos copied:            3
  sorted by photo date:   2
  sorted by modified date: 1
Duplicates skipped:       1
   - b_copy.jpg
Already in output:        0
```

## What I learned

- Working with files and folders using `pathlib` and `shutil`
- Handling errors with `try/except`
- How file hashes find duplicates
- How a JPEG stores EXIF data, and reading binary data with `struct`

## Limitations

- Only JPEG files have EXIF dates read; PNG and WebP use the modified date
- Works on one folder, not sub-folders
- Tested on sample files, not a large photo library
