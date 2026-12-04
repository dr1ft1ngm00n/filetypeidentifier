# File Type Identifier

A small Python program that identifies a file's real type by reading its magic numbers (the first few bytes of the file) instead of trusting the file extension. Renaming a `.png` to `.txt` won't fool it.

## Features

- Detects common formats: PNG, JPEG, GIF, PDF, ZIP, GZIP, ELF, Windows executables, SQLite databases, MP4/MOV, and more
- Tells apart ZIP-based formats (DOCX, XLSX, PPTX, JAR) by checking what's inside the archive
- Handles RIFF containers (WAV, WebP, AVI) by reading the type at bytes 8 to 12
- Falls back to "text file" or "unknown binary data" when nothing matches
- Prints the file's extension next to the detected type so mismatches are easy to spot

## Requirements

- Python 3.10 or newer
- No third-party libraries (only `sys`, `pathlib`, and `zipfile` from the standard library)

## Usage

```
python identify.py <file> [file ...]
```

Example:

```
python identify.py somefile.png notes.txt
```

Output:

```
somefile.png: PNG image  (extension: .png)
notes.txt: text file  (extension: .txt)
```

## How it works

1. Reads the first 512 bytes of the file in binary mode
2. Checks for a RIFF header and reads the real type from bytes 8 to 12
3. Compares the header against a table of known signatures (bytes, offset, label)
4. If the match is a ZIP, opens the archive and checks for `word/`, `xl/`, `ppt/`, or `META-INF/MANIFEST.MF`
5. If nothing matched, checks whether the bytes look like UTF-8 text
6. Otherwise reports unknown binary data

## Testing the ZIP detection

`make_test_zips.py` creates small zip files with the right internal folders:

```
python make_test_zips.py
python identify.py plain.zip test.docx test.xlsx test.pptx test.jar
```

## Adding more file types

Add a new row to the signature table in `identify.py`:

```python
(b"signature bytes", offset, "Description"),
```

The Wikipedia page "List of file signatures" is a good place to find more.

## Limitations

- Only checks the header, so a file with a valid header but corrupted contents will still be identified by that header
- Covers a limited set of formats. For wider coverage, see `python-magic` or `filetype`

## What I learned

Built as a learning project to understand how file signatures work and why file extensions can't be trusted.
