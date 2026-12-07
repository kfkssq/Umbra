"""Two isolated screenshots, one per enemy; real UMG trajectory samples. No enemy/BP/map saves."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'ElementalStatusRevision';out.mkdir(exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
L=u.UmbraSkillEditorLibrary
u.SystemLibrary.execute_console_command(editor.get_editor_world(),'t.MaxFPS 30')
review_defaults=[]
for name,folder in [('Knight','DarkKnight'),('Skeleton','Skeleton')]:
    bp=u.load_asset('/Game/Enemies/'+folder+'/BP_'+name+'Normal');assert bp
    component=u.get_default_object(bp.generated_class()).get_editor_property('crowd_control')
    review_defaults.append((component,component.get_editor_property('stun_animation')))
    component.set_editor_property('stun_animation',u.load_asset('/Game/Combat/Elements/Review/Stun/A_'+name+'_StunReview'))
assert not level.is_in_play_in_editor();assert level.load_level('/Game/Maps/L_Prototype')
camera=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.CameraActor,u.Vector())
camera.set_actor_label('TemporaryStatusRevisionCamera')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
u.SystemLibrary.execute_console_command(editor.get_editor_world(),'t.MaxFPS 30')
began=time.monotonic();state='start';index=-1;fx=None;numbers=[];report={'shots':[]}
def finish(error=''):
    global closing,closecb
    report['error']=error;report['result']='failed' if error else 'passed'
    for component,original in review_defaults:component.set_editor_property('stun_animation',original)
    (out/'preview.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.get_editor_subsystem(u.EditorActorSubsystem).destroy_actor(camera)
    u.unregister_slate_post_tick_callback(cb);closing=time.monotonic();closecb=u.register_slate_post_tick_callback(close)
def close(dt):
    if level.is_in_play_in_editor() or time.monotonic()-closing<3:return
    u.unregister_slate_post_tick_callback(closecb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def next_target():
    global index,target,fx,numbers,state,stamp,name
    if fx:fx.destroy_component(target);fx=None
    for n in numbers:n.remove_from_parent()
    numbers=[];index+=1
    if index==2:finish();return
    name=['Knight','Skeleton'][index];target=targets[index]
    for e in targets:
        e.set_actor_hidden_in_game(e!=target);e.set_actor_enable_collision(e==target)
    target.set_actor_location(u.Vector(0,0,100),False,True)
    for key,value in [('MaxHealth',10000.),('Health',10000.),('Toughness',0.),('Shield',0.),('DodgeChance',0.),('BlockChance',0.)]:L.set_skill_test_attribute(target,key,value)
    control=target.get_component_by_class(u.UmbraEnemyControlComponent)
    clip=u.load_asset('/Game/Combat/Elements/Review/Stun/A_'+name+'_StunReview');assert clip
    assert clip.get_editor_property('skeleton')==target.mesh.get_editor_property('skeletal_mesh_asset').get_editor_property('skeleton')
    assert control.get_editor_property('stun_animation')==clip
    focus=target.get_actor_location()+u.Vector(0,0,25)
    view.set_actor_location(focus+u.Vector(280,-360,160),False,True)
    view.set_actor_rotation(u.MathLibrary.find_look_at_rotation(view.get_actor_location(),focus),False)
    vfx=u.load_asset('/Game/Asset/BuffLoop/NS/Vfx_DizzyBlind');assert vfx
    fx=u.NiagaraFunctionLibrary.spawn_system_attached(vfx,target.mesh,'head',u.Vector(0,0,35),u.Rotator(),u.AttachLocation.KEEP_RELATIVE_OFFSET,False)
    assert fx;fx.set_absolute(False,True,False);fx.set_world_rotation(u.Rotator(),False,True);fx.set_world_scale3d(u.Vector(.65,.65,.65))
    stamp=time.monotonic();state='warmup'
def tick(dt):
    global state,world,player,pc,targets,view,stamp,numbers
    try:
        assert time.monotonic()-began<150,'timeout'
        if state=='start':level.editor_request_begin_play();state='wait';return
        if state=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-began<10:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            pc=u.GameplayStatics.get_player_controller(world,0)
            enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            targets=[next(e for e in enemies if e.get_actor_label()=='Formation_'+n+'Normal_R3C2') for n in ['Knight','Skeleton']]
            for e in enemies:
                e.set_editor_property('ai_behavior_enabled',False);e.set_actor_hidden_in_game(True);e.set_actor_enable_collision(False)
            player.set_actor_hidden_in_game(True);player.set_actor_location(u.Vector(900,0,100),False,True)
            view=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.CameraActor) if a.get_actor_label()=='TemporaryStatusRevisionCamera')
            pc.set_view_target_with_blend(view,0.)
            next_target();return
        if state=='warmup' and time.monotonic()-stamp>4:
            target.get_component_by_class(u.UmbraEnemyControlComponent).stun(1.)
            numbers=u.UmbraBurningPreviewLibrary.review_status_numbers(pc,pc.get_editor_property('damage_number_class'),target.get_actor_location()+u.Vector(0,0,100))
            assert len(numbers)==3;stamp=time.monotonic();state='capture';return
        if state=='capture' and time.monotonic()-stamp>.35:
            path=out/(name+'StunAndNumbers.png')
            # The viewport readback helper excludes Slate/UMG. SHOWUI captures the
            # actual floating text as well as the scene in this single shot.
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+path.as_posix()+'" -nosuffix')
            report['shots'].append(str(path));stamp=time.monotonic();state='next';return
        if state=='next' and time.monotonic()-stamp>3:next_target()
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
