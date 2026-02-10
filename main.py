import argparse
from compressor import compress_pdf, compress_with_ghostscript

def main():
    parser = argparse.ArgumentParser(description="PDF Compressor Tool")
    parser.add_argument("input", help="Input PDF path")
    parser.add_argument("output", help="Output PDF path")
    parser.add_argument("--method", choices=["pymupdf", "ghostscript"], default="pymupdf", help="Compression method")
    parser.add_argument("--quality", type=int, default=75, help="Image quality for PyMuPDF (1-100)")
    parser.add_argument("--level", choices=["screen", "ebook", "printer"], default="ebook", help="Ghostscript compression level")
    
    args = parser.parse_args()
    
    if args.method == "pymupdf":
        compress_pdf(args.input, args.output, args.quality)
    elif args.method == "ghostscript":
        compress_with_ghostscript(args.input, args.output, args.level)

if __name__ == "__main__":
    main()