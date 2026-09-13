"""Replace Satyr 4's combined grille/trim meshes with separate bodies.

The replacement STEP is exported in local part coordinates. Convert it with
``convert_step_to_glb.py`` first, then use this script to place its trim and
inner-grille bodies at the original right and left assembly locations.
"""

import argparse

import numpy as np
import trimesh


parser = argparse.ArgumentParser()
parser.add_argument('base', help='Existing assembled Satyr 4 GLB')
parser.add_argument('replacement', help='Converted two-body replacement GLB')
parser.add_argument('output', help='Destination GLB')
args = parser.parse_args()

# The replacement was matched to the original combined meshes using their
# shared CAD surfaces. RMS placement error is below 0.002 mm on both cups.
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


def world_mesh(scene: trimesh.Scene, node_name: str) -> trimesh.Trimesh:
    transform, geometry_name = scene.graph[node_name]
    mesh = scene.geometry[geometry_name].copy()
    mesh.apply_transform(transform)
    return mesh


base = trimesh.load(args.base, force='scene')
replacement = trimesh.load(args.replacement, force='scene')

if set(replacement.graph.nodes_geometry) != {'solid_000', 'solid_001'}:
    raise RuntimeError('Expected a two-body replacement named solid_000 and solid_001')

# solid_000 is the thin trim; solid_001 is the deeper inner grille.
local_trim = world_mesh(replacement, 'solid_000')
local_inner_grille = world_mesh(replacement, 'solid_001')

base.delete_geometry(['solid_017', 'solid_060'])

for mesh, transform, name in (
    (local_inner_grille, RIGHT_TRANSFORM, 'solid_017'),
    (local_inner_grille, LEFT_TRANSFORM, 'solid_060'),
    (local_trim, RIGHT_TRANSFORM, 'solid_087'),
    (local_trim, LEFT_TRANSFORM, 'solid_088'),
):
    placed = mesh.copy()
    placed.apply_transform(transform)
    base.add_geometry(placed, node_name=name, geom_name=name)

base.export(args.output, file_type='glb')
print(f'Exported {len(base.geometry)} meshes to {args.output}')
