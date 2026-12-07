"""Read back imported pack, render original main map, and walk the vendor pawn in PIE.
No map, Blueprint or renderer setting is saved by this validation.
"""
import unreal as u,json,time,traceback,hashlib
from pathlib import Path
project=Path(u.Paths.project_dir()).resolve();out=project/'Saved/EternalMistImport'
root='/Game/Asset/CastleofEternalMist';main=root+'/Maps/CastleofEternalMist_Day';crypt=root+'/BP/PackedLevels/PL_Crypt'
reg=u.AssetRegistryHelpers.get_asset_registry();reg.search_all_assets(True)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.UnrealEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
r={'assets':[],'maps':[],'movement':[],'blueprint_errors':[]};state='audit';start=stamp=time.monotonic();busy=False;world=pawn=None;spawn=last=walk_direction=None;leg=0
followup='-EMFollowup' in u.SystemLibrary.get_command_line()
if followup:
    r=json.loads((out/'verification-first-walk.json').read_text(encoding='utf8'))
    r['prior_walk_warning']=r.pop('error','');r['movement']=[];r['followup_scope']='Reuse completed asset audit; repeat short platform walk and inspect crypt.'
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
mapfile=project/'Content/Asset/CastleofEternalMist/Maps/CastleofEternalMist_Day.umap';before=hashlib.sha256(mapfile.read_bytes()).hexdigest()
def vec(v):return [v.x,v.y,v.z]
def stage(s):
    global state,stamp
    state=s;stamp=time.monotonic();(out/'live.json').write_text(json.dumps(dict(state=s,seconds=stamp-start)),encoding='utf8')
def finish(error=''):
    r.update(result='failed' if error else 'passed',error=error,seconds=time.monotonic()-start,map_unchanged=hashlib.sha256(mapfile.read_bytes()).hexdigest()==before)
    (out/'verification.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if L.is_in_play_in_editor():L.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global busy,world,pawn,spawn,last,walk_direction,leg
    if busy:return
    busy=True
    try:
        assert time.monotonic()-start<1200,'Timeout '+state
        t=time.monotonic()-stamp
        if state=='audit':
            if followup:
                assert L.load_level(main)
                assert len(A.get_all_level_actors())==7181
                stage('main_shot');return
            assets=reg.get_assets_by_path(root,recursive=True);assert len(assets)==1662,len(assets)
            opts=u.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
            missing=set();old=set();redirects=[]
            for a in assets:
                path=str(a.package_name)
                if str(a.asset_class_path.asset_name)=='ObjectRedirector':redirects.append(path)
                for dep in reg.get_dependencies(path,opts):
                    dep=str(dep)
                    if not dep.startswith('/Game/'):continue
                    if dep.startswith('/Game/CastleofEternalMist/'):old.add(dep)
                    exists=(project/'Content'/(dep[6:]+'.uasset')).exists() if dep.startswith(('/Game/__ExternalActors__/','/Game/__ExternalObjects__/')) else u.EditorAssetLibrary.does_asset_exist(dep)
                    if dep.startswith('/Game/') and not exists:missing.add(dep)
                obj=a.get_asset();assert obj,path
                row=dict(path=path,cls=str(a.asset_class_path.asset_name))
                if isinstance(obj,u.Blueprint):
                    u.BlueprintEditorLibrary.compile_blueprint(obj);row['compile_status']=str(obj.get_editor_property('status'))
                    if 'ERROR' in row['compile_status']:r['blueprint_errors'].append(path)
                r['assets'].append(row)
            r.update(missing=sorted(missing),old_root=sorted(old),redirectors=redirects,virtual_textures=u.SystemLibrary.get_console_variable_int_value('r.VirtualTextures'))
            assert not missing and not old and not redirects
            assert L.load_level(main)
            scene=list(A.get_all_level_actors());r['maps'].append(dict(path=main,actors=len(scene),camera=str(E.get_level_viewport_camera_info())))
            assert len(scene)==7181,'Main scene actor count changed: '+str(len(scene))
            r['level_instances']=[]
            for a in scene:
                if isinstance(a,u.LevelInstance):
                    r['level_instances'].append(dict(name=a.get_actor_label(),pos=vec(a.get_actor_location())))
            stage('main');return
        if state=='main' and t>45:
            u.AutomationLibrary.take_high_res_screenshot(1600,1000,str(out/'main.png'));stage('main_shot');return
        if state=='main_shot' and t>4:
            assert (out/'main.png').exists();L.editor_request_begin_play();stage('pie_wait');return
        if state=='pie_wait':
            world=E.get_game_world()
            if not world or t<20:return
            pawn=u.GameplayStatics.get_player_character(world,0);assert pawn,'No vendor character'
            walk_direction=pawn.get_actor_forward_vector()*-1.0
            spawn=last=pawn.get_actor_location();r['pawn']=dict(cls=pawn.get_class().get_path_name(),pos=vec(spawn),movement_mode=str(pawn.get_component_by_class(u.CharacterMovementComponent).movement_mode))
            u.SystemLibrary.execute_console_command(world,'HighResShot 1600x1000 filename="'+(out/'play_start.png').as_posix()+'"')
            stage('walk');return
        if state=='walk':
            # Short forward/back movement smoke test only, not proof of a full dungeon route.
            direction=walk_direction if leg==0 else walk_direction*-1.0
            pawn.add_movement_input(direction,1.0,False)
            pos=pawn.get_actor_location();assert pos.z>spawn.z-350,'Pawn fell below spawn platform: '+str(pos)
            if t<0.4:return
            distance=sum((a-b)**2 for a,b in zip(vec(pos),vec(last)))**0.5;r['movement'].append(dict(leg=leg,distance_cm=distance,from_pos=vec(last),to_pos=vec(pos),mode=str(pawn.get_component_by_class(u.CharacterMovementComponent).movement_mode)))
            last=pos;leg+=1
            if leg<2:stage('walk');return
            assert max(v['distance_cm'] for v in r['movement'])>50,'Pawn did not walk'
            pawn.get_component_by_class(u.CharacterMovementComponent).stop_movement_immediately()
            u.SystemLibrary.execute_console_command(world,'HighResShot 1600x1000 filename="'+(out/'play_walk.png').as_posix()+'"');stage('walk_shot');return
        if state=='walk_shot' and t>3:
            L.editor_request_end_play();stage('end_pie');return
        if state=='end_pie' and t>4:
            assert L.load_level(crypt)
            scene=list(A.get_all_level_actors());r['maps'].append(dict(path=crypt,actors=len(scene),camera=str(E.get_level_viewport_camera_info())))
            assert len(scene)==169,'Crypt scene actor count changed: '+str(len(scene))
            # Assembly has no lights; add transient inspection lights, never save.
            for yaw in [35,215]:
                light=A.spawn_actor_from_class(u.DirectionalLight,u.Vector(0,0,3000),u.Rotator(pitch=-45,yaw=yaw))
                light.get_component_by_class(u.DirectionalLightComponent).set_editor_property('intensity',2.0)
            static=[a.get_actor_bounds(False) for a in scene if isinstance(a,u.StaticMeshActor)]
            lo=[min(vec(o)[i]-vec(e)[i] for o,e in static) for i in range(3)];hi=[max(vec(o)[i]+vec(e)[i] for o,e in static) for i in range(3)]
            r['crypt_bounds']=[lo,hi];r['crypt_preview']='Transient inspection lighting; original assembly has no light actors.'
            E.set_level_viewport_camera_info(u.Vector((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,max(hi[0]-lo[0],hi[1]-lo[1])*1.1+hi[2]),u.Rotator(pitch=-90,yaw=0))
            stage('crypt');return
        if state=='crypt' and t>15:
            u.AutomationLibrary.take_high_res_screenshot(1600,1000,str(out/'crypt_structure.png'));stage('crypt_shot');return
        if state=='crypt_shot' and t>3:
            assert (out/'crypt_structure.png').exists();finish('Blueprint compilation failures: '+str(r['blueprint_errors']) if r['blueprint_errors'] else '')
    except Exception:finish(traceback.format_exc())
    finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)
