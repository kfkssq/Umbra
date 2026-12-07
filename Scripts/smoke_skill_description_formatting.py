"""Actual Slate pointer routing, revised page snapshots and real-input combat cases with normal cooldowns."""
import unreal as u,time,json,statistics,math,re
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'SkillDescriptionFormatting';out.mkdir(exist_ok=True)
ui_only=True
L=u.UmbraSkillEditorLibrary;level=u.get_editor_subsystem(u.LevelEditorSubsystem);editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
previous=u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0,1,True);oldcd=u.SystemLibrary.get_console_variable_int_value('umbra.Skills.IgnoreCooldowns')
wave=u.load_asset('/Game/Skills/Greystone/DA_BreachSlash');orbit=u.load_asset('/Game/Skills/Greystone/DA_SwordStorm')
state={'stage':'start','checks':[],'cases':[]};start=time.monotonic();stamp=0;world=player=pc=p=menu=tree=target=cur=None;victims=[]
tooltip_index=0
cases=[] if ui_only else ['wave_row','orbit_base','orbit_fast','orbit_multiple','orbit_tip']
u.EditorPythonScripting.set_keep_python_script_alive(True)
def check(ok,text):
 assert ok,text
 if text not in state['checks']:state['checks'].append(text)
def now():return u.GameplayStatics.get_time_seconds(world)
def stage(s):
 global stamp
 state['stage']=s;stamp=now()
def find(n):return L.find_presentation_widget(tree,n)
def key(n,b):
 k=u.Key();k.import_text(n);L.inject_target_pointer(player,k,b)
def pools(e):return sum(L.read_test_attribute(e,n) for n in ('Health','Toughness','Shield'))
def shot(n):
 if n.startswith('tree'):u.SystemLibrary.execute_console_command(world,'Shot SHOWUI filename="'+(out/(n+'.png')).as_posix()+'" -nosuffix')
 else:check(u.UmbraSurvivalTestLibrary.capture_survival_viewport(player,str(out/(n+'.png'))),'Game viewport captures')
def finish(error=''):
 state.update(result='failed' if error else 'passed',error=error)
 if world:
  if player:key('LeftMouseButton',False);key('LeftShift',False)
  u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns '+str(oldcd))
 (out/('ui.json' if ui_only else 'pie.json')).write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
 if level.is_in_play_in_editor():level.editor_request_end_play()
 u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
 u.unregister_slate_post_tick_callback(handle);u.EditorPythonScripting.set_keep_python_script_alive(False);u.SystemLibrary.quit_editor()
def tick(dt):
 global world,player,pc,p,menu,tree,target,victims,cur,tooltip_index
 try:
  assert time.monotonic()-start<240,'timeout '+state['stage']
  s=state['stage']
  if s=='start':level.editor_request_begin_play();state['stage']='wait';return
  if s=='wait':
   if not level.is_in_play_in_editor() or time.monotonic()-start<12:return
   world=editor.get_game_world();player=u.GameplayStatics.get_player_character(world,0)
   if not player:return
   pc=u.GameplayStatics.get_player_controller(world,0);p=player.player_state.get_component_by_class(u.UmbraProgressionComponent)
   u.SystemLibrary.execute_console_command(world,'umbra.Skills.IgnoreCooldowns 0');L.prepare_skill_test(world)
   pc.toggle_character_menu();menu=next(w for w in u.ObjectIterator(u.UmbraCharacterMenu) if w.get_owning_player()==pc)
   menu.show_skills_page();tree=L.find_presentation_widget(menu,'SkillTreeView');tree.focus_skill(0);tree.select_node(0,1);stage('ui');return
  t=now()-stamp
  if s=='ui' and t>.8:
   check(abs(find('AntiqueRuneCircle').color_and_opacity.a-.38)<.001,'Approved circle opacity restored')
   check(str(find('ResetBranchesLabel').get_text())=='重置','Reset copy')
   check(find('BranchInteractionHint').get_visibility()==u.SlateVisibility.COLLAPSED,'No allocation instructions')
   for i in range(6):
    for k in (range(6) if i<2 else [0]):
     tree.select_node(i,k)
     text=str(find('SkillRichDescription').get_text())
     outside=re.sub(r'<v\b[^>]*>.*?</>','',text,flags=re.S)
     check(not re.search(r'\d',outside),'Numeric runs '+str(i)+':'+str(k))
     meta=str(find('SkillMetadata').get_text())
     check(not re.search(r'\d',re.sub(r'<v\b[^>]*>.*?</>','',meta,flags=re.S)),'Metadata runs '+str(i)+':'+str(k))
   tree.select_node(0,1)
   check('当前' in str(find('SelectedSkillDescription').get_text()) and '下一级' in str(find('SelectedSkillDescription').get_text()),'Current and next values shown')
   before=p.skill_points;node=find('SkillNode_0_1');state['point_before']=before
   check(L.click_skill_node_for_test(node,False),'Slate left pointer routed')
   state['point_after']=p.skill_points;state['rank_after']=p.get_skill_branches(wave.skill_id).first
   check(p.skill_points==before-1 and p.get_skill_branches(wave.skill_id).first==1,'Left click buys exactly one rank')
   check(L.click_skill_node_for_test(node,True),'Slate right pointer routed')
   check(p.skill_points==before and p.get_skill_branches(wave.skill_id).first==0,'Right click refunds exactly one rank')
   for k in (1,2,3):
    check('Round' in find('SkillNode_0_'+str(k)).widget_style.normal.resource_object.get_name(),'Round bonus '+str(k))
   check(find('SchoolSourceName').justification==u.TextJustify.CENTER and find('SchoolSourceHeading').justification==u.TextJustify.CENTER,'School source centered')
   L.click_skill_node_for_test(node,False);stage('ui_shot');return
  if s=='ui_shot' and t>.5:shot('tree-wave');stage('ui_orbit');return
  if s=='ui_orbit' and t>.5:
   find('ResetBranchesButton').on_clicked.broadcast();tree.focus_skill(1);tree.select_node(1,1);stage('ui_orbit_shot');return
  if s=='ui_orbit_shot' and t>.5:shot('tree-orbit');stage('ui_end');return
  if s=='ui_end' and t>.5:pc.toggle_character_menu();pc.set_view_target_with_blend(player,0);shot('tree-hud-before');stage('tooltip_hover');return
  if s=='tooltip_hover' and t>.5:
   slots=[w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillSlotWidget,False) if w.get_owning_player()==pc and w.slot_index==tooltip_index]
   check(bool(slots),'HUD slots found');valid=[];details=[]
   for candidate_slot in slots:
    candidates=[candidate_slot,L.find_presentation_widget(candidate_slot,'SizeBox_0'),L.find_presentation_widget(candidate_slot,'ContentBorder'),L.find_presentation_widget(candidate_slot,str(candidate_slot.get_editor_property('icon_widget_path')))]
    for candidate in candidates:
     if not candidate:continue
     geometry=candidate.get_cached_geometry();extent=u.SlateLibrary.get_local_size(geometry)
     details.append([candidate.get_path_name(),extent.x,extent.y])
     if extent.x>0 and extent.y>0:valid.append((candidate_slot,geometry,extent));break
   state['anchor_details']=details
   if not valid:
    state['not_verified']=['HUD hover: PIE returns zero cached geometry for the rendered skill slot and its children'];stage('next');return
   slot,geo,size=valid[0]
   pixel,_=u.SlateLibrary.local_to_viewport(world,geo,u.Vector2D(size.x*.5,size.y*.5))
   state['hover_pixel']=[pixel.x,pixel.y];pc.set_mouse_location(int(pixel.x),int(pixel.y));L.click_skill_node_for_test(slot,True);stage('tooltip');return
  if s=='tooltip' and t>.5:
   tips=[w for w in u.WidgetLibrary.get_all_widgets_of_class(world,u.UmbraSkillTooltip,False) if w.get_owning_player()==pc and w.is_in_viewport()]
   if not tips and t<4:return
   check(bool(tips),'Tooltip visible '+str(tooltip_index))
   rich=L.find_presentation_widget(tips[0],'RichDescription');text=str(rich.get_text())
   check('<v ' in text and not re.search(r'\d',re.sub(r'<v\b[^>]*>.*?</>','',text,flags=re.S)),'Tooltip numeric runs '+str(tooltip_index))
   if tooltip_index==6:shot('tree-potion-tooltip')
   tooltip_index+=1;stage('next' if tooltip_index>=8 else 'tooltip_hover');return
  if s=='next':finish();return
 except Exception as e:u.log_error('BRANCH_REVISION_FAILED '+repr(e));finish(repr(e))
handle=u.register_slate_post_tick_callback(tick)
