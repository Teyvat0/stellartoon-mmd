# SPDX-License-Identifier: GPL-3.0-or-later
"""把插件打成可在 Blender 里直接安装的 zip：dist/stellartoon_mmd-<版本>.zip

用法（任意 Python 3）：python tools/build_zip.py
"""
import ast
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = 'stellartoon_mmd'
EXCLUDE_FILES = {'.DS_Store', 'Thumbs.db'}
EXCLUDE_EXTS = ('.pyc', '.pyo', '.blend1', '.blend2')
ALLOWED_BLENDS = {'StellarToon-MMD-fix.blend'}


def addon_version():
    with open(os.path.join(ROOT, PKG, '__init__.py'), encoding='utf-8') as f:
        tree = ast.parse(f.read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', '') == 'bl_info' for t in node.targets):
            info = ast.literal_eval(node.value)
            return '.'.join(str(x) for x in info['version'])
    raise RuntimeError('bl_info not found')


def main():
    version = addon_version()
    out_dir = os.path.join(ROOT, 'dist')
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f'{PKG}-{version}.zip')
    entries = []
    pkg_dir = os.path.join(ROOT, PKG)
    for base, dirs, files in os.walk(pkg_dir):
        dirs[:] = sorted(d for d in dirs if d != '__pycache__')
        for name in sorted(files):
            if name in EXCLUDE_FILES or name.endswith(EXCLUDE_EXTS):
                continue
            if name.endswith('.blend') and name not in ALLOWED_BLENDS:
                continue
            path = os.path.join(base, name)
            arc = os.path.relpath(path, ROOT).replace('\\', '/')
            entries.append((path, arc))

    license_path = os.path.join(ROOT, 'LICENSE')
    if not os.path.isfile(license_path):
        raise RuntimeError('Missing LICENSE in repository root')
    entries.append((license_path, f'{PKG}/LICENSE'))

    entries.sort(key=lambda item: item[1])
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path, arc in entries:
            z.write(path, arc)
    print(out)


if __name__ == '__main__':
    main()
