"""Rendered PIE comparison. Actual abilities, cooldowns and cast-school snapshots; no damage overrides."""
import unreal as u,json,time,traceback,os
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'RogueArrowComparison'/os.environ.get('UMBRA_ARROW_TAKE','Take01')
out.mkdir(exist_ok=False)
L=u.UmbraSkillEditorLibrary
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level('/Game/Characters/Rogue/Maps/L_SparrowPrototype')
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
r={'frames':[],'cases':[],'audio_audition':False,'school_fixture':'transient equipment through existing EquipInstance helper','damage_overrides':False}
cases=[(skill,school,element) for skill in [0,1] for school,element in [('Base',-1),('Ice',2),('Fire',0),('Poison',4)]]
giant_review=os.environ.get('UMBRA_GIANT_REVIEW')=='1'
polish_review=os.environ.get('UMBRA_TRAIL_POLISH')=='1'
giant_start=1
if giant_review:
    cases=[(1,'Poison',4),(1,'Base',-1),(1,'Ice',2),(1,'Fire',0),(1,'Poison',4)]
    r['scope']='First normal N, then four visual-only giant candidates; no skill-tree integration or combat changes'
    giant_definition=u.load_asset('/Game/Skills/Rogue/DA_PenetratingShot')
    if polish_review:
        cases=[(0,'Base',-1),(0,'Poison',4)]+[(1,s,e) for s,e in [('Base',-1),('Ice',2),('Fire',0),('Poison',4)]]+[(1,s,e) for s,e in [('Base',-1),('Ice',2),('Fire',0),('Poison',4)]]
        giant_start=6
        r['scope']='Normal base rapid, four normal penetrating, four independent giant visual candidates; bounded native trails'
        cases.append((1,'Base',-1))
        if os.environ.get('UMBRA_NEUTRAL_REVIEW')=='1':
            cases=[(0,'Base',-1),(1,'Base',-1),(1,'Base',-1),(1,'Base',-1)]
            giant_start=2
            r['scope']='Neutral quick and penetrating, giant neutral and thin wall; other schools already recorded separately'
        wall=u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.StaticMeshActor,u.Vector(20000,0,0))
        wall.set_actor_label('ArrowTrailThinWall')
        wall.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube'))
        wall.static_mesh_component.set_editor_property('mobility',u.ComponentMobility.MOVABLE)
        wall.set_actor_scale3d(u.Vector(3,.02,3))
        wall.set_actor_enable_collision(False);wall.set_actor_hidden_in_game(True)
state='warm';started=stamp=time.monotonic();busy=False;p=world=None;index=0;last_frame=-1;case=None;targets=[]
def finish(error=''):
    global state,stamp
    r.update(status='failed' if error else 'recorded_pending_visual_review',error=error)
    (out/'evidence.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    if p:L.set_lab_hardware_input_enabled(p,True)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    state='shutdown';stamp=time.monotonic()
def tick(dt):
    global state,stamp,busy,p,world,index,last_frame,case,targets
    if busy:return
    busy=True
    try:
        if state=='shutdown':
            if level.is_in_play_in_editor() or time.monotonic()-stamp<3:return
            u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
            u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor();return
        assert time.monotonic()-started<240,'timeout '+state
        if state=='warm':
            if time.monotonic()-stamp<4:return
            level.editor_request_begin_play();state='wait';stamp=time.monotonic();return
        if not level.is_in_play_in_editor():return
        world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
        if not p:return
        t=u.GameplayStatics.get_time_seconds(world)
        if state=='wait':
            if time.monotonic()-stamp<8:return
            assert L.set_lab_hardware_input_enabled(p,False)
            u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 0')
            u.SystemLibrary.execute_console_command(world,'t.MaxFPS 30')
            p.get_controller().remove_attribute_debug_panel()
            p.get_component_by_class(u.SpringArmComponent).set_editor_property('target_arm_length',1150.)
            targets=list(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter))
            targets.sort(key=lambda a:(a.get_actor_location()-p.get_actor_location()).length())
            assert len(targets)>=2,'need two existing targets'
            # Arrange two existing training targets in the shooting corridor for visual comparison.
            for i,a in enumerate(targets):
                a.set_actor_location(p.get_actor_location()+u.Vector(0,500+i*260,0) if i<2 else p.get_actor_location()+u.Vector(4000+i*200,0,0),False,True)
            r['player']=p.get_class().get_path_name();r['anim']=p.mesh.get_anim_instance().get_class().get_path_name()
            if polish_review:
                assert L.configure_element_school_test(p,0,-1)
                assert L.activate_sparrow_test_skill(p,0,targets[1].get_actor_location()-u.Vector(0,0,90))
                state='prewarm_quick';stamp=t;r['prewarm']='Two real casts, each followed by 8 seconds; no cooldown override';return
            state='setup'
        if state=='prewarm_quick':
            if t-stamp<8:return
            assert L.configure_element_school_test(p,1,-1)
            assert L.activate_sparrow_test_skill(p,1,targets[1].get_actor_location()-u.Vector(0,0,90))
            state='prewarm_pen';stamp=t;return
        if state=='prewarm_pen':
            if t-stamp<8:return
            state='setup'
        if state=='setup':
            if index>=len(cases):finish();return
            slot,school,element=cases[index]
            if polish_review and index==len(cases)-1:
                wall=next(a for a in u.GameplayStatics.get_all_actors_of_class(world,u.StaticMeshActor) if a.get_actor_label()=='ArrowTrailThinWall')
                wall.set_actor_location(p.get_actor_location()+u.Vector(0,350,80),False,True)
                wall.set_actor_enable_collision(True);wall.set_actor_hidden_in_game(False)
            if giant_review and index==giant_start:
                # In-memory presentation fixture only. Never save the formal DA.
                base=giant_definition.get_editor_property('arrow_base_visual')
                body_scale=1.7 if polish_review else 2.5
                base.set_editor_property('scale',u.Vector(body_scale,body_scale,body_scale))
                if polish_review:base.set_editor_properties(dict(trail_length=750.,trail_seconds=.32,trail_width=24.,impact_scale=u.Vector(.65,.65,.65)))
                giant_definition.set_editor_property('arrow_base_visual',base)
                rows=giant_definition.get_editor_property('arrow_school_visuals')
                for key in list(rows):
                    v=rows[key];v.set_editor_property('scale',u.Vector(body_scale,body_scale,body_scale))
                    if polish_review:v.set_editor_properties(dict(trail_length=750.,trail_seconds=.32,trail_width=32. if key==u.UmbraWeaponDamageType.COLD else 24.,impact_scale=u.Vector(.65,.65,.65)))
                    if key==u.UmbraWeaponDamageType.FIRE:
                        parameters=v.get_editor_property('flight_float_parameters')
                        parameters['User.Tail']=3.2
                        v.set_editor_property('flight_float_parameters',parameters)
                    rows[key]=v
                giant_definition.set_editor_property('arrow_school_visuals',rows)
                r['giant_visuals']={'base':str(base),'schools':str(rows),'saved':False}
            assert L.configure_element_school_test(p,slot,element),'school equipment fixture'
            case={'skill':'RapidFire' if slot==0 else 'PenetratingShot','school':school,'start':t,'arrows':{},'health_before':[L.read_test_attribute(a,'Health') for a in targets[:2]]}
            case['giant_candidate']=giant_review and index>=giant_start
            case['thin_wall']=polish_review and index==len(cases)-1
            r['cases'].append(case);stamp=t;state='ready'
        elapsed=t-stamp
        if state in ['ready','run']:
            if t-last_frame>=.065:
                f='frame_%05d.png'%len(r['frames'])
                ok=u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(out/f))
                r['frames'].append({'file':f,'t':t,'case':index,'ok':bool(ok)})
                last_frame=t
            for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraArrow):
                if a.get_owner()!=p:continue
                key=a.get_name()
                if key not in case['arrows']:
                    if case.get('giant_candidate') and case['school']=='Ice' and not polish_review:
                        trail=u.load_asset('/Game/Asset/SlashTrailElemental/Niagara/SlashTrail/NS_SlashTrail_Ice')
                        extra=u.NiagaraFunctionLibrary.spawn_system_attached(trail,a.root_component,'None',u.Vector(),u.Rotator(),u.AttachLocation.KEEP_RELATIVE_OFFSET,True)
                        assert extra,'ice giant candidate trail'
                        case['extra_trail']='NS_SlashTrail_Ice; presentation fixture follows actual arrow; not saved'
                    case['arrows'][key]={'first':t,'fx':[str(c.get_asset()) for c in a.get_components_by_class(u.NiagaraComponent)]}
        if state=='ready' and elapsed>1:
            slot=cases[index][0]
            assert L.activate_sparrow_test_skill(p,slot,targets[1].get_actor_location()-u.Vector(0,0,90)),'ability rejected '+str(index)
            case['cast']=t;state='run'
        if state=='run' and elapsed>8:
            if polish_review:
                case['trails_after_recovery']=len(u.GameplayStatics.get_all_actors_of_class(world,u.UmbraArrowTrail))
                assert case['trails_after_recovery']==0,'residual trails after recovery'
            case['health_after']=[L.read_test_attribute(a,'Health') for a in targets[:2]]
            assert case['arrows'],'no actual arrows '+str(index)
            index+=1;state='setup'
    except Exception:finish(traceback.format_exc())
    finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True)
cb=u.register_slate_post_tick_callback(tick)
