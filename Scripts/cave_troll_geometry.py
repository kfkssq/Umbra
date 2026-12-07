"""Read the actual club surface, rather than the empty corners of its bounding box."""
import unreal as u
def vertices(mesh):
 description=mesh.get_static_mesh_description(0)
 assert description,mesh.get_path_name()
 result=[]
 for i in range(description.get_vertex_count()):
  vertex=u.VertexID(id_value=i)
  assert description.is_vertex_valid(vertex),'Imported club must have compact vertex IDs'
  result.append(description.get_vertex_position(vertex))
 return result
