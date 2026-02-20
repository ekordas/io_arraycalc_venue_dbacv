bl_info = {
    "name": "Export D&B ArrayCalc Venue (.dbacv)",
    "author": "Leon Eckardt",
    "version": (0, 1, 0),
    "blender": (3, 5, 0),
    "location": "File > Import",
    "description": "Export D&B ArrayCalc Venue (.dbacv)",
    "category": "Import-Export",
    "tracker_url": ""
}


import bpy
from bpy.types import Operator
from bpy.props import StringProperty, BoolProperty, CollectionProperty
from bpy_extras.io_utils import ImportHelper
from datetime import date
import os
import xml.etree.ElementTree as ET
import bmesh
#from io_mesh_ply import import_ply



class SCENE_Add_ArryCalc_Collections(Operator):
    bl_idname = "scene.arraycalc_add_collections"
    bl_label = "Add Collections for ArrayCalc Geometry Types"
    bl_options = {'REGISTER', 'UNDO'}

    def add_collection_to_scene(self, context, name):
        if not name in bpy.data.collections:
            bpy.data.collections.new(name)
        col = bpy.data.collections[name]
        if not name in context.scene.collection.children:
            context.scene.collection.children.link(col)

    def execute(self, context):
        for name in ["Listening","Obstacle", "Structure"]:
            self.add_collection_to_scene(context, name)
        return {'FINISHED'}


class EXPORT_ARRAYCLAC_DBACV_OT(Operator, ImportHelper):
    """Create a new Mesh Object"""
    bl_idname = "export_mesh.arraycalc_dbacv"
    bl_label = "Export D&B ArrayCalc Venue .dbacv"
    bl_options = {'REGISTER'}

    filename_ext = ".dbacv"
    filter_glob: StringProperty(default="*.dbacv", options={'HIDDEN'})


    directory: StringProperty()

    use_modifieres: BoolProperty(default=False, name="Use Modifiers")

    use_save_texture: BoolProperty(default=False, name="Save Textures")
            

    def execute(self, context):
        if not "Listening" in bpy.data.collections:
            self.report({'WARNING'}, "Add ArrayCalc Collections via Add Menu")
            return {'CANCELLED'}

        context.window.cursor_set('WAIT')

        arrayCalc = root = ET.Element('ArrayCalc', Version="10.26.4")
        project = ET.SubElement(arrayCalc, 'Project', Name=os.path.basename(bpy.data.filepath))
        ET.SubElement(project, 'Date', text=date.today().strftime('%d.%m.%Y'))
        ET.SubElement(project, 'Author')
        ET.SubElement(project, 'Comments')

        venue = ET.SubElement(arrayCalc, "Venue", Version="9")
        ET.SubElement(venue, 'Comments')
        orderIndex = 1

        arrayCalc_collections = [
            bpy.data.collections['Listening']
        ]
        if "Obstacle" in bpy.data.collections:
            arrayCalc_collections.append(bpy.data.collections['Obstacle'])
        if "Structure" in bpy.data.collections:
            arrayCalc_collections.append(bpy.data.collections['Structure'])

        for col in arrayCalc_collections:
            PlaneType=1
            if col.name == 'Obstacle':
                PlaneType=2
            elif col.name == 'Structure':
                PlaneType=4
            
            for obj in col.objects:
                if not obj.type == 'MESH':
                    continue

                obj_id = 0

                data = obj.data
                bm = bmesh.new()
                bm.from_mesh(data)
                bmesh.ops.triangulate(bm, faces=bm.faces)
                # to_triangulate = []
                # for face in bm.faces:
                #     if len(face.verts) > 4:
                #         to_triangulate.append(face)
                # bmesh.ops.triangulate(bm, faces=to_triangulate)
                
                for polygon in bm.faces:
                    
                    if len(polygon.verts) == 3:
                        roomObject = ET.SubElement(venue, "RoomObject", 
                                                    OrderIndex=str(orderIndex),
                                                    PlaneType=str(PlaneType),
                                                    Locked="0",
                                                    Enabled="1",
                                                    Transparent="1",
                                                    ParentVenueObjectId="0",
                                                    Shape="6",
                                                    Color="4281636817",
                                                    PrintColor="4278190080",
                                                    Name=obj.name + "{:03}".format(polygon.index),
                                                    ListenerHeight="1.7")
                        ET.SubElement(roomObject, "Origin",x=str(obj.location[0]),
                                    y=str(obj.location[1]),
                                    z=str(obj.location[2]))
                        ET.SubElement(roomObject, "Rotation",x="0",y="0", z="0")
                        ET.SubElement(roomObject, "Scaling", x="1",y="1", z="1")
                        for i in range(3):
                            co = polygon.verts[i].co
                            ET.SubElement(roomObject, "P"+ str(i+1),x=str(co[0]),y=str(co[1]), z=str(co[2]))
                    
                    
                # for polygon in data.polygons:
                #     if len(polygon.vertices) == 3:
                #         roomObject = ET.SubElement(venue, "RoomObject", 
                #                                     OrderIndex=str(orderIndex),
                #                                     PlaneType="1",
                #                                     Locked="0",
                #                                     Enabled="1",
                #                                     Transparent="1",
                #                                     ParentVenueObjectId="0",
                #                                     Shape="6",
                #                                     Color="4281636817",
                #                                     PrintColor="4278190080",
                #                                     Name=obj.name,
                #                                     ListenerHeight="1.7")
                #         ET.SubElement(roomObject, "Origin",x=str(obj.location[0]),
                #                       y=str(obj.location[1]),
                #                       z=str(obj.location[2]))
                #         ET.SubElement(roomObject, "Rotation",x="0",y="0", z="0")
                #         ET.SubElement(roomObject, "Scaling", x="1",y="1", z="1")
                #         for i in range(3):
                #             id = polygon.vertices(id)
                #             co = obj.data.vertices[id].co
                #             ET.SubElement(roomObject, "P"+ str(i+1),x=str(co[0]),y=str(co[1]), z=str(co[2]))
                #     if len(polygon.vertices) == 4:
                #         roomObject = ET.SubElement(venue, "RoomObject",
                #                                     OrderIndex=str(orderIndex),
                #                                     PlaneType="1",
                #                                     Locked="0",
                #                                     Enabled="1",
                #                                     Transparent="1",
                #                                     ParentVenueObjectId="0",
                #                                     Shape="1",
                #                                     Color="4281636817",
                #                                     PrintColor="4278190080",
                #                                     Name=obj.name,
                #                                     ListenerHeight="1.7")
                #         ET.SubElement(roomObject, "Origin",x=str(obj.location[0]),
                #                       y=str(obj.location[1]),
                #                       z=str(obj.location[2]))
                #         ET.SubElement(roomObject, "Rotation",x="0",y="0", z="0")
                #         ET.SubElement(roomObject, "Scaling", x="1",y="1", z="1")
                #         for i in range(4):
                #             id = polygon.vertices[i]
                #             co = obj.data.vertices[id].co
                #             ET.SubElement(roomObject, "P"+ str(i+1),x=str(co[0]),y=str(co[1]), z=str(co[2]))
                #     if len(polygon.vertices) > 4:
                #         pass
                        
                    if obj_id == 0:
                        obj_id = orderIndex
                    orderIndex += 1
        
        tree = ET.ElementTree(arrayCalc)
        tree.write(self.filepath)
        context.window.cursor_set('DEFAULT')
        return {'FINISHED'}

# Registration

def ui_export(self, context):
    self.layout.operator(
        EXPORT_ARRAYCLAC_DBACV_OT.bl_idname)

def ui_add_collections(self, context):
    self.layout.operator(
        SCENE_Add_ArryCalc_Collections.bl_idname)

def register():
    bpy.utils.register_class(EXPORT_ARRAYCLAC_DBACV_OT)
    bpy.utils.register_class(SCENE_Add_ArryCalc_Collections)
    bpy.types.TOPBAR_MT_file_export.append(ui_export)
    bpy.types.VIEW3D_MT_add.append(ui_add_collections)


def unregister():
    bpy.utils.unregister_class(EXPORT_ARRAYCLAC_DBACV_OT)
    bpy.utils.unregister_class(SCENE_Add_ArryCalc_Collections)
    bpy.types.TOPBAR_MT_file_export.remove(ui_export)
    bpy.types.VIEW3D_MT_add.remove(ui_add_collections)


if __name__ == "__main__":
    register()
