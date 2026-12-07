"""Read-only validation of imported Battle Sound Library SoundWaves."""
import unreal as u,json,pathlib,collections,wave
out=pathlib.Path(u.Paths.project_saved_dir()).resolve()/'BattleSoundImport';rows=json.loads((out/'import-manifest.json').read_text(encoding='utf8'));r=u.AssetRegistryHelpers.get_asset_registry();r.search_all_assets(True)
assets=r.get_assets_by_path('/Game/Asset/BattleSoundLibrary',recursive=True);report={'expected':len(rows),'registered':len(assets),'failed':[],'zero_duration':[],'categories':dict(collections.Counter(x['package'].split('/')[4] for x in rows)),'total_duration_seconds':0.0,'duration_mismatch':[]}
for row in rows:
 a=u.load_asset(row['package'])
 if not isinstance(a,u.SoundWave):report['failed'].append(row['package']);continue
 duration=float(a.get_editor_property('duration'));report['total_duration_seconds']+=duration
 if duration<=0:report['zero_duration'].append(row['package'])
 with wave.open(row['file'],'rb') as source:
  actual=len(source.readframes(source.getnframes()))/(source.getsampwidth()*source.getnchannels()*source.getframerate())
  if abs(duration-actual)>0.02:report['duration_mismatch'].append([row['package'],duration,actual])
report['passed']=len(assets)==len(rows) and not report['failed'] and not report['zero_duration'] and not report['duration_mismatch']
(out/'validation.json').write_text(json.dumps(report,indent=2));assert report['passed'],report
u.log('BATTLE_SOUND_VALIDATION_PASSED')

