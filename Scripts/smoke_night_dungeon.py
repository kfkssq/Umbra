"""Real navigation/combat acceptance. No attribute writes, no spawned test enemies, no cooldown override."""
import unreal as u,json,time,math,traceback
from pathlib import Path
L=u.UmbraSkillEditorLibrary
OUT=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/A_Dungeon'
rogue='-NightRogue' in u.SystemLibrary.get_command_line()
name='rogue' if rogue else 'greystone'
OUT=OUT/name;OUT.mkdir(exist_ok=True)
MAP='/Game/Dungeons/AshenMonastery/Maps/L_AshenVigil_'+('Rogue' if rogue else 'Demo')
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert level.load_level(MAP)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
report={'map':MAP,'route':[],'samples':[],'combat':[],'limitations':['script-driven navigation and ability input, not manual play','no audio audition']}
route=[(-300,450,'interact',0),(3000,0,'encounter',0),(4600,300,'supply',1),(5300,0,'walk',-1),(6500,800,'encounter',1),(6500,4400,'encounter',2),(6500,4900,'interact',2),(6500,5030,'pickup',2),(10300,4400,'walk',-1),(10300,800,'encounter',3),(13600,1100,'supply',3),(17500,800,'encounter',4),(17900,1300,'interact',4),(17900,1430,'pickup_full',4),(18800,800,'exit',5)]
state='start';start=time.monotonic();world=p=pc=director=None;index=0;stamp=0;last_action=-10;last_sample=-10;last_frame=-10;skill=0;frames=0;pressed=None;press_time=0;skill_pressed=None;skill_press_time=0
u.EditorPythonScripting.set_keep_python_script_alive(True)
def key(name):
    k=u.Key();k.set_editor_property('key_name',name);return k
def now():return u.GameplayStatics.get_time_seconds(world)
def attr(a,n):return L.read_test_attribute(a,n)
def shot(label):
    u.UmbraSurvivalTestLibrary.capture_survival_viewport(p,str(OUT/(label+'.png')))
    if not label.startswith('combat_'):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename='+chr(34)+str(OUT/(label+'_hud.png'))+chr(34)+' -nosuffix')
def finish(error=''):
    report.update(status='failed' if error else 'passed',error=error,wall_seconds=time.monotonic()-start)
    if director:report.update(cleared=list(director.cleared_encounters),used=list(director.used_interactions),completed=director.completed,game_seconds=director.completion_seconds)
    (OUT/'acceptance.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if error:u.log_error(error)
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(cb);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global state,world,p,pc,director,index,stamp,last_action,last_sample,skill,frames,last_frame,pressed,press_time,skill_pressed,skill_press_time
    try:
        assert time.monotonic()-start<1800,'30 minute acceptance timeout'
        if state=='start':
            if time.monotonic()-start<8:return
            level.editor_request_begin_play();state='wait';return
        if state=='wait':
            if not level.is_in_play_in_editor():return
            world=editor.get_game_world();p=u.GameplayStatics.get_player_character(world,0)
            if not p or now()<15:return
            pc=p.get_controller();director=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraDungeonDemo)[0]
            report['pawn']=p.get_class().get_path_name();report['initial_health']=attr(p,'Health')
            ps=p.player_state
            items=ps.get_inventory_component().get_snapshot().items
            report['starting_inventory']=[i.definition.get_path_name() for i in items]
            weapon=next(i for i in items if (str(i.definition.definition_id)=='Rogue.StarterBow' if rogue else u.UmbraEquipmentSlot.MAIN_HAND in i.definition.get_allowed_equipment_slots()))
            report['equipped_starter']=str(ps.equip_from_inventory(u.UmbraEquipmentSlot.MAIN_HAND,weapon.instance_id))
            report['armor_equips']=[]
            for slot in [u.UmbraEquipmentSlot.HEAD,u.UmbraEquipmentSlot.CHEST,u.UmbraEquipmentSlot.HANDS,u.UmbraEquipmentSlot.LEGS]+([] if rogue else [u.UmbraEquipmentSlot.OFF_HAND]):
                candidate=next((i for i in items if slot in i.definition.get_allowed_equipment_slots()),None)
                if candidate:report['armor_equips'].append({'item':candidate.definition.get_path_name(),'result':str(ps.equip_from_inventory(slot,candidate.instance_id))})
            report['attack_power']=ps.get_component_by_class(u.UmbraDerivedStatsComponent).get_snapshot().attack_power
            shot('00_start');stamp=now();state='route';return
        t=now()
        if skill_pressed is not None and t-skill_press_time>.12:
            L.inject_skill_test_input(p,skill_pressed,False);skill_pressed=None
        if pressed is not None and t-press_time>.12:
            L.inject_target_pointer(p,key(pressed),False);pressed=None
        if t-last_sample>=1:
            pos=p.get_actor_location();report['samples'].append({'t':t,'x':pos.x,'y':pos.y,'hp':attr(p,'Health'),'z':pos.z,'armor':attr(p,'Armor'),'cleared':list(director.cleared_encounters)})
            last_sample=t
            (OUT/'live.json').write_text(json.dumps({'step':index,'t':t,'sample':report['samples'][-1]}),encoding='utf8')
        assert attr(p,'Health')>0,'Player died during real route; no healing override used'
        if index>=len(route):
            assert director.completed,'exit did not complete';shot('99_complete');finish();return
        x,y,kind,required=route[index];dest=u.Vector(x,y,0);pos=p.get_actor_location()
        assert -150<pos.z<10000,'fell outside floor'
        # All enemy damage/health and cooldowns remain untouched. Choose an actually living target.
        enemies=[e for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if attr(e,'Health')>0 and (e.get_actor_location()-pos).length()<1800]
        if enemies:
            target=min(enemies,key=lambda e:(e.get_actor_location()-pos).length())
            distance=(target.get_actor_location()-pos).length()
            if t-last_frame>.1 and frames<160:
                shot('combat_%04d'%frames);frames+=1;last_frame=t
            if t-last_action>.65:
                if attr(p,'Health')<attr(p,'MaxHealth')*.65:L.inject_skill_test_input(p,6,True)
                else:L.inject_skill_test_input(p,6,False)
                if rogue and distance<320:
                    away=pos-target.get_actor_location();away.z=0
                    length=max(1.,away.length());retreat=pos+away*(400./length);retreat.z=0
                    if L.get_lab_navigation_path(p,retreat):u.AIHelperLibrary.simple_move_to_location(pc,retreat)
                    else:L.start_audio_test_attack(p,target)
                elif distance>(580 if rogue else 180):u.AIHelperLibrary.simple_move_to_location(pc,target.get_actor_location())
                else:
                    pc.stop_movement()
                    slot=skill%(3 if rogue else 6);skill+=1
                    if rogue or slot in (2,4):used=L.activate_sparrow_test_skill(p,slot,target.get_actor_location()-u.Vector(0,0,90))
                    else:
                        L.activate_sparrow_test_skill(p,slot,target.get_actor_location()-u.Vector(0,0,90))
                        used=L.inject_skill_test_input(p,slot,True);skill_pressed=slot;skill_press_time=t
                    if not used:used=L.start_audio_test_attack(p,target)
                    report['combat'].append({'t':t,'target':target.get_name(),'hp':attr(target,'Health'),'action_accepted':used})
                last_action=t
            return
        L.inject_skill_test_input(p,6,False)
        distance=math.hypot(pos.x-x,pos.y-y)
        assert t-stamp<300,'route step stalled '+str(index)
        if distance>120 and kind not in ('pickup','pickup_full'):
            if t-last_action>.8:
                assert L.get_lab_navigation_path(p,dest),'no full nav path '+str(index)
                u.AIHelperLibrary.simple_move_to_location(pc,dest);last_action=t
            return
        if kind not in ('pickup','pickup_full'):pc.stop_movement()
        if kind in ('pickup','pickup_full'):
            drops=[a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraWorldItem) if 'DA_Item_TestSword' in a.get_item_instance().definition.get_path_name() and (a.get_actor_location()-pos).length()<500]
            assert drops,'reward chest did not create its configured WorldItem'
            drop=min(drops,key=lambda a:(a.get_actor_location()-pos).length())
            if (drop.get_actor_location()-pos).length()>140:
                if t-last_action>.8:u.AIHelperLibrary.simple_move_to_location(pc,drop.get_actor_location());last_action=t
                return
            pc.stop_movement()
            before=drop.get_item_instance();identity=before.instance_id.export_text();rolls=[a.export_text() for a in before.rolled_affixes]
            assert not director.interact(p),'used chest accepted duplicate interaction'
            bag=p.player_state.get_inventory_component();fixtures=[]
            if kind=='pickup_full':
                snap=bag.get_snapshot()
                for n in range(snap.capacity-len(snap.items)):
                    guid=u.Guid();guid.import_text('(A=2026,B=1130,C=83001,D='+str(n+1)+')')
                    assert bag.add_item(before.definition,guid)==u.UmbraInventoryResult.SUCCESS,'capacity fixture grant failed'
                    fixtures.append(guid)
                assert drop.try_pickup(pc)==u.UmbraPickupResult.INVENTORY_FULL,'full bag did not retain reward'
                assert drop.get_item_instance().instance_id.export_text()==identity and [a.export_text() for a in drop.get_item_instance().rolled_affixes]==rolls,'full bag changed reward payload'
                assert fixtures,'capacity fixture expected at least one free slot initially'
                bag.remove_item(fixtures.pop())
            assert drop.try_pickup(pc)==u.UmbraPickupResult.SUCCESS,'reward pickup failed'
            accepted=[i for i in bag.get_snapshot().items if i.instance_id.export_text()==identity]
            assert len(accepted)==1 and [a.export_text() for a in accepted[0].rolled_affixes]==rolls,'reward identity/rolls changed during transfer'
            for guid in fixtures:bag.remove_item(guid)
            report.setdefault('reward_checks',[]).append({'kind':kind,'guid':identity,'same_payload':True,'no_duplicate_chest':True,'capacity_fixture_removed':len(fixtures)})
            shot('reward_%02d'%index);report['route'].append({'step':index,'t':t,'kind':kind});index+=1;stamp=t;return
        if kind=='encounter' and required not in director.cleared_encounters:return
        if kind in ['interact','supply','exit'] and required not in director.used_interactions:
            if kind=='supply':
                survival=p.player_state.get_component_by_class(u.UmbraSurvivalComponent)
                if survival.potion_charges>=survival.potion_capacity:
                    report['route'].append({'step':index,'t':t,'supply':'full charges retained supply'});index+=1;stamp=t;return
            if pressed is None and t-last_action>.5:
                L.inject_target_pointer(p,key('F'),True);pressed='F';press_time=t;last_action=t
            return
        shot('route_%02d'%index);report['route'].append({'step':index,'t':t,'seconds':t-stamp,'kind':kind});index+=1;stamp=t
    except Exception:finish(traceback.format_exc())
cb=u.register_slate_post_tick_callback(tick)










