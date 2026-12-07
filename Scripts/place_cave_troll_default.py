"""Audit or place the Cave Troll presentation actor in the existing default map."""
import unreal as u,json,sys,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'TrollGolemImport'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
rows=[]
for a in actors.get_all_level_actors():
    p=a.get_actor_location();origin,extent=a.get_actor_bounds(False)
    rows.append(dict(name=a.get_actor_label(),cls=a.get_class().get_name(),location=[p.x,p.y,p.z],origin=[origin.x,origin.y,origin.z],extent=[extent.x,extent.y,extent.z]))
(out/'default_map_audit.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
label='Review_CaveTroll_Golem'
existing=actors.get_all_level_actors()
def transform(a):
    p=a.get_actor_location();r=a.get_actor_rotation();s=a.get_actor_scale3d()
    return [p.x,p.y,p.z,r.pitch,r.yaw,r.roll,s.x,s.y,s.z]
before={a.get_path_name():transform(a) for a in existing if a.get_actor_label()!=label}
matches=[a for a in existing if a.get_actor_label()==label]
assert len(matches)<=1
cls=u.EditorAssetLibrary.load_blueprint_class('/Game/Enemies/CaveTroll/BP_CaveTrollGolemPreview')
assert cls
pos=u.Vector(0,750,-.5)
a=matches[0] if matches else actors.spawn_actor_from_class(cls,pos)
assert a.get_class()==cls
a.set_actor_label(label);a.set_folder_path('Testing/CaveTrollReview')
a.set_actor_location(pos,False,True);a.set_actor_rotation(u.Rotator(pitch=0,yaw=180,roll=0),False)
a.set_actor_scale3d(u.Vector(2.5,2.5,2.5))
a.tags=[u.Name('CaveTrollDefaultMapReview')]
comp=a.get_component_by_class(u.SkeletalMeshComponent)
comp.override_animation_data(u.load_asset('/Game/Enemies/CaveTroll/Animations/A_CT_Idle'),True,True,0.,1.)
comp.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
for c in a.get_components_by_class(u.PrimitiveComponent):c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
after={x.get_path_name():transform(x) for x in actors.get_all_level_actors() if x.get_actor_label()!=label}
assert before==after,'Existing actors changed'
assert level.save_current_level()
assert level.load_level('/Game/Maps/L_Prototype')
check=[x for x in actors.get_all_level_actors() if x.get_actor_label()==label]
assert len(check)==1
report={'map':'/Game/Maps/L_Prototype','label':label,'position':[0,750,-.5],'scale':2.5,'existing_actor_transforms_unchanged':True,'samples':[]}
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
phase=0;stamp=time.monotonic();started=stamp;busy=False;done=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
    global done
    done=True
    report.update(status='failed' if error else 'passed',error=error)
    (out/'default_map_placement.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    u.unregister_slate_post_tick_callback(handle)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global phase,stamp,busy
    if busy or done:return
    busy=True
    try:
        now=time.monotonic();assert now-started<120,'PIE timeout'
        if now-stamp<3:return
        if phase==0:level.editor_request_begin_play();phase=1;stamp=now;return
        world=editor.get_game_world()
        if not world:return
        found=[x for x in u.GameplayStatics.get_all_actors_of_class(world,cls) if x.actor_has_tag('CaveTrollDefaultMapReview')]
        assert len(found)==1
        player=u.GameplayStatics.get_player_pawn(world,0)
        if not player:return
        c=found[0].get_component_by_class(u.SkeletalMeshComponent)
        hand=c.get_socket_location('hand_r')
        report['samples'].append([hand.x,hand.y,hand.z])
        report['player']=str(player.get_actor_location())
        if phase==1:
            phase=2;stamp=now
            u.AutomationLibrary.take_high_res_screenshot(1600,1000,str(out/'DefaultMap_CaveTroll.png'))
        else:
            assert report['samples'][0]!=report['samples'][-1],'Idle did not advance'
            finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
handle=u.register_slate_post_tick_callback(tick)
