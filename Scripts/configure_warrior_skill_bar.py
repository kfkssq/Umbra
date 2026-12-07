"""Keep the six production warrior skills; remove prototype grants/bindings/UI, retaining assets."""
import unreal as u

def load(path):
    asset = u.load_asset(path)
    if not asset:
        raise RuntimeError('Missing asset: ' + path)
    return asset

def save(asset):
    if isinstance(asset, u.Blueprint):
        u.BlueprintEditorLibrary.compile_blueprint(asset)
    if not u.EditorAssetLibrary.save_loaded_asset(asset, False):
        raise RuntimeError('Could not save: ' + asset.get_path_name())

state_bp = load('/Game/Blueprints/Player/BP_UmbraPlayerState')
state = u.get_default_object(state_bp.generated_class())
slots = list(state.initial_skill_slots)
expected = ['BreachSlash', 'SwordStorm', 'LeapSlam', 'Guard', 'StoneRecovery', 'BattleFocus']
if len(slots) < 6 or any(slots[i].definition != load('/Game/Skills/Greystone/DA_' + name)
                         for i, name in enumerate(expected)):
    raise RuntimeError('Production slots changed; refusing to replace skill loadout')

player_bp = load('/Game/Blueprints/Player/BP_UmbraPlayerCharacter')
player = u.get_default_object(player_bp.generated_class())
imc = load('/Game/Input/IMC_Default')
prototypes = [load('/Game/Input/IA_Skill' + str(i)) for i in [8, 9, 10]]

if not u.UmbraSkillEditorLibrary.configure_warrior_skill_bar():
    raise RuntimeError('Could not save warrior skill bar')
state.set_editor_property('initial_skill_slots', slots[:6])
player.set_editor_property('ability_input_actions',
                           [binding for binding in player.ability_input_actions
                            if binding.input_action not in prototypes])
for action in prototypes:
    imc.unmap_all_keys_from_action(action)
for asset in [state_bp, player_bp, imc]:
    save(asset)
u.log('WARRIOR_SKILL_BAR_SAVED')
