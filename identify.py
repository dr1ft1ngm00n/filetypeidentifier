from pathlib import Path
import sys
import zipfile

def read_header(path: Path) -> bytes:
    with open(path, 'rb') as f:
        return f.read(512)

FILE_SIGNATURES = [
    # Images
    (b"\x89PNG\r\n\x1a\n", 0, "PNG image"),
    (b"\xff\xd8\xff", 0, "JPEG image"),
    (b"GIF87a", 0, "GIF image (87a)"),
    (b"GIF89a", 0, "GIF image (89a)"),
    (b"BM", 0, "BMP image"),
    (b"WEBP", 8, "WebP image"),
    (b"II*\x00", 0, "TIFF image (little-endian)"),
    (b"MM\x00*", 0, "TIFF image (big-endian)"),
    (b"\x00\x00\x01\x00", 0, "ICO icon file"),
    # Documents & Archives
    (b"%PDF-", 0, "PDF document"),
    (b"PK\x03\x04", 0, "ZIP archive / Office Open XML (.docx, .xlsx, .pptx)"),
    (b"Rar!\x1a\x07\x00", 0, "RAR archive (v1.5+)"),
    (b"Rar!\x1a\x07\x01\x00", 0, "RAR archive (v5.0+)"),
    (b"7z\xbc\xaf\x27\x1c", 0, "7-Zip archive"),
    (b"\x1f\x8b", 0, "GZIP compressed file"),
    (b"BZh", 0, "BZIP2 compressed file"),
    (b"\xfd7zXZ\x00", 0, "XZ compressed file"),
    (b"ustar", 257, "TAR archive (POSIX)"),
    (
        b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1",
        0,
        "Legacy MS Office (.doc, .xls, .ppt)",
    ),
    # Audio & Video
    (b"ID3", 0, "MP3 audio (with ID3v2 tag)"),
    (b"\xff\xfb", 0, "MP3 audio (no ID3 tag)"),
    (b"fLaC", 0, "FLAC lossless audio"),
    (b"OggS", 0, "Ogg container (.ogg, .oga, .ogv)"),
    (b"WAVE", 8, "WAV audio"),
    (b"AVI ", 8, "AVI video"),
    (b"ftyp", 4, "MP4 / MOV / M4A ISO Base Media file"),
    (b"\x1aE\xdf\xa3", 0, "Matroska / WebM media (.mkv, .webm)"),
    # Executables & Databases
    (b"MZ", 0, "Windows/DOS executable (.exe, .dll, .sys)"),
    (b"\x7fELF", 0, "Linux/Unix ELF executable"),
    (b"\xfe\xed\xfa\xce", 0, "macOS Mach-O binary (32-bit)"),
    (b"\xfe\xed\xfa\xcf", 0, "macOS Mach-O binary (64-bit)"),
    (b"SQLite format 3\x00", 0, "SQLite 3 database"),
]

def match_signature(header: bytes) -> str | None:
    for sig, offset, label in FILE_SIGNATURES:
        if header[offset: offset + len(sig)] == sig:
            return label
    return None

def refine_zip(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
            if any(n.startswith("word/") for n in names):
                return 'Word document (docx)'
            if any(n.startswith("xl/") for n in names):
                return "Excel Workbook (xlsx)"
            if any(n.startswith("ppt/") for n in names):
                return "PowerPoint (pptx)"
            if "META-INF/MANIFEST" in names:
                return "Java archive (jar)"
    except zipfile.BadZipFile:
        pass
    return "ZIP archive"
RIFF_TYPES = {b"WAVE": "WAV audio", b"WEBP": "WEBP image", b"AVI ": "AVI video"}

def looks_like_text(data: bytes) -> bool:
    if b"\x00" in data:
        return False
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False

def identify(path: Path) -> str:
    header = read_header(path)
    if not header:
        return "empty file"
    if header.startswith(b"RIFF") and len(header) >= 12:
        return RIFF_TYPES.get(header[8:12], "RIFF container")
    label = match_signature(header)
    if label == "ZIP archive":
        return refine_zip(path)
    if label:
        return label
    if looks_like_text(header):
        return "text file"
    return "unknown binary data"

def main():
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} <file> [file...]")
        sys.exit(1)
    for arg in sys.argv[1:]:
        path = Path(arg)
        if not path.is_file():
            print(f"{arg} is not a file")
            continue
        print(f"{arg}: {identify(path)} (extension: {path.suffix.lower() or 'none'})")

if __name__ == "__main__":
    main()