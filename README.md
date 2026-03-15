# Smart Image Compressor

> Adaptive image compressor that balances JPEG quality and resolution to achieve target file sizes while preserving visual clarity.

A **smart command-line image compressor** written in Python that automatically balances **JPEG quality and image resolution** to reach a target file size while preserving the best possible visual quality.

Unlike traditional compressors that only reduce JPEG quality, this tool intelligently combines resolution scaling, JPEG quality optimization, adaptive resolution fallback, metadata removal, and batch compression — producing **smaller files with better visual clarity**.

---

## Features

| Feature | Description |
|---|---|
| 🖼️ Single image compression | Compress one image at a time |
| 📁 Batch compression | Compress multiple images or an entire folder |
| 🎯 Target file size mode | Compress to an exact KB target |
| ⚙️ Fixed JPEG quality mode | Specify a fixed quality level |
| 🔍 Binary search optimization | Finds the highest quality within your target |
| 📉 Adaptive resolution fallback | Reduces resolution if quality alone isn't enough |
| 🧹 Metadata removal | Strips EXIF / GPS data |
| 🔄 Progressive JPEG encoding | Better rendering on slow connections |
| 🎨 Configurable chroma subsampling | Control color compression |
| 🪜 Staged resizing | Improves quality when downscaling very large images |

---

## Installation

**Clone the repository:**

```bash
git clone https://github.com/YOUR_USERNAME/smart-image-compressor.git
cd smart-image-compressor
```

**Install dependencies:**

```bash
pip install pillow
```

---

## Basic Usage

```bash
python compressor.py image.jpg
```

This compresses the image using default settings.

---

## Usage Examples

### Compress to Target File Size

```bash
# Compress to 70 KB
python compressor.py image.jpg --target-size 70

# Compress to 40 KB
python compressor.py image.jpg --target-size 40
```

### Compress Multiple Images

```bash
python compressor.py img1.jpg img2.jpg img3.jpg
```

### Compress an Entire Folder

```bash
python compressor.py --folder ./images
```

### Fixed JPEG Quality Mode

Instead of targeting a size, specify a JPEG quality level directly:

```bash
python compressor.py image.jpg --quality 90
```

**Quality reference:**

| Quality | Description |
|---|---|
| 95 | Near original |
| 90 | High quality |
| 75 | Standard web quality |
| 50 | Medium compression |
| 10 | Very aggressive compression |

### Limit Maximum Resolution

Resize so the longest side does not exceed a given pixel size:

```bash
python compressor.py image.jpg --max-size 1000
```

```
Original: 6000 × 4000
Output:   1000 × 666
```

### Change JPEG Subsampling

Chroma subsampling controls how aggressively color data is compressed:

| Mode | Format | Description |
|---|---|---|
| `0` | 4:4:4 | Best color quality |
| `1` | 4:2:2 | Balanced |
| `2` | 4:2:0 | Strongest compression |

```bash
python compressor.py image.jpg --subsampling 1
```

### Disable Staged Resizing

Staged resizing improves quality when reducing very large images. Disable it with:

```bash
python compressor.py image.jpg --stage-resize 0
```

### Adjust Resolution Reduction Step

When the target size cannot be reached, the program reduces resolution and retries. The default reduction factor is `0.9`.

```bash
python compressor.py image.jpg --resolution-step 0.85
```

---

## Example Workflow

**Input:**
```
Resolution : 6000 × 4000
File size  : 12 MB
```

**Process:**
```
Resize to 1280px
    ↓
Binary search JPEG quality
    ↓
If size still too large → Reduce resolution
    ↓
Retry compression
```

**Output:**
```
Resolution : 1152 × 768
File size  : 68 KB
```

---

## How It Works

The compressor uses a **three-stage optimization pipeline:**

### Stage 1 — Initial Resize

Images larger than the maximum allowed size are resized before any compression is attempted.

```
6000px → 1280px
```

### Stage 2 — Binary Search JPEG Quality

The program finds the highest JPEG quality that satisfies the target file size:

```
quality 90 → 210 KB
quality 60 → 120 KB
quality 40 →  72 KB
quality 35 →  68 KB ✓
```

### Stage 3 — Adaptive Resolution Reduction

If the target size still cannot be reached through quality reduction alone, the algorithm reduces image resolution and retries compression. This produces far better results than pushing JPEG quality to extreme levels.

---

## Why This Tool Exists

Most compressors only reduce JPEG quality, which often introduces strong compression artifacts. This tool uses **resolution-aware compression** instead, which typically produces:

- Cleaner images with sharper edges
- Smaller file sizes
- Better visual clarity at equivalent byte counts

---

## Requirements

- Python 3.8+
- Pillow library

```bash
pip install pillow
```

---

## License

[MIT License](LICENSE)
