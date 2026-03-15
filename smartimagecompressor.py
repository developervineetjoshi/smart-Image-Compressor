"""
Smart Image Compressor CLI

Features
--------
• Compress single image
• Compress multiple images
• Compress entire folder
• Target file size mode
• Fixed quality mode
• Adaptive resolution fallback
• Metadata removal
"""

from PIL import Image
import argparse
import os
import io


# ==============================
# COMMAND LINE ARGUMENTS
# ==============================

parser = argparse.ArgumentParser(description="Smart Image Compression Tool")

parser.add_argument(
    "images",
    nargs="*",
    help="Input image paths (multiple allowed)"
)

parser.add_argument(
    "--folder",
    help="Compress all images inside a folder"
)

parser.add_argument(
    "--max-size",
    type=int,
    default=1280,
    help="Maximum longest side of output image (default: 1280)"
)

parser.add_argument(
    "--quality",
    type=int,
    default=0,
    help="Fixed JPEG quality (1–95). Use 0 for automatic quality tuning"
)

parser.add_argument(
    "--target-size",
    type=int,
    default=70,
    help="Target output size in KB when using auto quality mode"
)

parser.add_argument(
    "--subsampling",
    type=int,
    default=2,
    help="""
JPEG chroma subsampling:
0 = 4:4:4  (best color quality)
1 = 4:2:2  (balanced)
2 = 4:2:0  (strongest compression)
"""
)

parser.add_argument(
    "--stage-resize",
    type=int,
    default=1,
    help="Enable progressive staged resizing (1=on, 0=off)"
)

parser.add_argument(
    "--resolution-step",
    type=float,
    default=0.9,
    help="Resolution reduction factor when target size not reached"
)

args = parser.parse_args()


# ==============================
# COLLECT INPUT FILES
# ==============================

image_paths = []

# multiple images passed
if args.images:
    image_paths.extend(args.images)

# folder passed
if args.folder:

    for file in os.listdir(args.folder):

        if file.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            image_paths.append(os.path.join(args.folder, file))


if not image_paths:
    print("No images provided.")
    exit()


# ==============================
# PARAMETERS
# ==============================

MAX_LONGEST_SIDE = args.max_size
JPEG_QUALITY = args.quality
TARGET_SIZE_KB = args.target_size
SUBSAMPLING = args.subsampling
STAGE_RESIZE = args.stage_resize
RESOLUTION_REDUCTION_STEP = args.resolution_step


# ==============================
# SAVE JPEG FUNCTION
# ==============================

def save_jpeg(image, path_or_buffer, quality):

    image.save(
        path_or_buffer,
        "JPEG",
        quality=quality,
        optimize=True,
        progressive=True,
        subsampling=SUBSAMPLING,
        exif=b""
    )


# ==============================
# PROCESS IMAGE FUNCTION
# ==============================

def compress_image(INPUT_IMAGE):

    directory = os.path.dirname(INPUT_IMAGE)
    filename = os.path.basename(INPUT_IMAGE)

    name, ext = os.path.splitext(filename)

    OUTPUT_IMAGE = os.path.join(directory, name + "_compressed.jpg")

    img = Image.open(INPUT_IMAGE)

    print("\nProcessing:", INPUT_IMAGE)

    print("Original size:", round(os.path.getsize(INPUT_IMAGE)/1024,2), "KB")
    print("Original resolution:", img.size)

    img = img.convert("RGB")

    # ------------------------------
    # Resize
    # ------------------------------

    width, height = img.size
    longest = max(width, height)

    if longest > MAX_LONGEST_SIDE:

        if STAGE_RESIZE == 1:

            while max(img.size) > MAX_LONGEST_SIDE * 2:

                img = img.resize(
                    (img.size[0]//2, img.size[1]//2),
                    Image.LANCZOS
                )

        scale = MAX_LONGEST_SIDE / max(img.size)

        new_width = int(img.size[0] * scale)
        new_height = int(img.size[1] * scale)

        img = img.resize((new_width, new_height), Image.LANCZOS)

        print("Resized to:", img.size)


    # ------------------------------
    # Fixed quality mode
    # ------------------------------

    if JPEG_QUALITY != 0:

        save_jpeg(img, OUTPUT_IMAGE, JPEG_QUALITY)

    else:

        current_img = img

        while True:

            min_q = 32
            max_q = 92

            best_quality = min_q
            best_size = float("inf")

            while min_q <= max_q:

                mid_q = (min_q + max_q) // 2

                buffer = io.BytesIO()

                save_jpeg(current_img, buffer, mid_q)

                size_kb = len(buffer.getvalue()) / 1024

                if size_kb < best_size:
                    best_size = size_kb
                    best_quality = mid_q

                if size_kb <= TARGET_SIZE_KB:

                    best_quality = mid_q
                    min_q = mid_q + 1

                else:

                    max_q = mid_q - 1


            if best_size <= TARGET_SIZE_KB:

                save_jpeg(current_img, OUTPUT_IMAGE, best_quality)

                print("Auto selected quality:", best_quality)
                break


            new_w = int(current_img.size[0] * RESOLUTION_REDUCTION_STEP)
            new_h = int(current_img.size[1] * RESOLUTION_REDUCTION_STEP)

            current_img = current_img.resize((new_w, new_h), Image.LANCZOS)

            print("Reducing resolution to:", current_img.size)


    print("Compressed size:", round(os.path.getsize(OUTPUT_IMAGE)/1024,2), "KB")
    print("Saved as:", OUTPUT_IMAGE)


# ==============================
# PROCESS ALL IMAGES
# ==============================

for path in image_paths:
    compress_image(path)