"""Add mirrored Satyr 4 outer-grille variants to the assembled GLB."""

import argparse

import numpy as np
import trimesh


parser = argparse.ArgumentParser()
parser.add_argument('base', help='Assembled Satyr 4 GLB')
parser.add_argument('blade_runner', help='Converted Blade Runner grille GLB')
parser.add_argument('brutalist', help='Converted Brutalist grille GLB')
parser.add_argument('steam_punk', help='Converted Steam Punk grille GLB')
parser.add_argument('output', help='Destination GLB')
args = parser.parse_args()

# The variant files share the local coordinate system used by the split
# grille/trim CAD export. These transforms place that system into the original
# right and left Satyr 4 cup assemblies.
RIGHT_TRANSFORM = np.array([
    [0.982020040138, -0.164866669126, -0.091954457093, -32.797339600128],
    [0.180085088203, 0.964254985315, 0.194375112350, -80.231374118093],
    [0.056621566339, -0.207439882148, 0.976607748034, 3.476924530391],
    [0.0, 0.0, 0.0, 1.0],
])
LEFT_TRANSFORM = np.array([
    [-0.982007375529, -0.164920840979, -0.091992557401, 32.798948169558],
    [0.180144844956, -0.964248624870, -0.194351290895, -80.234069162479],
    [0.056651118633, 0.207426386092, -0.976608900794, 3.479662623225],
    [0.0, 0.0, 0.0, 1.0],
])


def only_world_mesh(path: str) -> trimesh.Trimesh:
    scene = trimesh.load(path, force='scene')
    nodes = list(scene.graph.nodes_geometry)
    if len(nodes) != 1:
        raise RuntimeError(f'Expected one grille body in {path}; found {len(nodes)}')
    transform, geometry_name = scene.graph[nodes[0]]
    mesh = scene.geometry[geometry_name].copy()
    mesh.apply_transform(transform)
    return mesh


base = trimesh.load(args.base, force='scene')
variant_names = [f'replacement_{index:03d}' for index in range(100, 106)]
existing_variants = [name for name in variant_names if name in base.geometry]
if existing_variants:
    base.delete_geometry(existing_variants)

for source, right_name, left_name in (
    (args.blade_runner, 'replacement_100', 'replacement_101'),
    (args.brutalist, 'replacement_102', 'replacement_103'),
    (args.steam_punk, 'replacement_104', 'replacement_105'),
):
    local_mesh = only_world_mesh(source)
    for transform, name in ((RIGHT_TRANSFORM, right_name), (LEFT_TRANSFORM, left_name)):
        placed = local_mesh.copy()
        placed.apply_transform(transform)
        base.add_geometry(placed, node_name=name, geom_name=name)

base.export(args.output, file_type='glb')
print(f'Exported {len(base.geometry)} meshes to {args.output}')
