#!/usr/bin/env python3
"""htr-md: local handwriting recognition pipeline -> extended Markdown."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def cmd_run(args: argparse.Namespace) -> None:
    from pipeline.preprocess import load_pages
    from pipeline.segment import segment
    from pipeline.transcribe import transcribe
    from pipeline.recompose import recompose
    from pipeline.clean import clean
    from pipeline.expand import expand

    print(f"[1/6] Loading {args.input} ...")
    pages = load_pages(args.input)
    n = len(pages)
    if n > 1:
        print(f"      {n} pages detected")

    print("[2/6] Segmenting lines ...")
    all_raw: list[str] = []
    for i, page_img in enumerate(pages):
        if n > 1:
            print(f"      Page {i + 1}/{n} ...")
        line_images = segment(page_img)
        raw_lines = transcribe(line_images, args.model)
        all_raw.extend(raw_lines)
        if n > 1 and i < n - 1:
            all_raw.append('')  # blank line → paragraph break between pages

    print(f"[3/6] Transcribed {sum(1 for l in all_raw if l)} lines")

    print("[4/6] Recomposing markdown ...")
    text = recompose(all_raw)

    print("[5/6] Cleaning typography ...")
    text = clean(text)

    print("[6/6] Expanding abbreviations ...")
    text = expand(text)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding='utf-8')
    print(f"\nSaved: {args.output}")


def cmd_train(args: argparse.Namespace) -> None:
    from train.train import train
    train(
        data_dir=args.data,
        output_model=args.output,
        base_model=args.base_model,
        epochs=args.epochs,
    )


def cmd_segment(args: argparse.Namespace) -> None:
    from pipeline.preprocess import load_pages
    from pipeline.segment import segment, save_line_images

    print(f"Loading {args.input} ...")
    pages = load_pages(args.input)
    n = len(pages)
    if n > 1:
        print(f"  {n} pages detected")

    total = 0
    for i, page_img in enumerate(pages):
        prefix = f"p{i + 1:03d}_" if n > 1 else ""
        if n > 1:
            print(f"  Segmenting page {i + 1}/{n} ...")
        line_images = segment(page_img)
        paths = save_line_images(line_images, args.out_dir, prefix=prefix)
        total += len(paths)
        if n > 1:
            print(f"    {len(paths)} lines")

    print(f"Saved {total} line images to {args.out_dir}/")
    print("Fill in .gt.txt files alongside each .png for annotation.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='htr_md',
        description='HTR pipeline: handwritten page image -> extended Markdown',
    )
    sub = parser.add_subparsers(dest='command', required=True)

    # --- run ---
    p_run = sub.add_parser('run', help='Full pipeline: image -> .md')
    p_run.add_argument('--input', required=True, metavar='IMAGE', help='Input image path')
    p_run.add_argument('--model', required=True, metavar='MODEL', help='kraken .mlmodel path')
    p_run.add_argument('--output', required=True, metavar='FILE', help='Output .md path')

    # --- train ---
    p_train = sub.add_parser('train', help='Train a new HTR model with ketos')
    p_train.add_argument('--data', required=True, metavar='DIR', help='Dataset directory (*.png + *.gt.txt)')
    p_train.add_argument('--output', required=True, metavar='MODEL', help='Output .mlmodel path')
    p_train.add_argument('--base-model', default=None, metavar='MODEL', help='Starting model for fine-tuning')
    p_train.add_argument('--epochs', type=int, default=50, help='Training epochs (default: 50)')

    # --- segment ---
    p_seg = sub.add_parser('segment', help='Segment image into line images (for annotation)')
    p_seg.add_argument('--input', required=True, metavar='IMAGE', help='Input image path')
    p_seg.add_argument('--out-dir', required=True, metavar='DIR', help='Output directory for line images')

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    dispatch = {'run': cmd_run, 'train': cmd_train, 'segment': cmd_segment}
    try:
        dispatch[args.command](args)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        sys.exit(130)


if __name__ == '__main__':
    main()
