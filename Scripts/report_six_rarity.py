"""Summarize actual UE reports; never substitute simulated rolls for engine results."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'Saved/SixRarity'
before=json.loads((root/'before.json').read_text(encoding='utf-8-sig'))
after=json.loads((root/'after.json').read_text(encoding='utf-8-sig'))
assets=json.loads((root/'assets.json').read_text(encoding='utf-8-sig'))
names=['Common','Magic','Rare','Epic','Legendary','Unique']
summary={'failures':after['failures'],'templates':after['templates'],'coverageCases':after['coverageCases'],
 'oldInstancesPreserved':after['oldInstancesPreserved'],'oldZeroAffixCommonPreserved':after['oldZeroAffixCommonPreserved'],
 'savedAssets':len(assets['saved']),'tables':{},'schoolBefore':{},'schoolAfter':{}}
for table in range(3):
 qualities=[sum(v for k,v in after['distribution'].items() if k.startswith(f'Table{table}/Level') and k.endswith(f'/Quality{q}')) for q in range(6)]
 total=sum(qualities)
 summary['tables'][['Normal','Elite','Boss'][table]]={'draws':6000 if table==0 else 750,'successfulEquipment':total,
  'qualities':{name:{'count':n,'percent':round(n*100/total,3) if total else 0} for name,n in zip(names,qualities)}}
for phase,data in [('Before',before['distribution']),('After',after['distribution'])]:
 combined=[0,0]
 for slot in ('MainHand','OffHand','Head','Chest','Hands','Legs'):
  result={};total=schools=0
  for q,name in enumerate(names):
   key=('Table0/' if phase=='After' else '')+f'{slot}/Quality{q}/'
   n=data.get(key+'Total',0);neutral=data.get(key+'None',0)
   total+=n;schools+=n-neutral
   result[name]={'total':n,'school':n-neutral,'percent':round((n-neutral)*100/n,3) if n else None}
  if slot in ('Hands','Chest'):combined[0]+=total;combined[1]+=schools
  result['combined']={'total':total,'school':schools,'percent':round(schools*100/total,3) if total else None}
  summary['school'+phase][slot]=result
 summary['school'+phase]['HandsChest']={'total':combined[0],'school':combined[1],'percent':round(combined[1]*100/combined[0],3) if combined[0] else None}
summary['reachability']=after['reachability']
if (root/'pie.json').exists():
 pie=json.loads((root/'pie.json').read_text(encoding='utf-8-sig'))
 summary['pie']={k:pie.get(k) for k in ('result','kills','ground_qualities','no_equipment_ground','error')}
(root/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
