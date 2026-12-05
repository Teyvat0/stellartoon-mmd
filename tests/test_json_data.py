# SPDX-License-Identifier: GPL-3.0-or-later
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if 'stellartoon_mmd' not in sys.modules:
    pkg = types.ModuleType('stellartoon_mmd')
    pkg.__path__ = [str(ROOT / 'stellartoon_mmd')]
    sys.modules['stellartoon_mmd'] = pkg

from stellartoon_mmd.json_data import (  # noqa: E402
    KIND_BASE,
    KIND_FACE,
    KIND_HAIR,
    KIND_WEAPON,
    MaterialData,
    TextureIndex,
)


class JsonDataTests(unittest.TestCase):
    def test_m_ints_and_null_color_channels(self):
        payload = {
            'm_Name': 'Avatar_Aglaea_Hair#1234',
            'm_Shader': {'Name': 'miHoYo/CRP_CharacterHair'},
            'm_SavedProperties': {
                'm_Floats': [{'Key': '_OutlineWidth', 'Value': 0.0}],
                'm_Ints': [{'first': '_Cull', 'second': 2}],
                'm_Colors': {
                    '_Color': {'r': 1.0, 'g': None, 'b': 0.5, 'a': None},
                },
                'm_TexEnvs': {
                    '_MainTex': {'m_Texture': {'Name': 'Hair_Color#5678', 'IsNull': False}},
                },
            },
        }
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'Avatar_Aglaea_Mat_Hair_D#1234.json'
            p.write_text(json.dumps(payload), encoding='utf-8')
            md = MaterialData(str(p))

        self.assertEqual(md.get('_Cull'), 2)
        self.assertEqual(md.get('_OutlineWidth'), 0.0)
        self.assertEqual(md.get('_Color'), (1.0, 0.0, 0.5, 1.0))
        self.assertEqual(md.variant, 'D')
        self.assertEqual(md.group_key, 'Avatar_Aglaea_Mat_Hair')
        self.assertEqual(md.kind, KIND_HAIR)

    def test_kind_with_hash_suffix(self):
        with tempfile.TemporaryDirectory() as d:
            for stem, shader, expected in (
                ('Body_Mat_Face#99', '', KIND_FACE),
                ('Char_Weapon_S#12', '', KIND_WEAPON),
                ('Char_Body_D#33', '', KIND_BASE),
            ):
                p = Path(d) / f'{stem}.json'
                p.write_text(json.dumps({
                    'm_Shader': {'Name': shader},
                    'm_SavedProperties': {'m_TexEnvs': {'_MainTex': {'m_Texture': {'Name': 'T'}}}},
                }), encoding='utf-8')
                self.assertEqual(MaterialData(str(p)).kind, expected)

    def test_texture_index_extension_priority(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for ext in ('.dds', '.jpg', '.tga', '.png'):
                (root / f'Hero_Tex{ext}').write_bytes(b'x')
            idx = TextureIndex()
            idx.add_dir(str(root))
            found = idx.find('Hero_Tex#42')
            self.assertIsNotNone(found)
            self.assertTrue(found.endswith('Hero_Tex.png'))


if __name__ == '__main__':
    unittest.main()
