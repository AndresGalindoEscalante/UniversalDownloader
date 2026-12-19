"""Writes the Windows version information (file properties) for PyInstaller.

The product name and version shown in the .exe properties come from here, and the
version is always app/updates.py VERSION, so every build of a release carries the same one.

Usage: python build_scripts/write_version_info.py <output-file>
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "UniversalDownloader"

TEMPLATE = """VSVersionInfo(
  ffi=FixedFileInfo(filevers={numbers}, prodvers={numbers}, mask=0x3f, flags=0x0,
                    OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('CompanyName', 'AndresGalindoEscalante'),
      StringStruct('FileDescription', '{name}'),
      StringStruct('FileVersion', '{version}'),
      StringStruct('InternalName', '{name}'),
      StringStruct('LegalCopyright', 'GPL-3.0-or-later'),
      StringStruct('OriginalFilename', '{name}.exe'),
      StringStruct('ProductName', '{name}'),
      StringStruct('ProductVersion', '{version}')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


def read_version():
    with open(os.path.join(ROOT, "app", "updates.py"), encoding="utf-8") as f:
        match = re.search(r'^VERSION = "(\d+)\.(\d+)\.(\d+)"', f.read(), re.MULTILINE)
    if not match:
        sys.exit("VERSION not found in app/updates.py")
    return match.group(0).split('"')[1], tuple(int(n) for n in match.groups()) + (0,)


def main():
    version, numbers = read_version()
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        f.write(TEMPLATE.format(name=NAME, version=version, numbers=numbers))
    print(version)


if __name__ == "__main__":
    main()
