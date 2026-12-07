"""Isolated visual/lifecycle test in existing PIE; NOT a damage/normal-gameplay acceptance.
No cooldown/health/AI changes. Uses one temporary loose Frozen tag and removes precisely
its own count, preserving preexisting tags. Does not stop PIE or quit the editor.
"""
import unreal as u
import time,json,traceback
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'NightRun_2026-11-30/C_Elements/IntegrationEvidence/FrozenLifecycle'
out.mkdir(parents=True,exist_ok=True)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert level.is_in_play_in_editor(),'Start rendered PIE first'
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
enemies=u.GameplayStatics.get_all_actors_of_class(world,u.UmbraEnemyCharacter)
assert enemies,'No production enemy in PIE'
# Caller can set ELEMENTAL_TEST_ENEMY to a production actor name to test each model.
selected=globals().get('ELEMENTAL_TEST_ENEMY','')
enemy=next((e for e in enemies if e.get_name()==selected),enemies[0])
statuses=enemy.get_editor_property('statuses')
assert statuses.get_editor_property('frozen_presentation_class'),'Configure presentation first'
tags=u.GameplayTagContainer();tags.import_text('(GameplayTags=((TagName="State.Frozen")))')
original_meshes=list(enemy.get_components_by_class(u.MeshComponent))
original_materials={m.get_name():[m.get_material(i) for i in range(m.get_num_materials())] for m in original_meshes}
original_pause=enemy.mesh.get_editor_property('pause_anims')
report={'kind':'tag_driven_lifecycle_only','enemy':enemy.get_name(),'checks':[],'frames':[],
        'not_validated':['damage trigger','normal combat','death','network','audition','human visual approval']}
began=time.monotonic();last=0.;stage=0;held=0;visual_name=''
u.EditorPythonScripting.set_keep_python_script_alive(True)

def check(v,label):
    assert v,label
    report['checks'].append(label)

def visuals():
    return [a for a in u.GameplayStatics.get_all_actors_of_class(world,u.UmbraElementalVisual)
            if a.get_owner()==enemy and 'Frozen' in a.get_class().get_name()]

def finish(error=''):
    global held
    while held:
        u.AbilitySystemLibrary.remove_loose_gameplay_tags(enemy,tags);held-=1
    report.update(error=error,result='failed' if error else 'lifecycle_passed_visual_review_pending')
    (out/(enemy.get_name()+'.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
    u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False)

def tick(dt):
    global last,stage,held,visual_name
    try:
        elapsed=time.monotonic()-began
        assert level.is_in_play_in_editor(),'PIE ended during test'
        if stage==0:
            check(not visuals(),'No previous freeze visual for isolated test')
            u.AbilitySystemLibrary.add_loose_gameplay_tags(enemy,tags);held=1;stage=1
        if elapsed>1 and stage==1:
            check(len(visuals())==1,'Single freeze actor after entry')
            visual_name=visuals()[0].get_name()
            check(enemy.mesh.get_editor_property('pause_anims'),'Existing freeze pauses animation')
            u.AbilitySystemLibrary.add_loose_gameplay_tags(enemy,tags);held+=1
            u.AbilitySystemLibrary.remove_loose_gameplay_tags(enemy,tags);held-=1
            check(len(visuals())==1 and visuals()[0].get_name()==visual_name,'Refresh reuses actor')
            stage=2
        if elapsed>4 and stage==2:
            u.AbilitySystemLibrary.remove_loose_gameplay_tags(enemy,tags);held-=1;stage=3
        if elapsed>5 and stage==3:
            check(not visuals(),'Thaw removes actor and all owned mesh components')
            check(enemy.mesh.get_editor_property('pause_anims')==original_pause,'Animation pause flag restored')
            for mesh in original_meshes:
                check([mesh.get_material(i) for i in range(mesh.get_num_materials())]==original_materials[mesh.get_name()],
                      'Original material slots preserved: '+mesh.get_name())
            stage=4
        if elapsed>6:finish();return
        if elapsed-last>=.1:
            last=elapsed;name=enemy.get_name()+'_%04d.png'%len(report['frames'])
            u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/name).as_posix()+'" -nosuffix')
            report['frames'].append({'image':name,'at':elapsed,'stage':stage})
    except Exception:finish(traceback.format_exc())

handle=u.register_slate_post_tick_callback(tick)
