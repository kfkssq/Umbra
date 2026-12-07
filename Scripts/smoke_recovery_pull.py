"""Actual slot-5 casts against saved knight/skeleton configuration; no captures."""
import unreal as u,time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RecoveryPullReview'
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Maps/L_Prototype')
prev=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
settings=u.get_default_object(u.load_class(None,'/Script/UnrealEd.EditorPerformanceSettings'))
throttle=settings.get_editor_property('bThrottleCPUWhenNotForeground');settings.set_editor_property('bThrottleCPUWhenNotForeground',False)
d=u.load_asset('/Game/Skills/Greystone/DA_StoneRecovery')
began=time.monotonic();stage='start';case=-1;report={'cases':[]};wall=None;cooldown=None
names=['forward','backward','side','diagonal','cancel','wall','late_entry','poise','full_default','full_fire']
indicator_only='-PullIndicatorSmoke' in u.SystemLibrary.get_command_line()
sluggish_only='-SluggishPullSmoke' in u.SystemLibrary.get_command_line()
if indicator_only:names=['forward','refresh','cancel','poise','death']
if sluggish_only:names=['forward','backward','side','diagonal','cancel']
def rings(e):return [c for c in e.get_components_by_class(u.DecalComponent) if c.component_has_tag('Umbra.PullIndicator')]
def now():return u.GameplayStatics.get_time_seconds(world)
def cc(e):return e.get_component_by_class(u.UmbraEnemyControlComponent)
def hp(e):return L.read_test_attribute(e,'Health')
def finish(error=''):
    report.update(error=error,result='failed' if error else 'passed')
    (out/('sluggish-integration.json' if sluggish_only else 'indicator-integration.json' if indicator_only else 'integration.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    if cooldown is not None:u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(cooldown))
    if level.is_in_play_in_editor():level.editor_request_end_play()
    settings.set_editor_property('bThrottleCPUWhenNotForeground',throttle)
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*prev)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global stage,case,world,player,targets,origin,stamp,wall,cooldown,aim,landing_hp,land_stamp
    try:
        assert time.monotonic()-began<240,'timeout '+stage
        if stage=='start':level.editor_request_begin_play();stage='wait';return
        if stage=='wait':
            if time.monotonic()-began<12 or not level.is_in_play_in_editor():return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            origin=player.get_actor_location()+u.Vector(-2000,-2000,0)
            cooldown=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
            u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 1')
            u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
            aim=u.GameplayStatics.get_player_controller(world,0).get_component_by_class(u.UmbraSkillTargetingComponent)
            assert d.recovery_pull_speed==500 and d.recovery_pull_acceleration==1400
            stage='next'
        if stage=='next':
            case+=1
            if case==len(names):finish();return
            if wall:wall.destroy_actor();wall=None
            L.prepare_skill_test(world);player.set_actor_location(origin,False,True)
            # Existing fixture equips a 100 AP main-hand weapon and modifies only
            # slot 1 in this disposable PIE world. Slot 5 tuning remains untouched.
            if names[case]=='full_fire':assert L.configure_periodic_enchantment_test(player,0)
            assert L.configure_element_school_test(player,4,0 if names[case]=='full_fire' else -1)
            all_enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
            targets=[next(e for e in all_enemies if e.get_class().get_name()==n) for n in ['BP_KnightNormal_C','BP_SkeletonNormal_C','BP_KnightElite_C','BP_SkeletonElite_C']]
            for e in all_enemies:e.set_actor_location(origin+u.Vector(5000,5000,0),False,True)
            yaw=[0,180,90,45][min(case,3)]
            for i,e in enumerate(targets):
                assert cc(e).get_editor_property('bSmoothPull'),e.get_name()
                if sluggish_only and case>0:
                    kind='DarkKnight' if i in [0,2] else 'Skeleton'
                    e.mesh.set_anim_instance_class(u.load_class(None,'/Game/Enemies/'+kind+'/Animation/ABP_'+kind+'.ABP_'+kind+'_C'))
                assert '/Review/' not in e.mesh.get_anim_instance().get_class().get_path_name()
                if sluggish_only:
                    original=e.mesh.get_anim_instance()
                    assert original.get_editor_property('pull_play_rate_scale')==1 and original.get_editor_property('pull_max_play_rate')==3
                    kind='DarkKnight' if i in [0,2] else 'Skeleton'
                    e.mesh.set_anim_instance_class(u.load_class(None,'/Game/Enemies/'+kind+'/Review/Pull/ABP_PullSluggish.ABP_PullSluggish_C'))
                    anim=e.mesh.get_anim_instance()
                    assert abs(anim.get_editor_property('pull_play_rate_scale')-.65)<.001
                    assert anim.get_editor_property('pull_max_play_rate')==1.25
                e.set_actor_tick_enabled(True);e.set_editor_property('ai_behavior_enabled',False)
                e.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
                for key,val in [('Health',10000.),('HealthRegen',0.),('MaxToughness',100.),('Toughness',100. if names[case]=='poise' else 0.)]:assert L.set_skill_test_attribute(e,key,val),key
                e.set_actor_location(origin+u.Vector(550 if names[case]!='late_entry' else 900,(i-1.5)*200,30),False,True)
                e.set_actor_rotation(u.Rotator(pitch=0,yaw=yaw,roll=0),False)
            if names[case]=='wall':
                wall=L.spawn_skill_test_wall(player);wall.set_actor_scale3d(u.Vector(.2,12,4));wall.set_actor_location(origin+u.Vector(275,0,100),False,True)
            report['cases'].append(dict(name=names[case],moving=[False]*4,start=[e.get_actor_location().x for e in targets],start_hp=[hp(e) for e in targets]))
            stamp=now();stage='settle';return
        if stage=='settle':
            if now()-stamp<.5:return
            assert L.inject_skill_test_input(player,4),'slot5 activation'
            stamp=now();stage='pull';return
        row=report['cases'][-1];name=names[case];t=now()-stamp
        if stage=='pull':
            for i,e in enumerate(targets):row['moving'][i]|=bool(e.mesh.get_anim_instance().get_editor_property('bPullMoving'))
            if sluggish_only:
                rates=[e.mesh.get_anim_instance().get_editor_property('pull_play_rate') for e in targets]
                assert all(0<=rate<=1.25001 for rate in rates),'sluggish rate cap'
                row['peak_rate']=max(row.get('peak_rate',0),max(rates))
            if indicator_only:
                for i,e in enumerate(targets):
                    active=rings(e);assert len(active)<=1,'duplicate pull decals'
                    if 'PULLED' in str(cc(e).state) and hp(e)>0:
                        assert len(active)==1,'missing pull decal'
                        ring=active[0];assert abs(ring.get_editor_property('decal_size').y-45)<.01
                        delta=ring.get_world_location()-e.get_actor_location()
                        assert delta.x*delta.x+delta.y*delta.y<9,'decal failed to follow feet'
                        key='ring_'+str(i)
                        if key in row:assert row[key]==ring.get_name(),'decal replaced during pull'
                        row[key]=ring.get_name()
                    if name=='poise':assert not active,'immune enemy displayed pull decal'
                    if name=='cancel' and row.get('cancelled') and active:
                        strength=active[0].get_decal_material().get_scalar_parameter_value('Strength')
                        if 0<strength<1:row['fade_observed']=True
                if name=='refresh' and t>.25 and not row.get('refreshed'):
                    for e in targets:assert u.UmbraEnemyRecoveryEditorLibrary.begin_pull_review(e,player,origin,.5)
                    row['refreshed']=True
                if name=='death' and t>.25 and not row.get('killed'):
                    for e in targets:assert L.apply_skill_audio_test_damage(e,50000.)
                    row['killed']=True
            if name=='late_entry' and t>.2 and not row.get('entered'):
                for i,e in enumerate(targets):e.set_actor_location(origin+u.Vector(550,(i-1.5)*200,0),False,True)
                row['entered']=True;row['start']=[e.get_actor_location().x for e in targets]
            if name=='cancel' and t>.25 and not row.get('cancelled'):
                L.interrupt_skill_test(player,False);row['cancelled']=True
            if t<1.3:return
            if indicator_only:
                assert all(not rings(e) for e in targets),'decal leaked after control'
                if name=='cancel':assert row.get('fade_observed'),'fade not observed'
                if name=='death':assert all(hp(e)<=0 for e in targets),'death fixture'
            row['travel']=[row['start'][i]-e.get_actor_location().x for i,e in enumerate(targets)]
            if name in ['wall','poise']:
                assert all(abs(x)<5 for x in row['travel']),str(row)
                assert not any(row['moving']),str(row)
            else:
                assert all(row['moving']),str(row)
                assert all(x>5 and x<460 for x in row['travel']),str(row)
            assert all(not cc(e).is_controlled() for e in targets),'pull release'
            if name.startswith('full_'):stage='aim';return
            L.interrupt_skill_test(player,False);stamp=now();stage='cool';return
        if stage=='aim':
            if not aim.is_targeting():assert t<8,'aim missing';return
            aim.set_component_tick_enabled(False)
            point=origin-u.Vector(0,0,player.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height())
            assert aim.update_target_location(point)
            key=u.Key();key.import_text('LeftMouseButton');L.inject_target_pointer(player,key,True);L.inject_target_pointer(player,key,False)
            stamp=now();stage='land';return
        if stage=='land':
            if not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraRecoveryLava):assert t<4,'landing missing';return
            assert all(hp(e)<row['start_hp'][i] for i,e in enumerate(targets)),'landing damage'
            landing_hp=[hp(e) for e in targets];row['landing']=True;stamp=now();stage='lava';return
        if stage=='lava':
            if .6<t<1.4:
                row['periodic_hp']=[hp(e) for e in targets]
                row['burn']=all(hp(e)<landing_hp[i] for i,e in enumerate(targets))
                row['neutral_unchanged']=all(abs(hp(e)-landing_hp[i])<.01 for i,e in enumerate(targets))
            if d.recovery_eruption_delay+.2<t<d.recovery_eruption_delay+.7:row['launch']=all('AIRBORNE' in str(cc(e).state) for e in targets)
            if t<12:return
            assert row.get('burn' if name=='full_fire' else 'neutral_unchanged') and row.get('launch'),str(row)
            assert not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraRecoveryLava),'lava cleanup'
            assert all(not cc(e).is_controlled() for e in targets),'recovery cleanup'
            aim.set_component_tick_enabled(True);stamp=now();stage='cool';return
        if stage=='cool' and t>.8:row['passed']=True;stage='next'
    except Exception:finish(traceback.format_exc())
u.EditorPythonScripting.set_keep_python_script_alive(True);handle=u.register_slate_post_tick_callback(tick)
