"""Rendered PIE: existing menu, normal point spending and real skill inputs. No cooldown override."""
import unreal as u
import time,json,math
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillBranches';out.mkdir(exist_ok=True)
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
oldcd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
start=time.monotonic();state={'stage':'start','checks':[],'cases':[]};world=pc=player=p=menu=tree=target=None;stamp=0;cur=None;victims=[]
wave=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');orbit=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
cases=[('spread',wave,4),('pierce',wave,5),('multiple',orbit,4),('giant',orbit,5)]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,text):
    assert ok,text
    if text not in state['checks']:state['checks'].append(text)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(name):
    global stamp
    state['stage']=name;stamp=now()
def find(name):return lib.find_presentation_widget(tree,name)
def key(name,down):
    k=u.Key();k.import_text(name);lib.inject_target_pointer(player,k,down)
def shot(name):
    if name.startswith('tree-'):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')
    else:check(u.UmbraSurvivalTestLibrary.capture_survival_viewport(player,str(out/(name+'.png'))),'Captured game viewport')
def pools(actor):return sum(lib.read_test_attribute(actor,n) for n in ('Health','Toughness','Shield'))
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    if world:
        if player:key('LeftMouseButton',False);key('LeftShift',False)
        u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(oldcd))
    (out/'pie.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global world,pc,player,p,menu,tree,target,cur,victims
    try:
        assert time.monotonic()-start<220,'timeout '+state['stage']
        s=state['stage']
        if s=='start':level.editor_request_begin_play();state['stage']='wait';return
        if s=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-start<12:return
            world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 0')
            p=player.player_state.get_component_by_class(u.UmbraProgressionComponent)
            target=lib.prepare_skill_test(world);check(bool(target),'PIE fixture has enemy')
            pc.toggle_character_menu();menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
            menu.show_skills_page();tree=lib.find_presentation_widget(menu,'SkillTreeView')
            tree.focus_skill(0);tree.select_node(0,1);stage('menu');return
        t=now()-stamp
        if s=='menu' and t>.7:
            before=p.skill_points
            find('LearnSkillButton').on_clicked.broadcast()
            check(p.skill_points==before-1 and p.get_skill_branches(wave.skill_id).first==1,'Menu bonus purchase costs one point')
            tree.select_node(0,4);find('LearnSkillButton').on_clicked.broadcast()
            check(p.skill_points==before-2 and p.get_skill_branches(wave.skill_id).mutation==4,'Menu mutation costs one point')
            p.upgrade_branch(wave.skill_id,5)
            check(p.skill_points==before-2,'Conflicting mutation is rejected without charging')
            tree.select_node(0,5);stage('wave_ui');return
        if s=='wave_ui' and t>.7:
            check(not find('LearnSkillButton').get_is_enabled(),'Conflicting mutation button disabled')
            check('待配置' not in str(find('SelectedSkillDescription').get_text()),'Branch copy uses real effect description')
            shot('tree-wave');stage('wave_ui_saved');return
        if s=='wave_ui_saved' and t>.6:
            find('ResetBranchesButton').on_clicked.broadcast()
            tree.focus_skill(1);tree.select_node(1,4);stage('orbit_ui');return
        if s=='orbit_ui' and t>.7:
            shot('tree-orbit');stage('orbit_ui_saved');return
        if s=='orbit_ui_saved' and t>.6:
            pc.toggle_character_menu();pc.set_view_target_with_blend(player,0);stage('next');return
        if s=='next':
            if not cases:finish();return
            mode,d,mutation=cases.pop(0)
            p.reset_skill_branches(d.skill_id);p.upgrade_branch(d.skill_id,mutation)
            check(p.get_skill_branches(d.skill_id).mutation==mutation,'Unlocked '+mode)
            target=lib.prepare_skill_test(world)
            origin=player.get_actor_location()
            target.set_actor_location(origin+u.Vector(0,750,0) if d==wave else origin+u.Vector(0,180,0),False,True)
            cur={'mode':mode,'actors':{},'samples':[],'screens':0};state['cases'].append(cur)
            victims=[target]
            if mode=='pierce':
                victims=([target]+[e for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if e!=target])[:4]
                check(len(victims)==4,'Four distinct pierce targets available')
                for i,e in enumerate(victims):
                    assert lib.set_skill_test_attribute(e,'Health',10000) # Existing max-health clamp remains in effect.
                    e.set_actor_location(origin+u.Vector(0,400+i*250,0),False,True)
            cur['target_pools_before']=[pools(e) for e in victims]
            if d==wave:
                aim=pc.get_component_by_class(u.UmbraSkillTargetingComponent)
                if not aim.is_wave_attack_mode():lib.inject_skill_test_input(player,0)
                lib.inject_lab_ground_click(player,origin+u.Vector(0,1100,-96),False)
            stage('ready');return
        if s=='ready' and t>max(wave.cooldown_seconds,orbit.cooldown_seconds)+1:
            if cur['mode'] in ('spread','pierce'):key('LeftShift',True);key('LeftMouseButton',True)
            else:lib.inject_skill_test_input(player,1,True)
            stage('sample');return
        if s=='sample':
            iswave=cur['mode'] in ('spread','pierce')
            if t>.1:
                key('LeftMouseButton',False);key('LeftShift',False)
                if not iswave:lib.inject_skill_test_input(player,1,False)
            actors=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile if iswave else u.UmbraOrbitSword)
            sample={'t':round(t,3),'count':len(actors),'health':lib.read_test_attribute(target,'Health'),'pools':pools(target),'actors':[]}
            for a in actors:
                loc=a.get_actor_location();scale=a.get_actor_scale3d();f=a.get_actor_forward_vector()
                row={'name':a.get_name(),'position':[loc.x,loc.y,loc.z],'scale':[scale.x,scale.y,scale.z],'direction':[f.x,f.y,f.z]}
                sample['actors'].append(row);cur['actors'].setdefault(a.get_name(),row)
            cur['samples'].append(sample)
            if actors and cur['screens']<4 and t>.55+cur['screens']*.2:
                shot(cur['mode']+'-'+str(cur['screens']));cur['screens']+=1
            end=wave.get_release_delay()+wave.target_line_length/wave.projectile_initial_speed+1.5 if iswave else 5
            if t<end:return
            expected=3 if cur['mode'] in ('spread','multiple') else 1
            check(len(cur['actors'])==expected,cur['mode']+' actor count '+str(expected))
            check(sample['pools']<cur['target_pools_before'][0],cur['mode']+' settles damage into health/defense')
            if cur['mode']=='pierce':
                cur['target_pools_after']=[pools(e) for e in victims]
                changed=[a<b for a,b in zip(cur['target_pools_after'],cur['target_pools_before'])]
                check(changed==[True,True,True,False],'Pierce stops after three distinct targets')
            if not iswave:
                live=[x for x in cur['samples'] if x['count']==expected]
                check(len(live)>10,cur['mode']+' remains active over time')
                changes=[x['t'] for i,x in enumerate(live[1:],1) if x['pools']<live[i-1]['pools']]
                check(all(b-a>.08 for a,b in zip(changes,changes[1:])),cur['mode']+' no per-frame repeat')
                lib.inject_skill_test_input(player,1,True)
            stage('cleanup');return
        if s=='cleanup':
            lib.inject_skill_test_input(player,1,False)
            if t<2:return
            check(not u.GameplayStatics.get_all_actors_of_class(world,u.UmbraOrbitSword),'Toggle retires entire orbit group')
            stage('next')
    except Exception as e:u.log_error('SKILL_BRANCHES_FAILED '+repr(e));finish(repr(e))
handle=u.register_slate_post_tick_callback(tick)
