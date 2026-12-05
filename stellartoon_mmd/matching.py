# SPDX-License-Identifier: GPL-3.0-or-later
# MMD 材质 ↔ 游戏材质 自动匹配
import json
import os
import re

import bpy

try:
    import numpy as np
except ImportError:  # Blender 自带 numpy，这里只是保险
    np = None

THUMB = 32
# 平均绝对色差（0~1）低于此值视为同一张贴图
MATCH_THRESHOLD = 0.06
LOOSE_THRESHOLD = 0.25   # 改过色的贴图：足够像且比第二名明显更像（校验宽高比而非精确分辨率）
LOOSE_MARGIN = 1.4

NO_OUTLINE_WORDS = ('目', '瞳', '眼', '睛', 'eye', 'ハイライト', '齒', '齿', '牙', '歯', '舌',
                    'tooth', 'teeth', 'tongue', '白目', '目光', '高光')

_NAME_KIND_HINTS = {
    'FACE': ('face', '顔', '颜', '脸', '面', 'head'),
    'HAIR': ('hair', '髪', '髮', '发'),
    'WEAPON': ('weapon', 'sword', 'blade', 'gun', '剑', '刀', '武器'),
}

_thumb_cache = {}


def mmd_root_of(obj):
    o = obj
    while o is not None:
        if getattr(o, 'mmd_type', '') == 'ROOT':
            return o
        o = o.parent
    return None


def find_armature(obj):
    """从当前选中物体找到模型骨架。"""
    if obj is None:
        return None
    if obj.type == 'ARMATURE':
        return obj
    root = mmd_root_of(obj)
    if root:
        for c in root.children_recursive if hasattr(root, 'children_recursive') else root.children:
            if c.type == 'ARMATURE':
                return c
    if obj.type == 'MESH':
        for m in obj.modifiers:
            if m.type == 'ARMATURE' and m.object:
                return m.object
        if obj.parent and obj.parent.type == 'ARMATURE':
            return obj.parent
    return None


def model_meshes(arm, scene=None):
    """当前场景内由该骨架驱动的所有网格（子物体或带该骨架修改器的网格）。"""
    scene = scene or getattr(bpy.context, 'scene', None)
    pool = scene.objects if scene is not None else bpy.data.objects
    out = []
    for o in pool:
        if o.type != 'MESH':
            continue
        if o.parent == arm or any(m.type == 'ARMATURE' and m.object == arm for m in o.modifiers):
            out.append(o)
    out.sort(key=lambda o: o.name)
    return out


def mmd_display_name(mat):
    mm = getattr(mat, 'mmd_material', None)
    n = getattr(mm, 'name_j', '') if mm else ''
    return n or mat.name


def _find_base_image(mat):
    if not mat or not mat.use_nodes or not mat.node_tree:
        return None
    nodes = mat.node_tree.nodes
    cand = [nodes.get('mmd_base_tex')] + [n for n in nodes if n.type == 'TEX_IMAGE']
    for n in cand:
        if n and getattr(n, 'image', None):
            return n.image
    return None


def base_texture_path(mat):
    """MMD 材质的主贴图磁盘文件路径；若已打包或不在磁盘则返回 None。"""
    img = _find_base_image(mat)
    if img and img.filepath:
        p = bpy.path.abspath(img.filepath, library=img.library)
        if p and os.path.isfile(p):
            return os.path.normpath(p)
    return None


def base_texture_source(mat):
    """返回 (磁盘路径或 None, Blender Image 数据块或 None)，同时兼容 Packed Image。"""
    img = _find_base_image(mat)
    if img is None:
        return None, None
    p = bpy.path.abspath(img.filepath, library=img.library) if img.filepath else ''
    if p and os.path.isfile(p):
        return os.path.normpath(p), img
    if getattr(img, 'packed_file', None) is not None or (hasattr(img, 'size') and img.size[0] > 0 and img.size[1] > 0):
        return None, img
    return None, None


def _sample_image_block(img):
    if np is None or img is None:
        return None
    tmp = None
    try:
        w, h = img.size
        if w == 0 or h == 0:
            # 触发延迟加载/解包
            _ = len(img.pixels)
            w, h = img.size
        if w == 0 or h == 0:
            return None
        tmp = img.copy()
        tmp.scale(THUMB, THUMB)
        buf = np.empty(THUMB * THUMB * 4, dtype=np.float32)
        tmp.pixels.foreach_get(buf)
        arr = buf.reshape(THUMB, THUMB, 4)
        return (arr[:, :, :3].copy(), arr[:, :, 3].copy(), w / h, (w, h))
    except Exception:
        return None
    finally:
        if tmp is not None:
            bpy.data.images.remove(tmp)


def _thumbnail(path):
    if np is None or not path or not os.path.isfile(path):
        return None
    key = (path, os.path.getmtime(path))
    if key in _thumb_cache:
        return _thumb_cache[key]
    img = None
    try:
        img = bpy.data.images.load(path, check_existing=False)
        res = _sample_image_block(img)
    except Exception:
        res = None
    finally:
        if img is not None:
            bpy.data.images.remove(img)
    _thumb_cache[key] = res
    return res


def _thumbnail_from_source(src):
    if isinstance(src, str):
        return _thumbnail(src)
    if isinstance(src, tuple):
        path, img = src
        if path:
            return _thumbnail(path)
        return _sample_image_block(img)
    if hasattr(src, 'pixels'):
        return _sample_image_block(src)
    return None


def _alpha_weighted_rgb_diff(rgb_a, alp_a, rgb_b, alp_b):
    """按 Alpha 权重计算 RGB 平均色差，避免透明背景像素掩盖真实差异。"""
    diff = np.abs(rgb_a - rgb_b)
    weight = np.maximum(alp_a, alp_b)
    w_sum = float(weight.sum())
    if w_sum > 1e-4:
        return float((diff * weight[:, :, None]).sum() / (w_sum * 3.0))
    return float(diff.mean())


def texture_distance(src_a, src_b):
    """两张贴图（路径或 (path, Image)）的差异：0 完全相同，越大越不像。读不到返回 None。"""
    path_a = src_a[0] if isinstance(src_a, tuple) else (src_a if isinstance(src_a, str) else None)
    path_b = src_b[0] if isinstance(src_b, tuple) else (src_b if isinstance(src_b, str) else None)
    if path_a and path_b and os.path.normcase(path_a) == os.path.normcase(path_b):
        return 0.0
    a = _thumbnail_from_source(src_a)
    b = _thumbnail_from_source(src_b)
    if a is None or b is None:
        return None
    d = _alpha_weighted_rgb_diff(a[0], a[1], b[0], b[1])
    if abs(a[2] - b[2]) > 0.01:
        d += 1.0
    return d


def same_aspect_ratio(src_a, src_b):
    a = _thumbnail_from_source(src_a)
    b = _thumbnail_from_source(src_b)
    return a is not None and b is not None and abs(a[2] - b[2]) <= 0.01


def _name_bonus(mat_name, md):
    """材质名称轻权重辅助（最多减少 0.015 距离，用于平局或近似候选打破均势）。"""
    if not mat_name or md is None:
        return 0.0
    low = mat_name.lower()
    bonus = 0.0
    for hint in _NAME_KIND_HINTS.get(getattr(md, 'kind', ''), ()):
        if hint in low:
            bonus += 0.008
            break
    tokens = [t for t in re.split(r'[^a-z0-9]+', getattr(md, 'stem', '').lower()) if len(t) >= 3]
    if any(t in low for t in tokens):
        bonus += 0.007
    return min(bonus, 0.015)


def pick_match(src, candidates, mat_name=''):
    """candidates: [(game_tex_path, data)]。返回 (data, distance, confident) 或 (None, best_d, False)。
    宽松匹配保留宽高比校验、按 Alpha 权重比较可见区，并用材质名提供轻权重辅助。"""
    scored = []
    for tp, md in candidates:
        d = texture_distance(src, tp)
        if d is not None:
            rank_d = max(0.0, d - _name_bonus(mat_name, md))
            scored.append((rank_d, d, tp, md))
    if not scored:
        return None, None, False
    scored.sort(key=lambda x: x[0])
    _r0, d0, tp0, md0 = scored[0]
    if d0 <= MATCH_THRESHOLD:
        return md0, d0, True
    d1 = scored[1][1] if len(scored) > 1 else 9.0
    if d0 <= LOOSE_THRESHOLD and d1 >= d0 * LOOSE_MARGIN and same_aspect_ratio(src, tp0):
        return md0, d0, False
    return None, d0, False


def wants_outline(mat):
    n = (mmd_display_name(mat) + ' ' + mat.name).lower()
    return not any(w.lower() in n for w in NO_OUTLINE_WORDS)


def existing_bindings(meshes):
    """从已应用模型提取 {原 MMD 材质名: (上次绑定的 JSON stem, 是否启用描边)}，便于二次扫描保留结果。"""
    bindings = {}
    for o in meshes:
        orig_raw = o.get('stmmd_orig')
        if not orig_raw:
            continue
        try:
            orig = json.loads(orig_raw)
        except Exception:
            continue
        for i, slot in enumerate(o.material_slots):
            m = slot.material
            orig_name = orig.get(str(i))
            if not m or not m.get('stmmd_char') or not orig_name:
                continue
            json_path = m.get('stmmd_json')
            stem = os.path.splitext(os.path.basename(json_path))[0] if json_path else ''
            outline = not bool(m.get('stmmd_no_outline'))
            if orig_name not in bindings and stem:
                bindings[orig_name] = (stem, outline)
    return bindings


def collect_materials(meshes):
    """收集骨架网格使用的原始 MMD 材质（若已应用 StellarToon，则从 stmmd_orig 反查回原材质）。"""
    seen = []
    for o in meshes:
        orig = {}
        if o.get('stmmd_orig'):
            try:
                orig = json.loads(o['stmmd_orig'])
            except Exception:
                orig = {}
        for i, slot in enumerate(o.material_slots):
            m = slot.material
            if m is None:
                continue
            if m.get('stmmd_char'):
                orig_name = orig.get(str(i))
                src = bpy.data.materials.get(orig_name) if orig_name else None
                if src is not None and src not in seen:
                    seen.append(src)
            elif m not in seen:
                seen.append(m)
    return seen
