import open3d as o3d
import numpy as np

print("Próba 3D adathalmaz betöltése...")
dataset = o3d.data.BunnyMesh()
mesh = o3d.io.read_triangle_mesh(dataset.path)


pcd = mesh.sample_points_poisson_disk(number_of_points=5000)

bbox = pcd.get_axis_aligned_bounding_box()
bbox.color = (1, 0, 0) 


points = np.asarray(pcd.points)
y_max = points[:, 1].max()
colors = np.zeros_like(points)
colors[:, 0] = points[:, 1] / y_max 
colors[:, 2] = 1 - (points[:, 1] / y_max)  
pcd.colors = o3d.utility.Vector3dVector(colors)

print("Objektum azonosításának szimulálása...")

o3d.visualization.draw_geometries([pcd, bbox], window_name="3D Azonosítás - Prototípus v1")