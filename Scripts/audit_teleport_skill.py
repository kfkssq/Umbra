import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir())/'TeleportSkill';out.mkdir(exist_ok=True)
b=u.load_asset('/Game/Asset/TeleportationFX/Blueprint/BP_Teleport_4')
(out/'blueprint.txt').write_text(u.UmbraSkillEditorLibrary.describe_template_behavior(b),encoding='utf-8')
r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True)
opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
(out/'dependencies.json').write_text(json.dumps([str(x) for x in r.get_dependencies('/Game/Asset/TeleportationFX/Blueprint/BP_Teleport_4',opts)],indent=2))
a=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(b.generated_class(),u.Vector())
rows=[]
for c in a.get_components_by_class(u.ActorComponent):
 row=dict(name=c.get_name(),type=c.get_class().get_name())
 for p in ['asset','skeletal_mesh_asset','animation_data','animation_mode','relative_location','relative_scale3d']:
  try:row[p]=str(c.get_editor_property(p))
  except:pass
 if isinstance(c,u.SkeletalMeshComponent):row['materials']=[str(x) for x in c.get_materials()]
 rows.append(row)
(out/'components.json').write_text(json.dumps(rows,indent=2));u.log('TELEPORT_AUDIT_DONE')
for prop in ['timelines']:
 try:
  ts=b.get_editor_property(prop)
  for t in ts:
   u.log('TIMELINE '+str(t))
   for tr in t.get_editor_property('float_tracks'):
    u.log('TRACK '+str(tr))
 except Exception as e:u.log(str(e))
anim=u.load_asset('/Game/Asset/TeleportationFX/Demo/ParagonGreystone/Characters/Heroes/Greystone/Animations/Ability_Ultimate')
u.log('ANIM_SKELETON '+str(anim.get_editor_property('skeleton')))
