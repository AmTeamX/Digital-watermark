from __future__ import annotations

import argparse
import sys

from services.embed_service import embed
from services.extract_service import extract


# Main function to run the CLI
def main(argv=None):
    # Setup argument parser for command line interface
    p = argparse.ArgumentParser(description="LSB Image Steganography (embed/extract)")
    sub = p.add_subparsers(dest="cmd", required=True)

    # Embed command arguments
    pe = sub.add_parser("embed", help="Embed a secret file/image into a host image")
    pe.add_argument("-c", "--cover", required=True, help="Host (cover) image path (PNG/BMP recommended)")
    pe.add_argument("-s", "--secret", required=True, help="Secret image/file to embed")
    pe.add_argument("-o", "--out", required=True, help="Output stego image path (PNG recommended)")
    pe.add_argument("-b", "--bpc", type=int, default=1, choices=[1, 2], help="Bits per channel (default: 1)")
    pe.add_argument("--password", type=str, default=None, help="Optional password to protect payload")

    # Extract command arguments  
    px = sub.add_parser("extract", help="Extract the hidden file/image from a stego image")
    px.add_argument("-i", "--in", dest="inp", required=True, help="Stego image path")
    px.add_argument("-o", "--out", default=None, help="Output file path (or directory). Defaults to alongside stego image.")
    px.add_argument("-b", "--bpc", type=int, choices=[1, 2], default=None, help="Bits per channel used during embed (auto if omitted)")
    px.add_argument("--password", type=str, default=None, help="Password if payload was protected")

    args = p.parse_args(argv)

    # Execute the command
    try:
        if args.cmd == "embed":
            # Call embed function
            embed(args.cover, args.secret, args.out, bits_per_channel=args.bpc, password=args.password)
            print(f"Embedded '{args.secret}' into '{args.out}'.")
        elif args.cmd == "extract":
            # Call extract function
            out = extract(args.inp, out_path=args.out, bits_per_channel=args.bpc, password=args.password)
            print(f"Extracted payload to '{out}'.")
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()