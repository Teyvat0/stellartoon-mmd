# SPDX-License-Identifier: GPL-3.0-or-later
import json
import sys
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Inject minimal bpy / mathutils stubs before importing package
if 'bpy' not in sys.modules:
    bpy_stub = types.ModuleType('bpy')
    bpy_stub.data = types.SimpleNamespace(materials={}, node_groups={}, objects=[], images=types.SimpleNamespace())
    bpy_stub.path = types.SimpleNamespace(abspath=lambda p, library=None: p)
    bpy_stub.context = types.SimpleNamespace(scene=None)
    sys.modules['bpy'] = bpy_stub
if 'mathutils' not in sys.modules:
    mu = types.ModuleType('mathutils')
    mu.Matrix = object
    mu.Vector = lambda v=(0, 0, 0): v
    sys.modules['mathutils'] = mu

pkg = sys.modules.get('stellartoon_mmd')
if pkg is None:
    pkg = types.ModuleType('stellartoon_mmd')
    pkg.__path__ = [str(ROOT / 'stellartoon_mmd')]
    sys.modules['stellartoon_mmd'] = pkg

from stellartoon_mmd import builder, matching  # noqa: E402


class _FakeSlot:
    def __init__(self, mat):
        self.material = mat


class _FakeMat(dict):
    def __init__(self, name, **attrs):
        super().__init__(attrs)
        self.name = name
        self.use_nodes = False
        self.node_tree = None

    def __eq__(self, other):
        return self is other

    def __hash__(self):
        return id(self)


class _FakeObj(dict):
    def __init__(self, name, mats, **attrs):
        super().__init__(attrs)
        self.name = name
        self.material_slots = [_FakeSlot(m) for m in mats]


class MatchingAndKeysTests(unittest.TestCase):
    def test_collect_materials_and_existing_bindings_recover_replaced_slots(self):
        orig_a = _FakeMat('Orig_Hair')
        orig_b = _FakeMat('Orig_Face')
        rep_a = _FakeMat('ST_Char_Hair', stmmd_char='Char', stmmd_json='/tmp/Avatar_Hair.json', stmmd_no_outline=True)
        rep_b = _FakeMat('ST_Char_Face', stmmd_char='Char', stmmd_json='/tmp/Avatar_Face.json')

        fake_mats = {'Orig_Hair': orig_a, 'Orig_Face': orig_b, 'ST_Char_Hair': rep_a, 'ST_Char_Face': rep_b}
        orig_map = json.dumps({'0': 'Orig_Hair', '1': 'Orig_Face'})
        mesh = _FakeObj('BodyMesh', [rep_a, rep_b], stmmd_orig=orig_map)

        original_materials = matching.bpy.data.materials
        try:
            matching.bpy.data.materials = fake_mats
            collected = matching.collect_materials([mesh])
            self.assertEqual([m.name for m in collected], ['Orig_Hair', 'Orig_Face'])
            bindings = matching.existing_bindings([mesh])
            self.assertEqual(bindings['Orig_Hair'], ('Avatar_Hair', False))
            self.assertEqual(bindings['Orig_Face'], ('Avatar_Face', True))
        finally:
            matching.bpy.data.materials = original_materials

    def test_find_by_key_avoids_63_byte_truncation_collision(self):
        prefix = 'VeryLongCharacterName_Prefix_Exceeding_Blender_63_Bytes_Limit_'
        truncated_name = (prefix + 'A')[:63]
        d1 = _FakeMat(truncated_name, stmmd_key=prefix + 'MatA', stmmd_char='Char')
        d2 = _FakeMat(truncated_name + '.001', stmmd_key=prefix + 'MatB', stmmd_char='Char')
        coll = [d1, d2]
        self.assertIs(builder._find_by_key(coll, prefix + 'MatA', 'Char'), d1)
        self.assertIs(builder._find_by_key(coll, prefix + 'MatB', 'Char'), d2)
        self.assertIsNone(builder._find_by_key(coll, prefix + 'MatB', 'OtherChar'))

    @unittest.skipIf(matching.np is None, 'requires numpy')
    def test_alpha_weighted_diff_ignores_transparent_background(self):
        np = matching.np
        rgb_a = np.zeros((4, 4, 3), dtype=np.float32)
        rgb_b = np.zeros((4, 4, 3), dtype=np.float32)
        # Transparent area (top 3 rows) has completely different RGB (0 vs 1), opaque row (row 3) matches!
        rgb_b[:3, :, :] = 1.0
        alp_a = np.zeros((4, 4), dtype=np.float32)
        alp_b = np.zeros((4, 4), dtype=np.float32)
        alp_a[3, :] = 1.0
        alp_b[3, :] = 1.0
        diff = matching._alpha_weighted_rgb_diff(rgb_a, alp_a, rgb_b, alp_b)
        self.assertAlmostEqual(diff, 0.0, places=5)

    def test_bundled_template_and_package_build(self):
        import zipfile
        from tools import build_zip

        assets_dir = ROOT / 'stellartoon_mmd' / 'assets'
        self.assertTrue((assets_dir / 'StellarToon-MMD-fix.blend').is_file())
        self.assertTrue((assets_dir / 'NOTICE-StellarToon.txt').is_file())

        out_zip = ROOT / 'dist' / f'stellartoon_mmd-{build_zip.addon_version()}.zip'
        build_zip.main()
        self.assertTrue(out_zip.is_file())
        with zipfile.ZipFile(out_zip) as zf:
            names = set(zf.namelist())
        self.assertIn('stellartoon_mmd/assets/StellarToon-MMD-fix.blend', names)
        self.assertIn('stellartoon_mmd/assets/NOTICE-StellarToon.txt', names)
        self.assertIn('stellartoon_mmd/LICENSE', names)
        self.assertIn('stellartoon_mmd/blender_manifest.toml', names)


if __name__ == '__main__':
    unittest.main()
