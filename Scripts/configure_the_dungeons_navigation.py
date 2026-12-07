"""Build static dungeon navigation and exercise camera tiers/cutaway in PIE. No art edits."""
import unreal as u,json,time,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'DungeonCameraNavigation';out.mkdir(exist_ok=True)
L=u.get_editor_subsystem(u.LevelEditorSubsystem);E=u.get_editor_subsystem(u.UnrealEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
main='/Game/Asset/TheDungeons_MGS/Environments/Map/LV_Dungeon_Main'
r={'map':main};state='load';stamp=start=time.monotonic();busy=False
def xyz(v):return [v.x,v.y,v.z]
def stage(s):
    global state,stamp
    state=s;stamp=time.monotonic();(out/'live.json').write_text(json.dumps({'state':s,'seconds':stamp-start}),encoding='utf8')
def wheel(direction):
    key=u.Key();key.set_editor_property('key_name','MouseScrollDown' if direction>0 else 'MouseScrollUp')
    assert u.UmbraSkillEditorLibrary.inject_target_pointer(pawn,key,True),'Wheel input not handled'
    u.UmbraSkillEditorLibrary.inject_target_pointer(pawn,key,False)
def finish(error=''):
    r.update(result='failed' if error else 'passed',error=error)
    (out/'report.json').write_text(json.dumps(r,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if L.is_in_play_in_editor():L.editor_request_end_play()
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()
def tick(dt):
    global busy,world,pc,pawn,cam,boom,samples,testroof,roofmesh,fixture,boxes,walk_start
    if busy:return
    busy=True
    try:
        assert time.monotonic()-start<900,'Timeout '+state
        t=time.monotonic()-stamp
        if state=='load':
            assert L.load_level(main)
            world=E.get_editor_world();scene=list(A.get_all_level_actors());groups={};samples=[];roofs=[]
            for actor in scene:
                for mesh in actor.get_components_by_class(u.StaticMeshComponent):
                    asset=mesh.get_editor_property('static_mesh')
                    if not asset:continue
                    name=asset.get_name()
                    if '_Ceiling' in name or '_Roof_' in name:roofs.append(dict(actor=actor.get_actor_label(),mesh=name,pos=xyz(mesh.get_world_location())))
                    if not any(word in name for word in ['Floor','Ground','Stairs','Bridge']):continue
                    # Component bounds include packed/instanced geometry; group by original sublevel.
                    origin,extent,_=u.SystemLibrary.get_component_bounds(mesh)
                    key=actor.get_outer().get_outer().get_path_name()
                    groups.setdefault(key,[]).append((xyz(origin-extent),xyz(origin+extent)))
                    samples.append(xyz(origin+u.Vector(0,0,extent.z+30)))
            boxes=[];r['regions']=[];r['roofs']=roofs
            for key,entries in groups.items():
                low=[min(v[0][i] for v in entries)-200 for i in range(3)]
                high=[max(v[1][i] for v in entries)+200 for i in range(3)]
                boxes.append(u.Box(min=u.Vector(*low),max=u.Vector(*high)))
                r['regions'].append(dict(level=key,min=low,max=high,floor_components=len(entries)))
            (out/'geometry.json').write_text(json.dumps(r,indent=2),encoding='utf8')
            assert boxes
            stage('configure');return
        if state=='configure':
            # Loading a map holds AsyncLoadLock until control returns to the editor tick.
            if t<2 or u.NavigationSystemV1.is_navigation_being_built_or_locked(world):return
            assert u.UmbraDungeonNavigationLibrary.configure_dungeon_navigation(world,boxes)
            stage('build');return
        if state=='build':
            if t<3 or u.NavigationSystemV1.is_navigation_being_built(world):return
            r['navigation']=[];navworlds={world.get_path_name():world}
            for actor in A.get_all_level_actors():
                if isinstance(actor,(u.NavMeshBoundsVolume,u.RecastNavMesh)):
                    r['navigation'].append(dict(name=actor.get_actor_label(),cls=actor.get_class().get_name(),bounds=str(actor.get_actor_bounds(False))))
                    navworlds[actor.get_outer().get_outer().get_path_name()]=actor.get_outer().get_outer()
            for asset in navworlds.values():assert u.EditorAssetLibrary.save_loaded_asset(asset,False)
            # Validate projected floor samples and connectivity, retaining failures as evidence.
            points=[]
            for pos in samples[::max(1,len(samples)//100)]:
                projected=u.NavigationSystemV1.project_point_to_navigation(world,u.Vector(*pos),None,None,u.Vector(150,150,350))
                if projected and (projected-u.Vector(*pos)).length()<450:points.append(projected)
            r['projected_floor_samples']=[xyz(v) for v in points]
            assert len(points)>=5,'Insufficient navigable floor samples'
            r['paths']=[]
            for a in points[:20]:
                options=sorted([b for b in points if (b-a).length()>300],key=lambda b:(b-a).length())[:1]
                for b in options:
                    path=u.NavigationSystemV1.find_path_to_location_synchronously(world,a,b)
                    r['paths'].append(dict(start=xyz(a),end=xyz(b),valid=bool(path and path.is_valid()),partial=bool(path and path.is_partial()),points=len(path.path_points) if path else 0))
            assert any(v['valid'] and not v['partial'] for v in r['paths']),'No complete navigation path'
            (out/'navigation.json').write_text(json.dumps(r,indent=2),encoding='utf8')
            fixture=A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,100000))
            fixture.tags=[u.Name('UmbraCameraRoof'),u.Name('UmbraCameraTestFixture')]
            fixture.static_mesh_component.set_static_mesh(u.load_asset('/Engine/BasicShapes/Cube.Cube'))
            fixture.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
            fixture.static_mesh_component.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
            fixture.set_actor_scale3d(u.Vector(5,5,.2))
            L.editor_request_begin_play();stage('pie');return
        if state=='pie':
            if t<8 or not E.get_game_world():return
            game=E.get_game_world();pc=u.GameplayStatics.get_player_controller(game,0);pawn=u.GameplayStatics.get_player_pawn(game,0);assert pawn
            pawn.get_component_by_class(u.CharacterMovementComponent).disable_movement()
            cam=pc.get_component_by_class(u.UmbraCameraPresentationComponent);assert cam
            boom=pawn.get_component_by_class(u.SpringArmComponent);assert boom
            r['camera']={'pawn':pawn.get_class().get_path_name(),'medium':cam.get_medium_distance(),'initial':boom.target_arm_length,'initial_tier':cam.get_zoom_tier()}
            r['camera']['player_position']=xyz(pawn.get_actor_location())
            assert cam.get_zoom_tier()==1 and abs(boom.target_arm_length-cam.get_medium_distance())<.1
            cam.set_editor_property('enable_roof_cutaway',False);stage('before_shot');return
        if state=='before_shot' and t>1:
            u.SystemLibrary.execute_console_command(E.get_game_world(),'HighResShot 1280x720 filename="'+(out/'cutaway_before.png').as_posix()+'"')
            stage('enable');return
        if state=='enable' and t>1:
            cam.set_editor_property('enable_roof_cutaway',True);stage('after_shot');return
        if state=='after_shot' and t>2:
            u.SystemLibrary.execute_console_command(E.get_game_world(),'HighResShot 1280x720 filename="'+(out/'cutaway_after.png').as_posix()+'"')
            stage('zoom_start');return
        if state=='zoom_start' and t>1:
            wheel(-1);stage('near');return
        if state=='near' and t>1:
            r['camera']['near']=boom.target_arm_length
            assert abs(boom.target_arm_length-cam.get_medium_distance()*.75)<.1
            wheel(-1);assert cam.get_zoom_tier()==0
            wheel(1);wheel(1);stage('far');return
        if state=='far' and t>1:
            r['camera']['far']=boom.target_arm_length
            assert abs(boom.target_arm_length-cam.get_medium_distance()*1.3)<.1
            wheel(1);assert cam.get_zoom_tier()==2
            wheel(-1);stage('medium');return
        if state=='medium' and t>1:
            assert abs(boom.target_arm_length-cam.get_medium_distance())<.1
            r['camera']['authored_roofs_cut']=cam.get_cutaway_count()
            u.SystemLibrary.execute_console_command(E.get_game_world(),'HighResShot 1280x720 filename="'+(out/'camera_medium.png').as_posix()+'"')
            # Transient roof proves collision-free meshes still cut, without touching vendor art.
            game=E.get_game_world();camera=u.GameplayStatics.get_player_camera_manager(game,0).get_camera_location()
            r['camera']['camera_position']=xyz(camera);r['camera']['ray_meshes']=[]
            direction=pawn.get_actor_location()-camera
            for actor in u.GameplayStatics.get_all_actors_of_class(game,u.Actor):
                for mesh in actor.get_components_by_class(u.StaticMeshComponent):
                    if not mesh.static_mesh:continue
                    origin,extent,_=u.SystemLibrary.get_component_bounds(mesh);lo=xyz(origin-extent);hi=xyz(origin+extent);mn=0.;mx=1.
                    for i,(c,d) in enumerate(zip(xyz(camera),xyz(direction))):
                        if abs(d)<.001:
                            if c<lo[i] or c>hi[i]:mx=-1;break
                        else:
                            a=(lo[i]-c)/d;b=(hi[i]-c)/d;mn=max(mn,min(a,b));mx=min(mx,max(a,b))
                    if mn<=mx:r['camera']['ray_meshes'].append(dict(mesh=mesh.static_mesh.get_name(),label=actor.get_actor_label(),min=lo,max=hi))
            testroof=next(a for a in u.GameplayStatics.get_all_actors_of_class(game,u.StaticMeshActor) if a.actor_has_tag('UmbraCameraTestFixture'))
            testroof.set_actor_location((camera+pawn.get_actor_location())*.5,False,False);roofmesh=testroof.static_mesh_component
            roofmesh.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
            stage('roof');return
        if state=='roof' and t>2:
            assert cam.get_cutaway_count()==r['camera']['authored_roofs_cut']+1,'Roof did not cut'
            r['camera']['roof_hidden']=True;r['camera']['roof_count']=cam.get_cutaway_count()
            assert roofmesh.get_collision_enabled()==u.CollisionEnabled.NO_COLLISION
            testroof.set_actor_location(pawn.get_actor_location()+u.Vector(5000,5000,1000),False,False)
            stage('restore');return
        if state=='restore' and t>1:
            assert cam.get_cutaway_count()==r['camera']['authored_roofs_cut'],'Roof did not restore'
            r['camera']['roof_restored']=True
            testroof.destroy_actor()
            route=next(v for v in r['paths'] if v['valid'] and not v['partial'])
            half=pawn.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_half_height()
            walk_start=u.Vector(*route['start'])+u.Vector(0,0,half+2)
            pawn.set_actor_location(walk_start,False,True)
            pawn.get_component_by_class(u.CharacterMovementComponent).set_movement_mode(u.MovementMode.MOVE_WALKING)
            u.AIHelperLibrary.simple_move_to_location(pc,u.Vector(*route['end']))
            stage('walk');return
        if state=='walk' and t>3:
            r['walk']={'start':xyz(walk_start),'end':xyz(pawn.get_actor_location()),'distance_cm':(pawn.get_actor_location()-walk_start).length()}
            assert r['walk']['distance_cm']>50,'Navigation move did not advance'
            assert pawn.get_actor_location().z>walk_start.z-300,'Player fell during walk'
            L.editor_request_end_play();stage('end');return
        if state=='end' and t>2:
            A.destroy_actor(fixture)
            finish()
    except Exception:finish(traceback.format_exc())
    finally:busy=False
u.EditorPythonScripting.set_keep_python_script_alive(True);cb=u.register_slate_post_tick_callback(tick)

