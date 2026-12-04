import zipfile

def make_zip(filename, inner_files):
    with zipfile.ZipFile(filename, "w") as zf:
        for name in inner_files:
            zf.writestr(name, "test")

make_zip("plain.zip", ["hello.txt"])
make_zip("test.docx", ["word/document.xml"])
make_zip("test.xlsx", ["xl/workbook.xml"])
make_zip("test.pptx", ["ppt/presentation.xml"])
make_zip("test.jar", ["META-INF/MANIFEST.MF"])

print("Made 5 test files.")