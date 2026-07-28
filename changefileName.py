import os
import random


def rename_images_with_basename(target_dir: str, base_name: str, extensions=None):
    """Rename all image files in ``target_dir`` to a sequential series using
    ``base_name``.

    By default this will operate on common image extensions (jpg, jpeg, png,
    gif, bmp, webp).  The numbering starts at 1 and follows the order returned
    by ``os.listdir`` (usually alphabetical).

    For example, if ``base_name`` is ``"xiaoming"`` and the directory contains
    three JPEGs, they will be renamed to ``xiaoming1.jpg``, ``xiaoming2.jpg``
    and ``xiaoming3.jpg`` respectively.  If custom ``extensions`` are provided,
    only files ending with one of those extensions (case‑insensitive) will be
    renamed.
    """

    if extensions is None:
        extensions = [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"]
    # normalize extensions to lowercase
    exts = {ext.lower() for ext in extensions}

    abs_dir = os.path.abspath(target_dir)
    files = [f for f in os.listdir(abs_dir)
             if os.path.isfile(os.path.join(abs_dir, f)) and
             os.path.splitext(f)[1].lower() in exts]

    for i, old_name in enumerate(files, start=1):
        old_path = os.path.join(abs_dir, old_name)
        _, ext = os.path.splitext(old_name)
        new_name = f"{base_name}{i}{ext}"
        new_path = os.path.join(abs_dir, new_name)
        os.rename(old_path, new_path)

    print(f"Image files renamed to '{base_name}+index' series successfully.")


def shuffle_and_rename_images(target_dir, extensions=None):
    """Shuffle and rename image files in ``target_dir`` to ``folder_#`` style.

    This will randomly order the eligible image files and then rename them in
    sequence, preserving their original extensions.  ``extensions`` works the
    same way as in :func:`rename_images_with_basename`.
    """
    if extensions is None:
        extensions = [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"]
    exts = {ext.lower() for ext in extensions}

    abs_dir = os.path.abspath(target_dir)
    files = [f for f in os.listdir(abs_dir)
             if os.path.isfile(os.path.join(abs_dir, f)) and
             os.path.splitext(f)[1].lower() in exts]
    random.shuffle(files)
    new_names = [f"file_{i+1}" for i in range(len(files))]
    rename_map = dict(zip(files, new_names))

    for old_name, base_new in rename_map.items():
        old_path = os.path.join(abs_dir, old_name)
        _, ext = os.path.splitext(old_name)
        new_name = f"{base_new}{ext}"
        new_path = os.path.join(abs_dir, new_name)
        os.rename(old_path, new_path)
    print("Image files renamed and shuffled successfully.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Rename image files in a directory")
    parser.add_argument("dir", nargs="?", default="./ai_characters", help="target directory")
    parser.add_argument("--base", nargs="?", const="character",
                        help="base name for sequential renaming of image files (default 'character')")
    parser.add_argument("--shuffle", action="store_true",
                        help="shuffle and rename image files to file_#")
    parser.add_argument("--ext", nargs="+",
                        help="list of file extensions to include (e.g. .png .jpg)")
    args = parser.parse_args()

    # if --base is given without value, const 'character' is used; if not given at all
    # and shuffle is False we also default to 'character' for sequential renaming.
    if args.base is not None or not args.shuffle:
        base = args.base if args.base is not None else "character"
        rename_images_with_basename(args.dir, base, extensions=args.ext)
    elif args.shuffle:
        shuffle_and_rename_images(args.dir, extensions=args.ext)
