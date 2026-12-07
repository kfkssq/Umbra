"""Rendered PIE using a real initial inventory weapon and actual WBP allocation button delegates."""
import unreal as u,time,json,traceback,sys
from pathlib import Path
sys.path.insert(0,str(Path(u.Paths.project_dir())/'Scripts'))
import weapon_scaling_tuning as tuning
L=u.UmbraSkillEditorLibrary;N=u.UmbraEquipmentNetworkTestLibrary
out=Path(u.Paths.project_saved_dir()).resolve()/'WeaponScaling'
level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
prev=N.configure_play_settings(0,1,True);start=stamp=time.monotonic();stage=0;r={}
u.EditorPythonScripting.set_keep_python_script_alive(True)
def finish(error=''):
 r.update(result='failed' if error else 'passed',error=error)
 (out/'inventory_pie.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 N.configure_play_settings(*prev);u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def factor(d,points,requirements,side):
 h=min([1.]+[points[i]/requirements[i] for i in range(4) if requirements[i]>0])
 c={str(k):v for k,v in d.scaling_rules.grade_coefficients.items()}
 return h*(1+sum(c.get(str(d.combat_grades[i]),0)*tuning.benefit(points[i],bool(side)) for i in range(2*side,2*side+2))/100)
def tick(dt):
 global stage,stamp,world,pc,ps,derived,menu,panel,entry,points,req,before
 try:
  assert time.monotonic()-start<160
  if stage==0:level.editor_request_begin_play();stage=1;stamp=time.monotonic();return
  if not level.is_in_play_in_editor() or time.monotonic()-stamp<10:return
  if stage==1:
   world=editor.get_game_world();pc=u.GameplayStatics.get_player_controller(world,0);ps=pc.player_state
   entry=next(e for e in ps.get_inventory_component().get_snapshot().items if e.definition and e.definition.weapon and e.definition.weapon.damage.use_multiplicative_scaling and u.UmbraEquipmentSlot.MAIN_HAND in e.definition.get_allowed_equipment_slots())
   assert ps.equip_from_inventory(u.UmbraEquipmentSlot.MAIN_HAND,entry.instance_id)==u.UmbraTransferResult.SUCCESS
   derived=ps.get_component_by_class(u.UmbraDerivedStatsComponent);before=derived.get_snapshot()
   points=[L.read_test_attribute(ps,n) for n in ['Strength','Dexterity','Intelligence','Faith']]
   req=[getattr(entry.definition.requirements,n) for n in ['strength','dexterity','intelligence','faith']]
   r.update(item=entry.definition.get_path_name(),instance=entry.instance.export_text(),weapon=entry.definition.weapon.get_path_name(),before=dict(ad=before.attack_power,ap=before.ability_power,points=points),requirements=req)
   pc.toggle_character_menu();menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc and not isinstance(w,u.UmbraForgeMenu))
   panel=L.find_presentation_widget(menu,'WBP_AttributeMenu.WBP_PrimaryAttribute')
   stage=2;stamp=time.monotonic();return
  if stage==2:
   for n in ['Strength','Dexterity','Intelligence','Faith']:
    button=L.find_presentation_widget(panel,n+'Entry.AllocateButton')
    for _ in range(20):button.on_clicked.broadcast()
   after=derived.get_snapshot();now=[L.read_test_attribute(ps,n) for n in ['Strength','Dexterity','Intelligence','Faith']]
   d=entry.definition.weapon.damage
   expected=[v*factor(d,now,req,i)/factor(d,points,req,i) for i,v in enumerate([before.attack_power,before.ability_power])]
   assert after.valid and abs(after.attack_power-expected[0])<.01 and abs(after.ability_power-expected[1])<.01
   assert after.attack_power>before.attack_power or after.ability_power>before.ability_power
   assert ps.get_progression_component().primary_points==19
   equipped=next(e for e in ps.get_equipment_component().get_snapshot().items if e.slot==u.UmbraEquipmentSlot.MAIN_HAND)
   assert equipped.instance_id.to_string()==entry.instance_id.to_string()
   r.update(after=dict(ad=after.attack_power,ap=after.ability_power,points=now),expected=expected,remaining=19)
   rows=[]
   for w in u.ObjectIterator(u.UmbraStatEntry):
    if w.get_owning_player()!=pc:continue
    if w.get_editor_property('stat') not in [u.UmbraCharacterStat.ATTACK_POWER,u.UmbraCharacterStat.ABILITY_POWER]:continue
    text=L.find_presentation_widget(w,'StatValueText')
    if text:rows.append(dict(name=w.get_name(),stat=str(w.get_editor_property('stat')),text=str(text.get_text())))
   r['ui_rows']=rows
   for name,value in [('AttackPower',after.attack_power),('AbilityPower',after.ability_power)]:
    assert any(x['name']==name and abs(float(x['text'].replace(',',''))-value)<1 for x in rows if x['name']==name),name+' UI mismatch'
   u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/'inventory_after.png').as_posix()+'" -nosuffix')
   stage=3;stamp=time.monotonic();return
  finish()
 except Exception:finish(traceback.format_exc())
handle=u.register_slate_post_tick_callback(tick)
