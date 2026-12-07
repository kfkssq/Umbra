"""PIE contact boundaries: overlapping three waves deduplicate; piercing still stops at a wall."""
import unreal as u,time,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillBranchesRevision'
lib=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True)
oldcd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
start=time.monotonic();state={'stage':'start','cases':[]};world=player=pc=p=target=wall=extra=None;stamp=0;cur=None
wave=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');cases=[('base',0),('overlap',4),('wall',5),('bandwall',0)]
u.EditorPythonScripting.set_keep_python_script_alive(True)
def key(name,down):
    k=u.Key();k.import_text(name);lib.inject_target_pointer(player,k,down)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
    global stamp
    state['stage']=s;stamp=now()
def pools():return sum(lib.read_test_attribute(target,n) for n in ('Health','Toughness','Shield'))
def finish(error=''):
    state.update(result='failed' if error else 'passed',error=error)
    if world:
        if player:key('LeftMouseButton',False);key('LeftShift',False)
        u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(oldcd))
    (out/'contacts.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    if level.is_in_play_in_editor():level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
    global world,player,pc,p,target,wall,extra,cur
    try:
        assert time.monotonic()-start<140,'timeout '+state['stage']
        s=state['stage']
        if s=='start':level.editor_request_begin_play();state['stage']='wait';return
        if s=='wait':
            if not level.is_in_play_in_editor() or time.monotonic()-start<12:return
            world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
            if not player:return
            pc=u.GameplayStatics.get_player_controller(world,0);p=player.player_state.get_component_by_class(u.UmbraProgressionComponent)
            u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 0')
            lib.inject_skill_test_input(player,0);stage('next');return
        t=now()-stamp
        if s=='next':
            if not cases:finish();return
            mode,mutation=cases.pop(0);p.reset_skill_branches(wave.skill_id)
            if mutation:p.upgrade_branch(wave.skill_id,mutation)
            target=lib.prepare_skill_test(world);assert target
            pos=player.get_actor_location();target.set_actor_location(pos+u.Vector(0,800 if mode=='wall' else 140,0),False,True)
            if mode=='wall':
                wall=lib.spawn_skill_test_wall(player);assert wall
                wall.set_actor_scale3d(u.Vector(6,.2,20));wall.set_actor_location(pos+u.Vector(0,400,400),False,True)
            extra=None
            if mode=='bandwall':
                extra=next(e for e in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter) if e!=target)
                target.set_actor_location(pos+u.Vector(-60,600,0),False,True);extra.set_actor_location(pos+u.Vector(60,715,0),False,True)
                wall=lib.spawn_skill_test_wall(player);assert wall
                wall.set_actor_scale3d(u.Vector(.2,.1,20));wall.set_actor_location(pos+u.Vector(60,700,400),False,True)
            cur={'mode':mode,'before':pools(),'samples':[],'actors':[]};state['cases'].append(cur)
            if extra:cur['extra_before']=sum(lib.read_test_attribute(extra,n) for n in ('Health','Toughness','Shield'))
            assert lib.inject_lab_ground_click(player,pos+u.Vector(0,1100,-96),False)
            stage('ready');return
        if s=='ready' and t>wave.cooldown_seconds+1:key('LeftShift',True);key('LeftMouseButton',True);stage('sample');return
        if s=='sample':
            if t>.1:key('LeftMouseButton',False);key('LeftShift',False)
            for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraSkillProjectile):
                if a.get_name() not in cur['actors']:cur['actors'].append(a.get_name())
            cur['samples'].append([round(t,3),pools()])
            if t<3:return
            cur['damage']=cur['before']-pools()
            if cur['mode']=='base':assert cur['damage']>0 and len(cur['actors'])==1
            if cur['mode']=='overlap':
                assert len(cur['actors'])==3
                expected=state['cases'][0]['damage']*wave.branch_tuning.spread_damage
                assert abs(cur['damage']-expected)<.1,('overlap repeated damage',cur['damage'],expected)
            if cur['mode']=='wall':assert cur['damage']==0 and len(cur['actors'])==1,'pierce crossed wall'
            if cur['mode']=='bandwall':
                cur['extra_after']=sum(lib.read_test_attribute(extra,n) for n in ('Health','Toughness','Shield'))
                assert cur['damage']>0 and cur['extra_after']==cur['extra_before'],'front band crossed lane cover'
            if wall:wall.destroy_actor();wall=None
            stage('next')
    except Exception as e:u.log_error('BRANCH_CONTACTS_FAILED '+repr(e));finish(repr(e))
handle=u.register_slate_post_tick_callback(tick)
