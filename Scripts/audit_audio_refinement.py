import unreal as u,json
from pathlib import Path
out=Path(u.Paths.project_saved_dir()).resolve()/'AudioRefinement';r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True)
report={'rows':[],'animations':[],'voices':[]}
lib=u.load_asset('/Game/Asset/Audio/Libraries/DA_Audio_Default')
for e in lib.events:report['rows'].append(dict(event=str(e.event),match=str(e.match),sounds=[s.get_path_name() for s in e.sounds],volume=e.volume,pitch=[e.pitch_min,e.pitch_max],probability=e.probability,cooldown=e.cooldown,global_cooldown=e.global_cooldown))
for base in ['/Game/ParagonGreystone','/Game/Blueprints/Player','/Game/Skills/Greystone']:
 for a in r.get_assets_by_path(base,True):
  typ=str(a.asset_class_path.asset_name);p=str(a.package_name)
  if typ in ['AnimSequence','AnimMontage']:
   o=a.get_asset();ev=[]
   for n in u.AnimationLibrary.get_animation_notify_events(o):
    ob=n.notify or n.notify_state_class;row=dict(name=str(n.notify_name),kind=ob.get_class().get_name() if ob else '')
    if ob:
     for k in ['sound','event','socket_name','ground_trace_distance']:
      try:row[k]=str(ob.get_editor_property(k))
      except:pass
    ev.append(row)
   report['animations'].append(dict(path=p,duration=o.sequence_length,events=ev))
  if typ=='SoundCue' and any(t in p for t in ['Effort_Attack','Effort_Ability','Status_Buffed','Effort_Cheer','Effort_Swing']):
   report['voices'].append(dict(path=p,deps=[str(x) for x in r.get_dependencies(a.package_name,u.AssetRegistryDependencyOptions())]))
report['focus_voice']=str(u.load_asset('/Game/Skills/Greystone/DA_BattleFocus').resolve_voice)
(out/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
