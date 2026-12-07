"""Session-only explicit character selection and independent merchant purchases."""
import unreal as u
import time, json, traceback
from pathlib import Path

out = Path(u.Paths.project_saved_dir()).resolve() / 'PartyTemplateReview'
out.mkdir(parents=True, exist_ok=True)
level = u.get_editor_subsystem(u.LevelEditorSubsystem)
editor = u.get_editor_subsystem(u.UnrealEditorSubsystem)
lib = u.UmbraSkillEditorLibrary
assert lib.configure_party_ui(), 'install HUD template and original-style shop portraits'
assert level.load_level('/Game/Maps/L_Prototype')
previous = u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(0, 1, True)
report = {'checks': []}
start = time.monotonic()
stage = 0
stamp = start

def check(value, label):
    assert value, label
    report['checks'].append(label)

def contents(bag):
    return sorted((e.instance_id.export_text(), e.instance.quantity) for e in bag.get_snapshot().items)

def gold(bag):
    return sum(e.instance.quantity for e in bag.get_snapshot().items if str(e.definition.definition_id) == 'Currency.Gold')

def click_character(index):
    entry = lib.find_presentation_widget(pc.get_service_screen(), 'ShopCharacter'+str(index))
    check(isinstance(entry, u.UmbraPartyEntry), 'shop portrait entry exists '+str(index))
    button = lib.find_presentation_widget(entry, 'SelectCharacterButton')
    check(isinstance(button, u.Button), 'whole portrait has click button '+str(index))
    button.on_clicked.broadcast()
    check(pc.get_active_character_index() == index, 'portrait click selects buyer '+str(index))

def check_portraits():
    textures=[]
    for i in range(2):
        entry=lib.find_presentation_widget(pc.get_service_screen(),'ShopCharacter'+str(i))
        check(entry.selected == (i==pc.get_active_character_index()), 'selected frame matches buyer '+str(i))
        image=lib.find_presentation_widget(entry,'PortraitImage')
        check(not entry.use_dynamic_portrait and isinstance(image.brush.resource_object,u.Texture2D),'static shop portrait '+str(i))
        textures.append(image.brush.resource_object)
    check(textures[0]!=textures[1], 'shop portraits use different character artwork')

def shot(name):
    u.SystemLibrary.execute_console_command(editor.get_game_world(),'Shot SHOWUI filename="'+(out/(name+'.png')).as_posix()+'" -nosuffix')

def purchase():
    trade = pc.get_service_screen()
    bag = pc.player_state.get_inventory_component()
    check(lib.add_item_readability_fixture(bag, u.load_asset('/Game/Items/Currency/DA_Gold'), 5000), 'grant temporary test gold')
    weapon = next(e for e in trade.get_merchant_stock().items if e.definition.item_category == u.UmbraItemCategory.WEAPON)
    before = gold(bag)
    check(trade.set_offer(True, weapon.instance_id, 1), 'quote weapon for selected character')
    trade.balance_offers()
    cost = trade.get_offer_value(True)
    trade.confirm_trade()
    check(trade.last_result == u.UmbraTradeResult.SUCCESS, 'selected character purchase settles')
    check(gold(bag) == before - cost, 'only selected buyer pays exact price')
    check(any(e.instance_id.export_text() == weapon.instance_id.export_text() for e in bag.get_snapshot().items), 'selected buyer receives original item identity')

def finish(error=''):
    report.update(result='failed' if error else 'passed', error=error)
    (out / 'trade-result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    if level.is_in_play_in_editor(): level.editor_request_end_play()
    u.UmbraEquipmentNetworkTestLibrary.configure_play_settings(*previous)
    u.unregister_slate_post_tick_callback(handle)
    u.EditorPythonScripting.set_keep_python_script_alive(False)
    u.SystemLibrary.quit_editor()

def tick(dt):
    global stage, stamp, pc, merchant, first, first_contents, merchant_contents, first_index, old_trade
    try:
        assert time.monotonic() - start < 120, 'timeout'
        if stage == 0:
            level.editor_request_begin_play()
            stage = 1
        elif stage == 1 and level.is_in_play_in_editor() and time.monotonic() - start > 12:
            world = editor.get_game_world()
            pc = u.GameplayStatics.get_player_controller(world, 0)
            lib.prepare_skill_test(world)
            first_index = pc.get_active_character_index()
            first = pc.player_state
            check(not pc.switch_to_character(first_index), 'same character is a no-op')
            check(not pc.switch_to_character(-1), 'invalid selection rejected')
            report['existing_portraits'] = [str(pc.get_character_portrait(i)) for i in range(2)]
            check(pc.get_character_portrait(-1) is None, 'invalid portrait index returns no asset')
            merchant = next(a for a in u.GameplayStatics.get_all_actors_of_class(world, u.UmbraServiceActor) if 'UmbraService_Gideon' in [str(t) for t in a.tags])
            pawn = u.GameplayStatics.get_player_pawn(world, 0)
            pawn.set_actor_location(merchant.get_actor_location() + u.Vector(-120, 0, 96), False, False)
            stage = 2
            stamp = time.monotonic()
        elif stage == 2 and time.monotonic() - stamp > 2:
            pc.begin_service_interaction(merchant)
            pc.call_method('OpenServiceTrade')
            check(isinstance(pc.get_service_screen(), u.UmbraTradeMenu), 'merchant opens')
            purchase()
            first_contents = contents(first.get_inventory_component())
            old_trade = pc.get_service_screen()
            entry = next(e for e in old_trade.get_merchant_stock().items if e.definition.item_category == u.UmbraItemCategory.WEAPON)
            check(old_trade.set_offer(True, entry.instance_id, 1), 'unsubmitted quote staged')
            merchant_contents = contents(merchant.merchant_inventory)
            click_character(1 - first_index)
            trade = pc.get_service_screen()
            check(isinstance(trade, u.UmbraTradeMenu) and trade != old_trade, 'same merchant gets a fresh trade session')
            check(not trade.player_offer and not trade.merchant_offer, 'both unsubmitted offers cleared')
            check(contents(merchant.merchant_inventory) == merchant_contents, 'switch does not restock merchant')
            check(not old_trade.set_offer(True, entry.instance_id, 1), 'removed screen cannot submit offers')
            purchase()
            check(contents(first.get_inventory_component()) == first_contents, 'inactive character unchanged by second purchase')
            stage = 3
            stamp = time.monotonic()
        elif stage == 3 and time.monotonic() - stamp > 2:
            check_portraits()
            shot('shop-click-rogue')
            stage=4
            stamp=time.monotonic()
        elif stage == 4 and time.monotonic() - stamp > 2:
            second = pc.player_state
            second_contents = contents(second.get_inventory_component())
            click_character(first_index)
            check(pc.player_state == first, 'original player state restored')
            check(contents(first.get_inventory_component()) == first_contents, 'first purchase persists')
            check(contents(second.get_inventory_component()) == second_contents, 'second purchase persists independently')
            check(isinstance(pc.get_service_screen(), u.UmbraTradeMenu), 'merchant remains open on return')
            stage=5
            stamp=time.monotonic()
        elif stage == 5 and time.monotonic() - stamp > 2:
            check_portraits()
            shot('shop-click-greystone')
            stage=6
            stamp=time.monotonic()
        elif stage == 6 and time.monotonic() - stamp > 2:
            pc.close_service_screen()
            finish()
    except Exception:
        finish(traceback.format_exc())

u.EditorPythonScripting.set_keep_python_script_alive(True)
handle = u.register_slate_post_tick_callback(tick)
