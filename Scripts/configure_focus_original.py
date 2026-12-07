"""UE-only authoring: complete source prefab and isolated held-weapon trail. Default: fire only."""
import unreal as u, json, datetime, shutil, hashlib
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();out=root/'Saved/FocusOriginal';out.mkdir(exist_ok=True)
folder='/Game/Skills/Greystone/FX/'
d=u.load_asset('/Game/Skills/Greystone/DA_BattleFocus')
backup=out/'Backup'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S');backup.mkdir(parents=True)
shutil.copy2(root/'Content/Skills/Greystone/DA_BattleFocus.uasset',backup/'DA_BattleFocus.uasset')
vendor=root/'Content/Asset/SlashTrailElemental'
def hashes():return {str(p.relative_to(vendor)):hashlib.sha256(p.read_bytes()).hexdigest() for p in vendor.rglob('*.uasset')}
before=hashes();styles=dict(d.focus_school_visuals);report={}
schools=[(u.UmbraWeaponDamageType.FIRE,'OriginalFire')]
if '-FocusOtherElements' in u.SystemLibrary.get_command_line():
    schools += [(u.UmbraWeaponDamageType.COLD,'OriginalIce'),(u.UmbraWeaponDamageType.POISON,'PoisonWater')]
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
remaining={}
if '-FocusRemainingElements' in u.SystemLibrary.get_command_line():
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Asset/SlashTrailElemental/Map/Overview')
    map_actors={a.get_name():a for a in actors.get_all_level_actors()}
    for school,name,source,mesh_name,fx_name,material in [
        (u.UmbraWeaponDamageType.LIGHTNING,'OriginalElectric','Electric','SkeletalMeshActor_13','NiagaraActor_5','M_Weapon_Electric'),
        (u.UmbraWeaponDamageType.SHADOW,'OriginalDark','Dark','SkeletalMeshActor_21','NiagaraActor_6','M_Weapon_Dark_')]:
        mesh=map_actors[mesh_name].get_component_by_class(u.SkeletalMeshComponent)
        aura=map_actors[fx_name].get_component_by_class(u.NiagaraComponent)
        assert mesh.get_material(0).get_name()==material and aura.get_asset().get_name()=='NS_Sword_'+source
        bp=u.UmbraSkillEditorLibrary.create_original_orbit_visual(mesh,aura,folder+'BP_BattleFocus_'+name)
        assert bp and u.EditorAssetLibrary.save_loaded_asset(bp,False)
        remaining[name]=(bp,'/Game/Asset/SlashTrailElemental/Niagara/SlashTrail/NS_SlashTrail_'+source)
        schools.append((school,name))
for school,name in schools:
    bp=remaining[name][0] if name in remaining else u.load_asset(folder+'BP_OrbitSword_'+name);assert bp
    actor=actors.spawn_actor_from_class(bp.generated_class(),u.Vector())
    mesh=actor.get_component_by_class(u.SkeletalMeshComponent)
    bounds=mesh.skeletal_mesh_asset.get_bounds();transform=mesh.get_world_transform()
    bottom=u.MathLibrary.transform_location(transform,bounds.origin-u.Vector(0,0,bounds.box_extent.z))
    tip=u.MathLibrary.transform_location(transform,bounds.origin+u.Vector(0,0,bounds.box_extent.z))
    # Fit the whole composition uniformly to the existing held sword; never resize individual emitters.
    scale=(d.focus_trail_tip-d.focus_trail_root).length()/((tip-bottom).length()*.74)
    rotation=u.MathLibrary.make_rot_from_z(d.focus_trail_tip-d.focus_trail_root)
    placement=u.Transform(location=u.Vector(),rotation=rotation,scale=u.Vector(scale,scale,scale))
    placement.translation=d.focus_trail_tip-u.MathLibrary.transform_location(placement,tip)
    actors.destroy_actor(actor)
    source=remaining[name][1] if name in remaining else folder+'NS_OrbitSword_'+name+'Trail'
    destination=folder+'NS_BattleFocus_'+name+'Trail'
    trail=u.load_asset(destination) if u.EditorAssetLibrary.does_asset_exist(destination) else u.EditorAssetLibrary.duplicate_asset(source,destination)
    assert trail and u.UmbraSkillEditorLibrary.bind_original_fire_trail(trail)
    if name in remaining:assert u.UmbraSkillEditorLibrary.extend_original_orbit_trail(trail)
    assert u.EditorAssetLibrary.save_loaded_asset(trail,False)
    style=u.UmbraFocusSchoolVisual();style.set_editor_properties(dict(source_visual=bp.generated_class(),source_transform=placement,trail=trail))
    styles[school]=style
    report[str(school)]={'prefab':bp.get_path_name(),'trail':trail.get_path_name(),'placement':str(placement),'source_tip':str(tip),'scale':scale}
    (out/(name+'Trail.txt')).write_text(u.UmbraSkillEditorLibrary.filter_wave_emitters(trail,[]),encoding='utf8')
d.set_editor_property('focus_school_visuals',styles)
assert u.EditorAssetLibrary.save_loaded_asset(d,False)
assert hashes()==before,'vendor assets changed'
report['vendor_hashes_unchanged']=True
(out/'configuration.json').write_text(json.dumps(report,indent=2),encoding='utf8')
u.SystemLibrary.quit_editor()


