"""Read-only integration audit in the matching Unreal Editor."""
import json
from pathlib import Path
import unreal as u

out = Path(u.Paths.project_saved_dir()) / 'RogueReview'
out.mkdir(parents=True, exist_ok=True)
report = {}
for name, path in {
    'player': '/Game/Blueprints/Player/BP_UmbraPlayerCharacter',
    'state': '/Game/Blueprints/Player/BP_UmbraPlayerState',
    'attack': '/Game/Blueprints/Abilities/Attack/GA_BasicAttack',
}.items():
    bp = u.load_asset(path)
    cdo = u.get_default_object(bp.generated_class())
    report[name] = u.SystemLibrary.get_object_name(cdo)
    props = {'player': ['primary_attack_range', 'death_animation', 'ability_input_actions'],
             'state': ['initial_abilities', 'initial_skill_slots', 'initial_inventory_items'],
             'attack': ['damage_config', 'damage_effect_class', 'resource_on_hit', 'attack_montages']}[name]
    report[name] = {p: str(cdo.get_editor_property(p)) for p in props}
    if name == 'state':
        for component in cdo.get_components_by_class(u.ActorComponent):
            report[str(component.get_class().get_name())] = str(component)
            for p in ['initial_equipment', 'initial_items', 'initial_weapon', 'dash_montage']:
                try:
                    report[str(component.get_class().get_name()) + '.' + p] = str(component.get_editor_property(p))
                except Exception:
                    pass
mesh = u.load_asset('/Game/ParagonSparrow/Characters/Heroes/Sparrow/Meshes/Sparrow')
actor = u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.SkeletalMeshActor, u.Vector())
component = actor.skeletal_mesh_component
component.set_skeletal_mesh_asset(mesh)
report['sockets'] = [str(n) for n in component.get_all_socket_names()]
u.get_editor_subsystem(u.EditorActorSubsystem).destroy_actor(actor)
report['game_modes'] = list(u.EditorAssetLibrary.list_assets('/Game/Blueprints', recursive=True, include_folder=False))
(out / 'integration-audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
u.log('SPARROW_INTEGRATION_AUDITED')
