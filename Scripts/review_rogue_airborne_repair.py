"""PIE comparisons using the same input/camera as diagnosis; no asset saves."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve();cmd=u.SystemLibrary.get_command_line()
variant='IKOnly' if '-IKOnly' in cmd else 'Contact'
formal='-FormalContact' in cmd
if formal:
 ps=u.get_default_object(u.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState').generated_class())
 assert ps.survival_component.get_editor_property('dash_montage').get_path_name()=='/Game/Characters/Rogue/Animation/AirborneRepair/AM_Airborne_Contact.AM_Airborne_Contact'
if not formal:
 ps=u.get_default_object(u.load_asset('/Game/Characters/Rogue/BP_SparrowPlayerState').generated_class())
 ps.survival_component.set_editor_property('dash_montage',u.load_asset('/Game/Characters/Rogue/Animation/AirborneRepair/AM_Airborne_'+variant))
script=(root/'Scripts/review_rogue_greystone_motion.py').read_text(encoding='utf8')
folder='RogueAirborneRepair_20261207/'+('Formal60' if formal else variant)
script=script.replace("('RogueAirborneEvade_20261207' if airborne else 'RogueGreystoneMotion_20261207')",repr(folder))
script=script.replace("'/Game/Characters/Rogue/Animation/AirborneEvade/AS_RogueAirborneEvade'",repr('/Game/Characters/Rogue/Animation/AirborneRepair/AS_Airborne_'+variant))
script=script.replace("'BowEmitterSocket','foot_l','foot_r'","'BowEmitterSocket','foot_l','foot_r','ik_foot_l','ik_foot_r'")
if variant=='IKOnly':
 script=script.replace('if index==5:','if index==1:')
 script=script.replace("max(x['yaw'] for x in turns)","max((x['yaw'] for x in turns),default=0.)").replace("min(x['yaw'] for x in turns)","min((x['yaw'] for x in turns),default=0.)")
exec(compile(script,str(root/'Scripts/review_rogue_greystone_motion.py'),'exec'),globals())
