"""Enable demo playback only; run in UE5.8 Editor Python, with demo maps closed.

Preserves sequence looping, camera cuts, timing and gameplay configuration.
Backs up changed maps under Saved/VFXImport before editor saves them.
"""
import datetime
import json
import pathlib
import shutil
import unreal as u

content = pathlib.Path(u.Paths.project_content_dir())
output = pathlib.Path(u.Paths.project_saved_dir()) / 'VFXImport'
backup = output / ('BeforeAutoplay-' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
rows = []
for folder in ['Asset/NiagaeaBigVFXPack/Map', 'Asset/ProjectileHitVFX/Demo']:
    for file in sorted((content / folder).rglob('*.umap')):
        package = '/Game/' + file.relative_to(content).with_suffix('').as_posix()
        world = u.EditorLoadingAndSavingUtils.load_map(package)
        assert world, package
        actors = u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
        sequences = [a for a in actors if isinstance(a, u.LevelSequenceActor) and a.get_sequence()]
        row = {'map': package, 'sequences': [], 'components': [], 'changed': False}
        for actor in sequences:
            settings = actor.get_editor_property('playback_settings')
            old = settings.get_editor_property('auto_play')
            loop = settings.get_editor_property('loop_count').get_editor_property('value')
            row['sequences'].append({'actor': actor.get_actor_label(), 'previous_auto_play': old, 'loop_count': loop})
            if not old:
                actor.modify()
                settings.set_editor_property('auto_play', True)
                actor.set_editor_property('playback_settings', settings)
                row['changed'] = True
        if not sequences:
            for actor in actors:
                for component in actor.get_components_by_class(u.NiagaraComponent):
                    old = component.get_editor_property('auto_activate')
                    row['components'].append({'actor': actor.get_actor_label(), 'previous_auto_activate': old})
                    if not old:
                        actor.modify()
                        component.modify()
                        component.set_editor_property('auto_activate', True)
                        row['changed'] = True
        if row['changed']:
            target = backup / file.relative_to(content)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, target)
            assert u.EditorLoadingAndSavingUtils.save_map(world, package), package
        rows.append(row)
        output.mkdir(parents=True, exist_ok=True)
        (output / 'autoplay-result.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
# Reload saved packages and check the persisted flags, including unchanged loops.
for row in rows:
    u.EditorLoadingAndSavingUtils.load_map(row['map'])
    actors = {a.get_actor_label(): a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
    for record in row['sequences']:
        settings = actors[record['actor']].get_editor_property('playback_settings')
        assert settings.get_editor_property('auto_play'), row['map']
        assert settings.get_editor_property('loop_count').get_editor_property('value') == record['loop_count']
    for record in row['components']:
        for component in actors[record['actor']].get_components_by_class(u.NiagaraComponent):
            assert component.get_editor_property('auto_activate'), row['map']
u.log('VFX_DEMO_AUTOPLAY_SAVED_AND_RELOADED')
