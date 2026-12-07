"""Isolated A/B diagnosis only: alter the loaded ABP in memory, never save assets."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.project_dir()).resolve()
a=u.load_asset('/Game/Characters/Rogue/Review/ABP_SparrowTravelStep6_EvadeNative')
node=u.find_object(None,a.get_path_name()+':AnimGraph.AnimGraphNode_LegIK_1');assert node
value=node.get_editor_property('node').copy()
# Alpha is exposed as a graph pin and compile reapplies its default. The unconnected
# scale/bias is the explicit diagnostic override; inspect generated values as evidence.
scale=value.get_editor_property('alpha_scale_bias').copy();scale.set_editor_property('scale',0.);scale.set_editor_property('bias',0.)
value.set_editor_property('alpha_scale_bias',scale);node.set_editor_property('node',value)
u.BlueprintEditorLibrary.compile_blueprint(a)
script=(root/'Scripts/review_rogue_greystone_motion.py').read_text(encoding='utf8')
script=script.replace("('RogueAirborneEvade_20261207' if airborne else 'RogueGreystoneMotion_20261207')", "'RogueAirborneDiagnosis_20261207/NoLegIK_R2'")
exec(compile(script,str(root/'Scripts/review_rogue_greystone_motion.py'),'exec'),globals())
