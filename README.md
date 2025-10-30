## Quick start

1. Install Python 3.8+ and dependencies (recommended in a venv):

```bash
pip install -r requirements.txt
# or
pip install pillow numpy streamlit
```

2. Run the Streamlit UI (optional):

```bash
streamlit run app.py
```

3. Or use the CLI:

```bash
python stego.py embed -c host.png -s secret.bin -o stego.png
python stego.py extract -i stego.png -o extracted_dir/
```

## CLI usage (examples)

Embed a file into an image:

```bash
python stego.py embed -c host.png -s secret.png -o stego.png
```

Options:

- `-c, --cover` : host (cover) image path (PNG/BMP recommended)
- `-s, --secret` : secret file to embed (any file)
- `-o, --out` : output stego image path (PNG recommended)
- `-b, --bpc` : bits per channel (1 or 2; default 1)
- `--password` : optional password to encrypt the payload before embedding

Extract the hidden file:

```bash
python stego.py extract -i stego.png -o out_dir/ --password "mypwd"
```

Options:

- `-i, --in` : stego image path
- `-o, --out` : output file path or directory (defaults next to stego image)
- `-b, --bpc` : bits per channel used when embedding (auto-tried if omitted)
- `--password` : password if the payload was protected

## Notes

- Use lossless formats (PNG or BMP). Do not use JPEG for embedding — lossy compression will destroy LSB data.
- Capacity (how much you can hide) depends on image size and `bpc` (bits per channel):
  - capacity (bits) = width _ height _ 3 channels \* bpc
  - capacity (bytes) = capacity (bits) / 8
  - Example: 1920×1080, 1 bpc → 1920*1080*3\*1 / 8 ≈ 777,600 bytes (~759 KB)
- `bpc=1` changes fewer pixels (more stealthy). `bpc=2` doubles capacity but may be slightly more visible.
- If you use `--password`, the payload is encrypted using a password-derived key and XOR keystream. You must provide the same password to extract.
