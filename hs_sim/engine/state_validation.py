"""Structural checks shared by live matches and captured resolution states.

A board may still contain dying entities. Settlement and committed events
are checked separately at the complete match boundary in match_audit.
"""
from .model import (
    AbilityInstance, ActionWindow, BattlecryRepeatModifier, CardClass, CardType, ChoicePurpose,
    ComboRepeatModifier, CostModifier, DeathCause, DeathRecord, DormancyState,
    Enchantment, Entity, GameState, HandPlayLock, Keyword, MagneticRecord, OpeningState,
    PendingChoice, PlayerEffect, PlayerState, PLAYABLE_CARD_CLASSES, QuestProgress, Resource,
    Runes, SpellRepeatModifier, StarshipLaunchRecord, TemporaryHeroPowerReturn, TurnSchedule, Zone,
    _bool, _int, _name, _optional_id, validate_composition,
)


def validate_state(state, registry):
    _structure(state, registry)
    _windows_and_opening(state, registry)
    locations = _zone_membership(state, registry)
    current_ids = set()
    all_ids = set()
    board_presence_ids = set()
    _player_attachments(state, registry, current_ids, all_ids)
    for entity_id, entity in state.entities.items():
        _entity_identity(state, registry, entity_id, entity, locations, current_ids, all_ids)
        _entity_stats(state, registry, entity_id, entity, board_presence_ids)
        _entity_attachments(state, registry, entity_id, entity, current_ids, all_ids)
        _entity_bindings(state, registry, entity)
    if state.entities and state.next_entity_id <= max(state.entities):
        raise ValueError("next_entity_id must be greater than all existing entity IDs")
    if state.entities and state.next_order <= max(e.entered_order for e in state.entities.values()):
        raise ValueError("next_order must be greater than existing entered_order values")
    _deaths(state, registry, all_ids)
    if all_ids and state.next_attachment_id <= max(all_ids):
        raise ValueError("next_attachment_id must exceed current and historical attachment IDs")
    _histories(state, registry)
    _starships(state, registry)
    _board_and_turn_effects(state, registry)


def _structure(state, registry):
    if not isinstance(state, GameState):
        raise ValueError("state must be a GameState")
    if not isinstance(state.players, dict) or set(state.players) != {1, 2}:
        raise ValueError("a match must have exactly players 1 and 2")
    if any(type(key) is not int for key in state.players):
        raise ValueError("player IDs must be integers")
    if not isinstance(state.entities, dict):
        raise ValueError("entities must be a dictionary")
    _int(state.active_player, "active_player")
    if state.active_player not in state.players:
        raise ValueError("active_player must identify a player")
    _int(state.turn, "turn", 1)
    from .game_boards import validate_board_id
    validate_board_id(state.board_id)
    if type(state.turn_schedule) is not TurnSchedule:
        raise ValueError('Expected exact turn schedule')
    state.turn_schedule.__post_init__()
    _int(state.next_entity_id, "next_entity_id", 1)
    _int(state.next_order, "next_order", 1)
    _int(state.next_choice_id, 'next_choice_id', 1)
    _int(state.next_window_id, 'next_window_id', 1)
    from .overload_history import validate_state as validate_overload_state
    validate_overload_state(state)
    from .hero_health_history import validate_state as validate_hero_health_changes
    validate_hero_health_changes(state, registry)
    from .armor_gains import validate_state as validate_armor_gains
    validate_armor_gains(state, registry)
    from .hero_attack_gains import validate_state as validate_hero_attack_gains
    validate_hero_attack_gains(state,registry)
    from .healing_history import validate_state as validate_healing_history
    validate_healing_history(state, registry)
    from .damage_history import validate_state as validate_damage_history
    validate_damage_history(state, registry)
    from .deck_shuffles import validate_state as validate_shuffle_state
    validate_shuffle_state(state, registry)
    from .location_uses import validate_state as validate_location_uses
    validate_location_uses(state, registry)
    from .discard_history import validate_state as validate_discard_state
    validate_discard_state(state, registry)
    from .successful_summons import validate_state as validate_successful_summons
    validate_successful_summons(state, registry)
    from .resource_operations import validate_state as validate_resource_operations
    validate_resource_operations(state, registry)
    from .resources import validate_corpse_spend_history
    validate_corpse_spend_history(state, registry)
    from .resources import validate_mana_consumption_history
    validate_mana_consumption_history(state, registry)
    from .ability_families import validate_state as validate_ability_family_state
    validate_ability_family_state(state, registry)
    from .random_split_damage import validate_state as validate_split_damage_state
    validate_split_damage_state(state, registry)
    from .hero_lethal_windows import validate_state as validate_hero_lethal_state
    validate_hero_lethal_state(state, registry)
    if type(state.action_windows) is not list or any(type(w) is not ActionWindow for w in state.action_windows):
        raise ValueError('Invalid action window stack')


def _windows_and_opening(state, registry):
    previous_window = 0
    for window in state.action_windows:
        window.__post_init__()
        from .limited_triggers import validate_candidates
        validate_candidates(state,window.spellburst_candidates,window.player_id)
        if (not previous_window < window.id < state.next_window_id or window.source_id not in state.entities or
                (window.target_id is not None and window.target_id not in state.entities)):
            raise ValueError('Invalid action window order or entity reference')
        if window.kind == 'spell' and registry.card(state.entities[window.source_id].card_id).kind != CardType.SPELL:
            raise ValueError('Spell window requires a spell source')
        if window.kind == 'minion' and (state.entities[window.source_id].kind != CardType.MINION or state.entities[window.source_id].zone != Zone.PLAY):
            raise ValueError('Minion window requires a pending minion source')
        if window.kind == 'attack':
            if not all(state.entities[i].is_character for i in (window.source_id, window.target_id)):
                raise ValueError('Attack window requires characters')
            minion_source = state.entities[window.source_id].kind == CardType.MINION
            if minion_source != (window.attack_source_presence is not None):
                raise ValueError('Minion attack window requires its original board presence')
            if window.attack_source_presence is not None and window.attack_source_presence.presence_id >= state.next_order:
                raise ValueError('Attack source presence has not been allocated')
            minion_target = state.entities[window.target_id].kind == CardType.MINION
            if minion_target != (window.attack_target_presence is not None):
                raise ValueError('Minion attack target requires its original board presence')
            if window.attack_target_presence is not None and window.attack_target_presence.presence_id >= state.next_order:
                raise ValueError('Attack target presence has not been allocated')
        previous_window = window.id
    if state.pending_choice is not None:
        if not isinstance(state.pending_choice, PendingChoice):
            raise ValueError('pending_choice must be PendingChoice or None')
        state.pending_choice.__post_init__()
        if state.status != 'playing' or state.pending_choice.id >= state.next_choice_id:
            raise ValueError('Invalid pending choice state/counter')
        for item in state.pending_choice.options:
            if item.card_id is not None:
                registry.card(item.card_id)
            if item.entity_id is not None and item.entity_id not in state.entities:
                raise ValueError('Choice refers to a missing entity')
        if state.pending_choice.source_id is not None and state.pending_choice.source_id not in state.entities:
            raise ValueError('Choice source does not exist')
        if state.pending_choice.purpose == ChoicePurpose.MULLIGAN and (
                type(state.opening) is not OpeningState or state.opening.stage != 'mulligan'):
            raise ValueError('A mulligan choice requires the mulligan opening phase')
    if state.opening is not None:
        if type(state.opening) is not OpeningState:
            raise ValueError('opening must be OpeningState or None')
        state.opening.__post_init__()
        all_original = [i for group in state.opening.original_entities for i in group]
        if len(set(all_original)) != len(all_original):
            raise ValueError('Original deck entity identities must be distinct')
        for player_id, group in enumerate(state.opening.original_entities, 1):
            for entity_id in group:
                if entity_id not in state.entities or state.entities[entity_id].owner != player_id:
                    raise ValueError('Original deck entity has wrong owner or is missing')
        if any(entity_id not in state.entities for group in state.opening.offered for entity_id in group):
            raise ValueError('An offered opening entity is missing')
    for name in ("next_attachment_id", "next_death_id", "next_death_batch", "next_deathrattle_id"):
        _int(getattr(state, name), name, 1)
    _int(state.action_number, "action_number", 0)
    if state.status not in {"playing", "finished", "draw"}:
        raise ValueError("status must be playing, finished, or draw")
    if state.status == "finished" and state.winner is None:
        raise ValueError("a finished match must name a winning player")
    if state.winner is not None:
        _int(state.winner, "winner")
        if state.winner not in state.players or state.status != "finished":
            raise ValueError("only a finished match may name a winning player")


def _zone_membership(state, registry):
    locations: dict[int, tuple[int, Zone]] = {}

    def locate(entity_id: int, player_id: int, zone: Zone) -> None:
        _int(entity_id, f"{zone} entity ID", 1)
        if entity_id in locations:
            raise ValueError(f"entity {entity_id} occurs in more than one zone slot")
        entity = state.entities.get(entity_id)
        if entity is None:
            raise ValueError(f"zone {zone} references missing entity {entity_id}")
        if not isinstance(entity, Entity):
            raise ValueError(f"entity {entity_id} must be an Entity")
        if entity.zone != zone or entity.controller != player_id:
            raise ValueError(f"entity {entity_id} disagrees with its zone/controller")
        definition = registry.card(entity.card_id)
        if definition.choice_only:
            raise ValueError('Choice-only definitions cannot have physical entities')
        kind = definition.kind
        if zone == Zone.HERO and kind != CardType.HERO:
            raise ValueError(f"hero slot {entity_id} must contain a hero")
        if (zone == Zone.HERO and entity.entered_order < 1 and
                any(a.kind == 'trigger' for a in entity.abilities)):
            raise ValueError('Hero trigger carriers require their actual installation order')
        if kind == CardType.HERO and zone not in (Zone.HERO, Zone.GRAVEYARD) and not (
                definition.hero_card and zone in (Zone.HAND, Zone.DECK, Zone.SETASIDE)):
            raise ValueError(f"hero entity {entity_id} must remain in its hero slot")
        if zone == Zone.PLAY and kind != CardType.MINION:
            raise ValueError("Only pending minions use the play zone")
        if zone == Zone.BOARD and kind not in (CardType.MINION, CardType.LOCATION):
            raise ValueError(f"board entity {entity_id} must be a minion or location")
        for special, expected in ((Zone.WEAPON, CardType.WEAPON), (Zone.HERO_POWER, CardType.HERO_POWER)):
            if zone == special and kind != expected:
                raise ValueError(f'{special} slot requires {expected}')
        parked_power = (kind == CardType.HERO_POWER and zone == Zone.SETASIDE and any(type(b) is TemporaryHeroPowerReturn and
            b.original_id == entity_id and b.player_id == player_id and
            (b.original_epoch, b.original_order) == (entity.zone_epoch, entity.entered_order)
            for b in state.temporary_power_returns.values()))
        if kind == CardType.HERO_POWER and zone not in (Zone.HERO_POWER, Zone.GRAVEYARD) and not parked_power:
            raise ValueError('Hero powers cannot enter normal card zones')
        if kind == CardType.HERO_POWER and state.entities[entity_id].entered_order < 1:
            raise ValueError('Hero powers require an installation order')
        locations[entity_id] = (player_id, zone)

    for player_id, player in state.players.items():
        if not isinstance(player, PlayerState) or type(player.id) is not int or player.id != player_id:
            raise ValueError(f"player key {player_id} disagrees with player state")
        if player.hero_class is not None and (not isinstance(player.hero_class, CardClass)or player.hero_class==CardClass.DREAM):
            raise ValueError('Invalid current hero class')
        if player.starting_hero_power_card_id is not None:
            _name(player.starting_hero_power_card_id, 'starting Hero Power face')
            if registry.card(player.starting_hero_power_card_id).kind != CardType.HERO_POWER:
                raise ValueError('Starting Hero Power fact requires a known Hero Power face')
        if player.deck_class is not None and (not isinstance(player.deck_class, CardClass) or player.deck_class not in PLAYABLE_CARD_CLASSES):
            raise ValueError('Invalid starting deck class')
        if player.runes is not None:
            from .tourists import requires_runes
            if type(player.runes) is not Runes or not requires_runes(player.deck_class, player.original_deck, registry):
                raise ValueError('Rune loadout needs original Death Knight construction access')
            player.runes.__post_init__()
        if not isinstance(player.original_deck, tuple):
            raise ValueError('Original deck must be an immutable tuple')
        for card_id in player.original_deck:
            registry.card(card_id)
        from .sideboards import validate_player as validate_sideboard_player
        validate_sideboard_player(player, registry)
        from .void_decks import validate_player as validate_void_player
        validate_void_player(state, player, registry)
        for name in ("max_mana", "mana", "fatigue", "hero_power_uses_this_turn", "mana_cap",
                     "mana_spent", "temporary_mana", "overload_owed", "overload_locked"):
            _int(getattr(player, name), f"player {player_id} {name}", 0)
        if (not isinstance(player.resources, dict) or set(player.resources) != set(Resource) or
                any(not isinstance(k, Resource) for k in player.resources)):
            raise ValueError('Player resources must use exactly the known Resource keys')
        for amount in player.resources.values():
            _int(amount, 'resource amount', 0)
        locate(player.hero_id, player_id, Zone.HERO)
        hero_definition = registry.card(state.entities[player.hero_id].card_id)
        if not hero_definition.keep_hero_class:
            classes = hero_definition.metadata.classes if hero_definition.metadata is not None else ()
            expected_class = classes[0] if len(classes) == 1 else None
            if player.hero_class != expected_class:
                raise ValueError('Current hero class disagrees with its definition')
        for field, zone in (('weapon_id', Zone.WEAPON), ('hero_power_id', Zone.HERO_POWER)):
            _optional_id(getattr(player, field), field)
            if getattr(player, field) is not None:
                locate(getattr(player, field), player_id, zone)
        for name, zone in (("deck", Zone.DECK), ("hand", Zone.HAND),
                           ("board", Zone.BOARD), ("graveyard", Zone.GRAVEYARD), ("setaside", Zone.SETASIDE), ("pending_plays", Zone.PLAY), ("quests", Zone.QUEST), ("secrets", Zone.SECRET),
                           ("additional_hero_power_ids", Zone.HERO_POWER)):
            members = getattr(player, name)
            if not isinstance(members, list):
                raise ValueError(f"player {player_id} {name} must be a list")
            for entity_id in members:
                locate(entity_id, player_id, zone)
        if sum(state.entities[i].starship_building for i in player.board) > 1:
            raise ValueError('A player may build only one Starship at a time')
    return locations


def _attachment(state, registry, attachment, all_ids):
    attachment.__post_init__()
    if isinstance(attachment, (Enchantment, AbilityInstance)) and attachment.cthun_ritual is not None:
        from .cthun import validate_stamp
        validate_stamp(state, registry, attachment)
    if isinstance(attachment, AbilityInstance):
        from .printed_attack_permits import validate_attachment as validate_printed_permit_attachment
        validate_printed_permit_attachment(state, registry, attachment)
    if isinstance(attachment, AbilityInstance) and attachment.attack_source_binding is not None:
        from .board_presence import validate_attack_source_binding
        validate_attack_source_binding(state, attachment.attack_source_binding)
    if isinstance(attachment, AbilityInstance) and attachment.kind == 'aura' and type(attachment.aura_target) is not str:
        from .stat_auras import aura_recipient
        aura_recipient(state, attachment.aura_target)
    if isinstance(attachment, AbilityInstance) and attachment.devour_parent is not None:
        from .devoured_minions import validate_maw_link
        validate_maw_link(state, registry, attachment)
    if isinstance(attachment, AbilityInstance) and attachment.spell_repeat is not None:
        from .repeat_source_conditions import validate_source_declaration
        validate_source_declaration(registry, attachment.spell_repeat,
                                    allow_source=attachment.kind == 'spell_repeat')
        from .repeat_matching import validate_repeat_cost_declaration
        validate_repeat_cost_declaration(registry, attachment.spell_repeat)
    if isinstance(attachment, AbilityInstance):
        for spec in (attachment.battlecry_repeat, attachment.combo_repeat, attachment.deathrattle_repeat,
                     attachment.hero_power_repeat, attachment.end_turn_repeat):
            if spec is not None:
                from .repeat_source_conditions import validate_source_declaration
                validate_source_declaration(registry, spec)
    if type(attachment) in (BattlecryRepeatModifier, ComboRepeatModifier):
        from .repeat_source_conditions import validate_source_declaration
        validate_source_declaration(registry, attachment.spec, allow_source=False)
    if isinstance(attachment,AbilityInstance):
        from .deathrattles import validate_ability as validate_deathrattle_ability
        validate_deathrattle_ability(state,registry,attachment)
    if isinstance(attachment,(AbilityInstance,Enchantment)) and attachment.magnetic_id is not None:
        if attachment.magnetic_id > len(state.magnetic_history):
            raise ValueError('Unknown magnetic attachment group')
        if not attachment.remove_on_silence or (isinstance(attachment, AbilityInstance) and attachment.origin!='granted'):
            raise ValueError('Magnetic attachments must be removable grants')
        if isinstance(attachment, AbilityInstance):
            from .magnetic import transferable_ability
            if not transferable_ability(attachment):
                raise ValueError('Magnetic attachment cannot contain an entry-only ability')
        record = state.magnetic_history[attachment.magnetic_id - 1]
        if type(record) is not MagneticRecord or attachment.source_id != record.source_id:
            raise ValueError('Magnetic attachment has the wrong source')
        if isinstance(attachment, Enchantment) and (
                attachment.attack != record.attack or attachment.health != record.health or
                attachment.expires_turn is not None or attachment.label != 'magnetic'):
            raise ValueError('Magnetic numeric attachment disagrees with its frozen contribution')
    if attachment.source_id is not None and attachment.source_id not in state.entities:
        raise ValueError(f"attachment {attachment.id} refers to a missing source")
    if isinstance(attachment, AbilityInstance) and attachment.behavior_id is not None:
        registry.behavior(attachment.behavior_id)
        if attachment.kind == 'combo' and registry.card(attachment.combo_card_id).combo != attachment.behavior_id:
            raise ValueError('Combo ability differs from its declaration card')
        if attachment.kind == 'battlecry' and registry.card(attachment.battlecry_card_id).battlecry != attachment.behavior_id:
            raise ValueError('Battlecry ability differs from its declaration card')
    if isinstance(attachment, AbilityInstance) and attachment.activation is not None:
        registry.validate_activation(attachment.activation)
    if isinstance(attachment, AbilityInstance) and attachment.limited_trigger is not None:
        registry.validate_limited_trigger(attachment.limited_trigger)
    if isinstance(attachment, AbilityInstance) and attachment.hand_progress is not None:
        registry.validate_hand_progress(attachment.hand_progress)
        from .held_spells import validate_ability as validate_held_spell_ability
        validate_held_spell_ability(state,registry,attachment)
        from .held_mana import validate_ability as validate_held_mana_ability
        validate_held_mana_ability(state,registry,attachment)
        from .held_opponent_copies import validate_ability as validate_held_copy_ability
        validate_held_copy_ability(state,registry,attachment)
        from .held_higher_cost import validate_ability as validate_higher_cost_ability
        validate_higher_cost_ability(state,registry,attachment)
        from .hand_progress import validate_cast_progress
        validate_cast_progress(state, attachment)
        for key in attachment.progress_keys:
            if key.startswith('higher_cost:'): continue
            prefix, number = key.split(':'); number = int(number)
            if prefix == 'play' and number > len(state.play_history) or prefix == 'death' and number >= state.next_death_id:
                raise ValueError('Progress references a missing play or death')
    all_ids.add(attachment.id)


def _player_attachments(state, registry, current_ids, all_ids):
    from .choose_policies import ChooseBothModifier
    occupied_orders = {e.entered_order for e in state.entities.values() if e.entered_order > 0}
    for player in state.players.values():
        if type(player.choose_both_modifiers) is not list or any(type(m) is not ChooseBothModifier for m in player.choose_both_modifiers):
            raise ValueError('Player Choose Both policies require exact modifier instances')
        for modifier in player.choose_both_modifiers:
            _attachment(state, registry, modifier, all_ids)
            if modifier.source_card_id is not None: registry.card(modifier.source_card_id)
            if modifier.player_id != player.id or modifier.created_turn > state.turn or modifier.id in current_ids:
                raise ValueError('Invalid Choose Both policy owner, creation or duplicate identity')
            current_ids.add(modifier.id)
        if any(a.id >= b.id for a, b in zip(player.choose_both_modifiers, player.choose_both_modifiers[1:])):
            raise ValueError('Choose Both policies require acquisition order')
        for group, cls, label in (
                (player.spell_modifiers, SpellRepeatModifier, 'Spell'),
                (player.battlecry_modifiers, BattlecryRepeatModifier, 'Battlecry'),
                (player.combo_modifiers, ComboRepeatModifier, 'Combo')):
            if type(group) is not list or any(type(m) is not cls for m in group):
                raise ValueError(f'Player {label} modifiers must contain modifier instances')
            for modifier in group:
                if cls is SpellRepeatModifier:
                    from .repeat_matching import validate_repeat_cost_declaration
                    validate_repeat_cost_declaration(registry, modifier.spec)
                _attachment(state, registry, modifier, all_ids)
                if modifier.source_card_id is not None:
                    registry.card(modifier.source_card_id)
                if modifier.created_turn > state.turn or modifier.id in current_ids:
                    raise ValueError(f'Invalid {label} modifier creation or duplicate ID')
                current_ids.add(modifier.id)
            if any(a.id >= b.id for a, b in zip(group, group[1:])):
                raise ValueError(f'{label} modifiers must preserve acquisition order')
        if type(player.player_effects) is not list or any(type(e) is not PlayerEffect for e in player.player_effects):
            raise ValueError('Player effects must contain PlayerEffect instances')
        for effect in player.player_effects:
            effect.__post_init__()
            spec = registry.player_effect(effect.spec_id)
            spec.__post_init__()
            from .issued_spell_sets import validate_instance as validate_issued_spell_instance
            validate_issued_spell_instance(state,registry,player.id,effect)
            if (spec.kind == 'adaptations') != bool(effect.adaptations):
                raise ValueError('Player effect Adaptation material differs from its registered kind')
            from .player_effects import validate_cost_binding
            validate_cost_binding(state, registry, player.id, effect)
            from .hand_inspection import validate_program as validate_hand_investigation
            validate_hand_investigation(state, registry, player.id, effect)
            if spec.kind in ('turn_rule','turn_trigger','next_spell_damage','next_healing_damage','next_power_damage','next_spell_adjacent') and effect.created_turn != state.turn:
                raise ValueError('Current-turn target rule cannot survive into another actual turn')
            from .repeat_source_conditions import validate_source_declaration
            for repeat in spec.end_turn_repeats:
                validate_source_declaration(registry, repeat, allow_source=False)
            registry.card(effect.source_card_id)
            if spec.capture_health_source and effect.source_allocation is None:
                raise ValueError('Sigil lost its declared original health source')
            from .aura_duration import duration as original_aura_duration
            maximum_duration = original_aura_duration(state, registry, spec, effect.source_id,
                                                       player.id, effect.aura_duration_cast_id,
                                                       grants=effect.aura_duration_grants)
            if (effect.source_id not in state.entities or effect.created_turn > state.turn or
                    effect.entered_order >= state.next_order or
                    (spec.duration is None) != (effect.remaining_turns is None) or
                    (spec.duration is not None and effect.remaining_turns > maximum_duration)):
                raise ValueError('Invalid player effect source, order or countdown')
            if effect.source_allocation is not None:
                from .allocation_facts import allocation_from_payload,validate_allocation
                validate_allocation(state,registry,allocation_from_payload(effect.source_allocation))
                if effect.source_player_id!=player.id:raise ValueError('Captured player effect changed its original beneficiary')
            if effect.id in current_ids:
                raise ValueError('Duplicate player effect instance ID')
            if effect.entered_order in occupied_orders:
                raise ValueError('Duplicate player effect acquisition order')
            occupied_orders.add(effect.entered_order)
            current_ids.add(effect.id)
            all_ids.add(effect.id)
        if any(a.id >= b.id or a.entered_order >= b.entered_order
               for a, b in zip(player.player_effects, player.player_effects[1:])):
            raise ValueError('Player effects must preserve acquisition order')
        if not isinstance(player.cost_modifiers, list) or any(not isinstance(m, CostModifier) for m in player.cost_modifiers):
            raise ValueError('Player cost_modifiers must contain CostModifier instances')
        for modifier in player.cost_modifiers:
            _attachment(state, registry, modifier, all_ids)
            if modifier.player_effect_id is not None:
                from .player_effects import validate_modifier_owner
                validate_modifier_owner(state, registry, player.id, modifier)
            if modifier.id in current_ids:
                raise ValueError('Duplicate cost modifier ID')
            current_ids.add(modifier.id)
        if any(a.id >= b.id for a, b in zip(player.cost_modifiers, player.cost_modifiers[1:])):
            raise ValueError('Cost modifiers must preserve acquisition order')


def _entity_identity(state, registry, entity_id, entity, locations, current_ids, all_ids):
    _int(entity_id, "entity dictionary key", 1)
    if not isinstance(entity, Entity) or type(entity.id) is not int or entity.id != entity_id:
        raise ValueError(f"entity key {entity_id} disagrees with entity state")
    if entity_id not in locations:
        raise ValueError(f"entity {entity_id} is absent from all zone slots")
    for name in ("owner", "controller"):
        value = getattr(entity, name)
        _int(value, f"entity {entity_id} {name}")
        if value not in state.players:
            raise ValueError(f"entity {entity_id} has an invalid {name}")
    if not isinstance(entity.zone, Zone):
        raise ValueError(f"entity {entity_id} must use a Zone enum")
    validate_composition(entity, registry)
    if entity.choose_branch is not None:
        from .choose_branch_state import validate_selection
        validate_selection(registry, entity.choose_branch, card_id=entity.card_id)
    if type(entity.kind) is not CardType or entity.kind != registry.card(entity.card_id).kind:
        raise ValueError('Entity type disagrees with its definition')
    if entity.spell_mana_freeze is not None:
        from .spell_mana_freeze import SpellManaFreezeState
        if type(entity.spell_mana_freeze)is not SpellManaFreezeState:
            raise ValueError('Conditional Freeze requires its exact typed state')
        identity=entity.spell_mana_freeze.id
        if identity in current_ids:raise ValueError('Duplicate conditional Freeze activation')
        current_ids.add(identity);all_ids.add(identity)
    if entity.secret_expiry is not None:
        from .secret_expirations import validate_entity as validate_secret_expiry
        validate_secret_expiry(state,registry,entity)
    if (entity.zone == Zone.SECRET) != (entity.secret_instance_id is not None):
        raise ValueError('Secret instance belongs only to secret zone')
    if entity.secret_instance_id is not None:
        _int(entity.secret_instance_id, 'secret instance', 1)
        if registry.card(entity.card_id).secret is None or entity.secret_instance_id in current_ids:
            raise ValueError('Invalid or duplicate secret instance')
        current_ids.add(entity.secret_instance_id)
        all_ids.add(entity.secret_instance_id)
    if (entity.zone == Zone.QUEST) != (entity.quest_progress is not None):
        raise ValueError('Quest progress belongs only to the quest zone')
    if entity.quest_progress is not None:
        progress, spec = entity.quest_progress, registry.card(entity.card_id).quest
        if type(progress) is not QuestProgress or spec is None:
            raise ValueError('Invalid quest progress or definition')
        progress.__post_init__()
        if any(identity > len(state.play_history) or not state.play_history[identity-1].completed for identity in progress.completed_before):
            raise ValueError('Quest activation borrowed an unknown or incomplete original play')
        if progress.stage >= len(spec.stages):
            raise ValueError('Invalid quest stage')
        goal = spec.stages[progress.stage].goal
        if progress.value > goal or progress.completing != (progress.value == goal) or len(progress.keys) > progress.value:
            raise ValueError('Invalid quest progress total')
        if progress.id in current_ids:
            raise ValueError('Duplicate quest instance ID')
        current_ids.add(progress.id)
        all_ids.add(progress.id)
    _int(entity.location_cooldown, 'location_cooldown', 0)
    if entity.kind != CardType.LOCATION and entity.location_cooldown:
        raise ValueError('Only locations have a location cooldown')
    if entity.kind == CardType.LOCATION and (entity.base_attack or entity.base_health or entity.damage or
            entity.armor or entity.attack_bonus or entity.health_bonus or entity.aura_attack or entity.aura_health or
            entity.frozen or any(k!=Keyword.HERALD for k in entity.keywords) or entity.weapon_attack or entity.attacks_this_turn or entity.silenced):
        raise ValueError('Locations cannot have character combat state')
    permanent_dormancy = registry.card(entity.card_id).permanent_dormancy
    if (entity.zone == Zone.BOARD and permanent_dormancy and
            entity.dormancy is None):
        raise ValueError('Permanent board carrier requires its dormant lifecycle')
    if entity.dormancy is not None:
        if type(entity.dormancy) is not DormancyState:
            raise ValueError('Invalid dormancy state')
        entity.dormancy.__post_init__()
        if entity.dormancy.permanent != permanent_dormancy:
            raise ValueError('Dormancy permanence disagrees with its definition')
        from .stat_auras import controlled_card_bonus
        dormant_bonus = controlled_card_bonus(state, registry, entity)
        if (entity.kind != CardType.MINION or entity.zone != Zone.BOARD or entity.starship_building or
                entity.dormancy.started_turn > state.turn or
                entity.dormancy.first_death_id > state.next_death_id or
                entity.dormancy.first_cast_id > len(state.cast_history) + 1 or entity.keywords or
                (entity.aura_attack, entity.aura_health) != dormant_bonus):
            raise ValueError('Dormancy requires an inactive board minion')
        if entity.dormancy.id in current_ids:
            raise ValueError('Duplicate dormancy instance ID')
        current_ids.add(entity.dormancy.id)
        all_ids.add(entity.dormancy.id)
    _bool(entity.starship_building, 'starship_building')
    if entity.starship_building and (not entity.components or entity.zone != Zone.BOARD or
            entity.damage or entity.armor or entity.doomed or entity.silenced or entity.enchantments or
            entity.frozen or entity.attacks_this_turn or entity.aura_attack or entity.aura_health):
        raise ValueError('Invalid Starship construction state')


def _entity_stats(state, registry, entity_id, entity, board_presence_ids):
    for name in ("base_attack", "base_health", "base_cost", "damage", "armor",
                 "attacks_this_turn", "summoned_turn", "entered_order", "zone_epoch"):
        _int(getattr(entity, name), f"entity {entity_id} {name}", 0)
    _bool(entity.old_god_free_used, f"entity {entity_id} old_god_free_used")
    if entity.zone == Zone.BOARD and entity.kind == CardType.MINION:
        _int(entity.board_presence_id, 'board presence identity', 1)
        if entity.board_presence_id > entity.entered_order or entity.board_presence_id >= state.next_order:
            raise ValueError('Board presence identity exceeds its original entry allocation')
        if entity.board_presence_id in board_presence_ids:
            raise ValueError('Physical board residents must have distinct identities')
        board_presence_ids.add(entity.board_presence_id)
    elif entity.board_presence_id is not None:
        raise ValueError('Only a minion on the board carries a residence identity')
    for name in ("attack_bonus", "health_bonus", "cost_modifier", "aura_attack"):
        _int(getattr(entity, name), f"entity {entity_id} {name}")
    if type(entity.doomed) is not bool:
        raise ValueError(f"entity {entity_id} doomed must be boolean")
    from .death_causes import dying
    if dying(entity) and entity.death_cause is None:
        raise ValueError('Fatal entity requires its captured death cause')
    if entity.death_cause is not None:
        from .death_causes import dying, validate_in_state
        if type(entity.death_cause) is not DeathCause:
            raise ValueError('Invalid entity death cause')
        validate_in_state(state, registry, entity.death_cause)
        cause = entity.death_cause
        if (not dying(entity) or cause.target_id != entity.id or cause.target_card_id != entity.card_id
                or cause.target_zone_epoch != entity.zone_epoch or cause.target_entered_order > entity.entered_order):
            raise ValueError('Entity death cause belongs to a different incarnation or rescued entity')
    if not isinstance(entity.keywords, set) or any(not isinstance(k, Keyword) for k in entity.keywords):
        raise ValueError(f"entity {entity_id} keywords must be a set of Keyword values")
    _bool(entity.silenced, f"entity {entity_id} silenced")
    _int(entity.aura_health, f"entity {entity_id} aura_health", 0)
    _int(entity.durability, 'durability')
    _int(entity.weapon_attack, 'weapon_attack', 0)
    _int(entity.uses_this_turn, 'uses_this_turn', 0)
    _int(entity.use_limit, 'use_limit', 1)
    _int(entity.corpse_value, 'corpse_value', 0)
    if registry.card(entity.card_id).kind != CardType.MINION and entity.corpse_value:
        raise ValueError('Only minions may produce corpses')
    if not isinstance(entity.weapon_keywords, set) or any(not isinstance(k, Keyword) for k in entity.weapon_keywords):
        raise ValueError('weapon_keywords must be a Keyword set')
    if not isinstance(entity.aura_keywords, set) or any(not isinstance(k, Keyword) for k in entity.aura_keywords):
        raise ValueError('aura_keywords must be a Keyword set')
    if not isinstance(entity.hand_aura_keywords, set) or any(not isinstance(k, Keyword) for k in entity.hand_aura_keywords):
        raise ValueError('hand_aura_keywords must be a Keyword set')
    if not isinstance(entity.conditional_keywords, set) or any(not isinstance(k, Keyword) for k in entity.conditional_keywords):
        raise ValueError('conditional_keywords must be a Keyword set')
    _int(entity.conditional_attack, 'conditional_attack', 0)
    if entity.kind not in (CardType.WEAPON, CardType.LOCATION) and entity.durability != 0:
        raise ValueError('Only weapons and locations have durability')
    if entity.kind not in (CardType.HERO_POWER, CardType.LOCATION) and (entity.uses_this_turn or entity.use_limit != 1):
        raise ValueError('Only hero powers and locations have usage state')
    _optional_id(entity.frozen_until_owner_turn, f"entity {entity_id} frozen_until_owner_turn")
    if (entity.active and entity.is_character and entity.zone in (Zone.BOARD, Zone.HERO) and
            entity.frozen and Keyword.CANT_BE_FROZEN in entity.keywords):
        raise ValueError("Freeze-protected character cannot retain a frozen deadline")
    _optional_id(entity.origin_entity_id, f"entity {entity_id} origin_entity_id")
    _bool(entity.face_replaced, f"entity {entity_id} face_replaced")
    if entity.origin_entity_id is not None and entity.origin_entity_id not in state.entities:
        raise ValueError(f"entity {entity_id} refers to a missing origin entity")
    from .held_opponent_copies import validate_origin
    validate_origin(state, registry, entity.copy_origin, entity.id)


def _keyword_and_power_sources(registry, card_id, kind, attachments, components):
    from .keyword_auras import validate_carrier as validate_conditional_keyword_carrier
    validate_conditional_keyword_carrier(registry, card_id, kind, attachments, components)
    from .deathrattles import validate_prohibition_carrier
    validate_prohibition_carrier(registry, card_id, kind, attachments, components)
    from .hero_powers import validate_prohibition_carrier as validate_power_prohibition
    validate_power_prohibition(registry, card_id, kind, attachments, components)
    from .hero_powers import validate_use_aura_carrier
    validate_use_aura_carrier(registry, card_id, kind, attachments, components)


def _shared_carriers(state, registry, card_id, kind, attachments, components):
    from .stat_auras import validate_carrier as validate_conditional_stat_aura_carrier
    validate_conditional_stat_aura_carrier(registry, card_id, kind, attachments, components)
    from .costs import validate_cost_aura_carrier
    validate_cost_aura_carrier(registry, card_id, kind, attachments, components)
    from .corpse_gains import validate_carrier as validate_corpse_gain_carrier
    validate_corpse_gain_carrier(registry, card_id, kind, attachments, components)
    from .turn_start_draws import validate_carrier as validate_turn_draw_carrier
    validate_turn_draw_carrier(registry,card_id,kind,attachments,components)
    from .native_producer_quantities import validate_carrier as validate_native_quantity_carrier
    validate_native_quantity_carrier(registry,card_id,kind,attachments,components)
    from .native_spell_values import validate_carrier as validate_native_spell_carrier
    validate_native_spell_carrier(state,registry,card_id,kind,attachments)
    from .health_rules import validate_school_spell_damage_carrier
    validate_school_spell_damage_carrier(registry, card_id, kind, attachments, components)
    from .weapon_damage_replacement import validate_carrier as validate_weapon_damage_carrier
    validate_weapon_damage_carrier(registry, card_id, kind, attachments)
    from .fatal_damage_secrets import validate_carrier as validate_fatal_secret_carrier
    validate_fatal_secret_carrier(registry,card_id,kind,attachments)
    from .shield_durability import validate_carrier as validate_shield_hit_carrier
    validate_shield_hit_carrier(registry,card_id,kind,attachments)
    from .nature_damage_replacements import validate_carrier as validate_nature_damage_carrier
    validate_nature_damage_carrier(registry,card_id,kind,attachments)
    from .native_conditions import validate_carrier as validate_native_condition_carrier
    validate_native_condition_carrier(registry,card_id,kind,attachments,components)
    from .deathrattle_memory import validate_carrier as validate_deathrattle_memory_carrier
    validate_deathrattle_memory_carrier(state,registry,card_id,kind,attachments,components)
    from .dormancy import validate_board_full_carrier
    validate_board_full_carrier(registry,card_id,kind,attachments)
    from .cleave import validate_carrier as validate_cleave_carrier
    validate_cleave_carrier(registry, card_id, kind, attachments, components)
    from .crafted_faces import validate_dormant_carrier
    validate_dormant_carrier(registry, card_id, kind, attachments, components)
    from .health_floors import validate_carrier as validate_floor_carrier
    validate_floor_carrier(registry, card_id, kind, attachments, components)
    from .health_loss_floors import validate_carrier as validate_loss_floor_carrier
    validate_loss_floor_carrier(registry, card_id, kind, attachments, components)


def _entity_attachments(state, registry, entity_id, entity, current_ids, all_ids):
    for name, cls in (("abilities", AbilityInstance), ("enchantments", Enchantment)):
        attachments = getattr(entity, name)
        if not isinstance(attachments, list) or any(not isinstance(item, cls) for item in attachments):
            raise ValueError(f"entity {entity_id} {name} must be a list of {cls.__name__}")
        if name == 'abilities':
            from .discard_history import validate_carrier as validate_discard_carrier
            validate_discard_carrier(registry, entity.card_id, entity.kind, attachments, entity.components)
            from .zones import validate_destroyed_carrier
            validate_destroyed_carrier(registry, entity.card_id, entity.kind, attachments, entity.components)
            from .printed_attack_permits import validate_carrier
            validate_carrier(state, registry, entity.card_id, entity.kind, attachments)
            from .stat_relations import (validate_carrier as validate_stat_relation_carrier,
                                         conditional_attack)
            validate_stat_relation_carrier(registry, entity.card_id, entity.kind, attachments, entity.components)
            if entity.conditional_attack != conditional_attack(state, entity, registry):
                raise ValueError('Stale conditional self Attack in its captured state')
            from .keyword_auras import conditional_keywords
            _keyword_and_power_sources(registry, entity.card_id, entity.kind, attachments, entity.components)
            if entity.conditional_keywords != conditional_keywords(state, entity):
                raise ValueError('Stale conditional self keyword cache in its captured state')
            _shared_carriers(state, registry, entity.card_id, entity.kind, attachments, entity.components)
        for attachment in attachments:
            _attachment(state, registry, attachment, all_ids)
            if type(attachment) is Enchantment and attachment.hand_play_lock is not None:
                from .hand_play_locks import validate_clock
                validate_clock(state, attachment.hand_play_lock)
            if type(attachment) is Enchantment and attachment.tribe_change is not None and entity.kind != CardType.MINION:
                raise ValueError('Current tribe change requires a minion carrier')
            if type(attachment) is Enchantment and attachment.display_name is not None and entity.kind != CardType.MINION:
                raise ValueError('Current minion name requires a minion carrier')
            if type(attachment) is Enchantment and attachment.control_return_player_id is not None:
                if (entity.kind != CardType.MINION or entity.zone not in (Zone.BOARD, Zone.GRAVEYARD) or
                        attachment.expires_turn is not None and attachment.expires_turn > state.turn):
                    raise ValueError('Temporary control requires a resident or dead current-turn minion carrier')
                if attachment.control_return_expiry is not None:
                    from .timed_keywords import validate_deadline
                    validate_deadline(state, attachment.control_return_expiry)
            if isinstance(attachment, AbilityInstance):
                from .timed_keywords import validate_instance
                validate_instance(state, entity, attachment)
                if attachment.kind=='after_play' and entity.kind not in (
                        CardType.MINION,CardType.SPELL,CardType.WEAPON,CardType.HERO,CardType.LOCATION):
                    raise ValueError('After-play body requires a physical hand-playable kind')
                if entity.kind == CardType.HERO_POWER and attachment.kind == 'health_rule':
                    from .health_rules import validate_power_health_rule
                    validate_power_health_rule(attachment)
                if attachment.health_rule_expiry is not None:
                    from .timed_keywords import validate_deadline
                    if entity.kind!=CardType.HERO:raise ValueError('Owner health deadline requires a hero carrier')
                    validate_deadline(state,attachment.health_rule_expiry)
                if attachment.limited_trigger_deadline is not None:
                    from .timed_keywords import validate_deadline
                    validate_deadline(state, attachment.limited_trigger_deadline)
                if attachment.attack_policy_expiry is not None:
                    from .attack_policies import validate_next_owner_end
                    if entity.kind!=CardType.MINION:raise ValueError('Timed attack restriction requires a minion carrier')
                    validate_next_owner_end(state,attachment.attack_policy_expiry)
            elif attachment.owner_turn_expiry is not None:
                from .timed_keywords import validate_deadline
                if entity.kind not in (CardType.MINION, CardType.HERO):
                    raise ValueError('Numeric owner expiry requires an existing character buff carrier')
                validate_deadline(state, attachment.owner_turn_expiry)
            if (isinstance(attachment, AbilityInstance) and attachment.kind == 'attack_policy' and
                    entity.kind not in (CardType.MINION, CardType.HERO, CardType.WEAPON)):
                raise ValueError('Invalid attack policy carrier')
            if (isinstance(attachment, AbilityInstance) and attachment.kind == 'cost_aura' and
                    entity.kind not in (CardType.MINION, CardType.WEAPON, CardType.LOCATION) and not (
                        entity.kind == CardType.SPELL and attachment.cost_aura.hand_adjacent) and not (
                        entity.kind==CardType.HERO_POWER and entity.card_id in registry.passive_hero_power_profiles)):
                raise ValueError('Invalid cost aura carrier')
            if (isinstance(attachment,AbilityInstance) and attachment.end_turn_spec is not None and
                    entity.kind not in (CardType.MINION,CardType.WEAPON,CardType.LOCATION,CardType.HERO_POWER,CardType.HERO)):
                raise ValueError('Invalid classified end-turn carrier')
            if (isinstance(attachment, AbilityInstance) and attachment.kind in ('spell_repeat','battlecry_repeat','combo_repeat','deathrattle_repeat','hero_power_repeat','end_turn_repeat') and
                    entity.kind != CardType.MINION and not(entity.kind==CardType.HERO_POWER and
                        attachment.kind=='battlecry_repeat'and entity.card_id in registry.passive_hero_power_profiles)):
                raise ValueError('Invalid spell repeat aura carrier')
            if isinstance(attachment, AbilityInstance) and attachment.kind in ('card_spell_repeat','card_cast_repeat') and entity.kind!=CardType.SPELL:
                raise ValueError('Invalid card spell repeat carrier')
            if (isinstance(attachment, AbilityInstance) and attachment.kind == 'rewind_retention' and
                    entity.kind != CardType.MINION):
                raise ValueError('Invalid Rewind retention carrier')
            if (isinstance(attachment, AbilityInstance) and attachment.health_loss_replacement is not None and
                    entity.kind != CardType.MINION):
                raise ValueError('Invalid health loss replacement carrier')
            if isinstance(attachment,AbilityInstance) and attachment.weapon_wear_policy is not None:
                expected=CardType.WEAPON if attachment.weapon_wear_policy.profile.scope=='self_weapon'else CardType.MINION
                if entity.kind!=expected:raise ValueError('Invalid wear policy physical carrier')
                if attachment.weapon_wear_declaration is not None:
                    from .weapon_wear import declared_spec
                    if declared_spec(registry,attachment.weapon_wear_declaration)!=attachment.weapon_wear_policy:raise ValueError('Foreign declared wear row')
            if isinstance(attachment, AbilityInstance) and attachment.limited_trigger is not None:
                from .limited_triggers import supports_carrier
                if not supports_carrier(entity.kind,attachment.limited_trigger):
                    raise ValueError('Invalid finite trigger carrier')
            if isinstance(attachment, AbilityInstance) and attachment.counter_policy is not None and entity.kind != CardType.MINION:
                raise ValueError('Counter policy requires a minion carrier')
            if isinstance(attachment, AbilityInstance) and attachment.reborn_policy is not None and entity.kind != CardType.MINION:
                raise ValueError('Full-health Reborn requires a minion carrier')
            if isinstance(attachment, AbilityInstance) and attachment.reborn_policy is not None and attachment.origin == 'printed':
                if (registry.card(entity.card_id).reborn_policy != attachment.reborn_policy or attachment.source_id != entity.id or
                        sum(a.kind=='keyword'and a.keyword==Keyword.REBORN and a.origin=='printed'and a.reborn_policy is not None for a in entity.abilities)>1):
                    raise ValueError('Native Reborn differs from its complete printed declaration')
            if isinstance(attachment, AbilityInstance) and entity.kind == CardType.SPELL and attachment.kind == 'spell_damage':
                from .stored_spell_damage import validate_local_ability
                validate_local_ability(attachment)
            if attachment.id in current_ids:
                raise ValueError("current attachment IDs must be globally unique")
            current_ids.add(attachment.id)
        if name == "enchantments" and any(a.id >= b.id for a, b in zip(attachments, attachments[1:])):
            raise ValueError("enchantments must preserve acquisition order")


def _entity_bindings(state, registry, entity):
    activated = [a.activation.id for a in entity.abilities if a.kind == 'activated']
    progress = [a for a in entity.abilities if a.kind == 'hand_progress']
    if any(a.kind == 'limited_trigger' and a.limited_trigger.reset in ('turn','cycle_turn') and
           a.trigger_turn != state.turn for a in entity.abilities):
        raise ValueError('Finite trigger budget differs from the actual current turn')
    if len(progress) > 1 or progress and entity.kind not in (CardType.MINION, CardType.SPELL, CardType.WEAPON):
        raise ValueError('Invalid hand progress carrier or duplicate instance')
    from .hand_mirrors import validate_entity as validate_hand_mirror_entity
    validate_hand_mirror_entity(state,registry,entity)
    from .spell_mirrors import validate_entity as validate_spell_mirror_entity
    validate_spell_mirror_entity(state,registry,entity)
    from .draw_cast_grants import validate_entity as validate_draw_cast_entity
    validate_draw_cast_entity(state,registry,entity)
    from .native_random_targets import validate_carrier as validate_random_target_carrier
    validate_random_target_carrier(registry,entity.card_id,entity.kind,entity.abilities,entity.components)
    from .school_freeze import validate_entity as validate_school_freeze_entity
    validate_school_freeze_entity(registry,entity)
    from .hero_power_targets import validate_carrier as validate_power_target_carrier
    validate_power_target_carrier(registry,entity.card_id,entity.kind,entity.abilities,entity.components)
    defining = [a for a in entity.abilities if a.kind == 'defining_hand_source']
    if len(defining) > 1:
        raise ValueError('Duplicate native defining source on a physical card')
    for binding in defining:
        registry.validate_defining_hand_binding(entity, binding)
    if len(activated) != len(set(activated)):
        raise ValueError('Duplicate activated ability key on an entity')
    if any(a.kind == 'keyword' and a.keyword == Keyword.TITAN and not a.consumed for a in entity.abilities):
        if entity.kind != CardType.MINION or len(activated) != 3:
            raise ValueError('Titan requires three finite ability instances')
    if any(a.kind == 'keyword' and a.keyword == Keyword.OLD_GOD and not a.consumed for a in entity.abilities):
        if entity.kind != CardType.MINION or len(activated) != 4 or Keyword.TITAN in entity.keywords:
            raise ValueError('Old God requires four finite ability instances and its independent policy')


def _deaths(state, registry, all_ids):
    if not isinstance(state.death_history, list):
        raise ValueError("death_history must be a list")
    previous_record_id = previous_batch = 0
    batch_turns: dict[int, int] = {}
    batch_entities: set[tuple[int, int]] = set()
    for record in state.death_history:
        if not isinstance(record, DeathRecord):
            raise ValueError("death_history must contain DeathRecord values")
        record.__post_init__()
        from .death_self_copies import validate_death_source
        validate_death_source(record, state, registry)
        from .death_neighbors import validate_record as validate_death_neighbors
        validate_death_neighbors(state, record)
        from .death_causes import validate_in_state
        validate_in_state(state, registry, record.cause)
        validate_composition(record, registry)
        if record.entity_id not in state.entities:
            raise ValueError("death record refers to a missing entity")
        kind = registry.card(record.card_id).kind
        if kind not in {Zone.BOARD:(CardType.MINION,CardType.LOCATION),Zone.WEAPON:(CardType.WEAPON,),Zone.HERO:(CardType.HERO,)}[record.zone]:
            raise ValueError('Invalid destruction record type')
        if kind == CardType.LOCATION and (record.corpse_value or record.max_health or record.attack or record.damage):
            raise ValueError('Location destruction cannot carry character death stats')
        if registry.card(state.entities[record.entity_id].card_id).kind != kind and (
                record.copy_source is None or record.copy_source.origin.kind != kind or
                state.entities[record.entity_id].zone_epoch <= record.copy_source.origin.zone_epoch+1):
            raise ValueError('Death record entity/type does not match its original frozen lifetime')
        if record.id <= previous_record_id or record.batch < previous_batch:
            raise ValueError("death history IDs must increase and batches cannot move backwards")
        if record.id >= state.next_death_id or record.batch >= state.next_death_batch:
            raise ValueError("death counters must be greater than recorded IDs and batches")
        if record.turn > state.turn:
            raise ValueError("death record cannot refer to a future turn")
        if record.batch in batch_turns and batch_turns[record.batch] != record.turn:
            raise ValueError("one death batch cannot span multiple turns")
        if (record.batch, record.entity_id) in batch_entities:
            raise ValueError("an entity cannot die twice in the same death batch")
        batch_turns[record.batch] = record.turn
        batch_entities.add((record.batch, record.entity_id))
        previous_record_id, previous_batch = record.id, record.batch
        from .printed_attack_permits import validate_carrier
        validate_carrier(state, registry, record.card_id, kind, record.abilities)
        from .stat_relations import validate_carrier as validate_stat_relation_carrier
        validate_stat_relation_carrier(registry, record.card_id, kind, record.abilities, record.components)
        from .discard_history import validate_carrier as validate_discard_carrier
        validate_discard_carrier(registry, record.card_id, kind, record.abilities, record.components)
        _keyword_and_power_sources(registry, record.card_id, kind, record.abilities, record.components)
        _shared_carriers(state, registry, record.card_id, kind, record.abilities, record.components)
        if record.cause is not None and record.cause.result:
            from .health_floors import validate_result
            from .health_outcomes import result_from_payload
            validate_result(state, registry, result_from_payload(record.cause.result))
        _death_attachments(state, registry, record, kind, all_ids)


def _death_attachments(state, registry, record, kind, all_ids):
    for attachment in (*record.abilities, *record.enchantments):
        _attachment(state, registry, attachment, all_ids)
        if isinstance(attachment,AbilityInstance) and attachment.limited_trigger_deadline is not None:
            from .timed_keywords import validate_deadline
            if attachment.limited_trigger_deadline.created_turn > record.turn:
                raise ValueError('Frozen finite start deadline was created after this death')
            validate_deadline(state, attachment.limited_trigger_deadline)
        if isinstance(attachment,AbilityInstance) and attachment.attack_policy_expiry is not None:
            from .attack_policies import validate_next_owner_end
            if kind!=CardType.MINION or attachment.attack_policy_expiry.created_turn>record.turn:
                raise ValueError('Frozen attack deadline exceeds its original minion death')
            validate_next_owner_end(state,attachment.attack_policy_expiry)
        if type(attachment) is Enchantment and attachment.hand_play_lock is not None:
            from .hand_play_locks import validate_clock
            lock = attachment.hand_play_lock
            created_turn = lock.deadline.created_turn if type(lock) is HandPlayLock else lock.created_turn
            if created_turn > record.turn:
                raise ValueError('Frozen hand play lock was created after this death')
            validate_clock(state, attachment.hand_play_lock)
        if type(attachment) is Enchantment and attachment.owner_turn_expiry is not None:
            from .timed_keywords import validate_deadline
            if kind not in (CardType.MINION, CardType.HERO) or attachment.owner_turn_expiry.created_turn > record.turn:
                raise ValueError('Frozen numeric owner expiry exceeds its character death window')
            validate_deadline(state, attachment.owner_turn_expiry)
        if isinstance(attachment, AbilityInstance) and attachment.reborn_policy is not None and kind != CardType.MINION:
            raise ValueError('Frozen full-health Reborn requires a minion carrier')
        if isinstance(attachment, AbilityInstance) and attachment.reborn_policy is not None and attachment.origin == 'printed':
            if (registry.card(record.card_id).reborn_policy != attachment.reborn_policy or attachment.source_id != record.entity_id or
                    sum(a.kind=='keyword'and a.keyword==Keyword.REBORN and a.origin=='printed'and a.reborn_policy is not None for a in record.abilities)>1):
                raise ValueError('Frozen native Reborn differs from its printed declaration')
        if type(attachment) is Enchantment and attachment.tribe_change is not None and kind != CardType.MINION:
            raise ValueError('Frozen tribe change requires a minion carrier')
        if type(attachment) is Enchantment and attachment.display_name is not None and kind != CardType.MINION:
            raise ValueError('Frozen minion name requires a minion carrier')
        if type(attachment) is Enchantment and attachment.control_return_player_id is not None and kind != CardType.MINION:
            raise ValueError('Frozen temporary control requires a minion carrier')
        if type(attachment) is Enchantment and attachment.control_return_expiry is not None:
            from .timed_keywords import validate_deadline
            validate_deadline(state, attachment.control_return_expiry)
        if (isinstance(attachment, AbilityInstance) and attachment.kind == 'deathrattle_repeat' and
                kind != CardType.MINION):
            raise ValueError('Frozen Deathrattle repeat source requires a minion carrier')
        if (isinstance(attachment, AbilityInstance) and attachment.kind == 'hero_power_repeat' and
                kind != CardType.MINION):
            raise ValueError('Frozen hero power repeat source requires a minion carrier')
        if (isinstance(attachment, AbilityInstance) and attachment.kind == 'end_turn_repeat' and
                kind != CardType.MINION):
            raise ValueError('Frozen end-turn repeat source requires a minion carrier')


def _histories(state, registry):
    from .owner_turns import validate_history as validate_owner_turn_history
    validate_owner_turn_history(state, registry)
    from .payment_projection import validate_cost_use_history
    validate_cost_use_history(state, registry)
    from .repeat_matching import validate_spell_cost_history
    validate_spell_cost_history(state, registry)
    from .play_history import validate_history
    validate_history(state, registry)
    from .summon_sources import validate_history as validate_resurrections
    from .spell_casts import validate_history as validate_casts
    validate_casts(state, registry)
    from .natural_turn_end import validate_history as validate_natural_turn_end_history
    validate_natural_turn_end_history(state, registry)
    from .controlled_turns import validate_history as validate_controlled_turn_history
    validate_controlled_turn_history(state, registry)
    from .hero_attack_history import validate_history as validate_hero_attacks
    validate_hero_attacks(state, registry)
    from .character_attacks import validate_history as validate_character_attacks
    validate_character_attacks(state, registry)
    from .draw_casts import validate_history as validate_draws
    validate_draws(state, registry)
    validate_resurrections(state, registry)
    from .spell_repeats import validate_history as validate_spell_repeats
    validate_spell_repeats(state, registry)
    from .spell_acceptance import validate_history as validate_spell_acceptance
    validate_spell_acceptance(state, registry)
    from .spell_modifiers import validate_receipts as validate_spell_receipts
    validate_spell_receipts(state, registry)
    from .choose_policies import validate_history as validate_choose_policies
    validate_choose_policies(state, registry)
    from .rewind_outcomes import validate_history as validate_rewind_outcomes
    validate_rewind_outcomes(state, registry)
    from .hand_history import validate_hand_history
    validate_hand_history(state, registry)
    from .card_discoveries import validate_history as validate_card_discovery_history
    validate_card_discovery_history(state, registry)
    from .temporary_cards import validate_lifetimes
    validate_lifetimes(state, registry)
    from .magnetic import validate_magnetic_history
    validate_magnetic_history(state, registry)
    from .summon_quantities import validate_history as validate_card_summon_history
    validate_card_summon_history(state,registry)
    from .pool_summons import validate_history as validate_pool_summon_history
    validate_pool_summon_history(state,registry)
    from .ordered_group_batches import validate_history as validate_ordered_group_history
    validate_ordered_group_history(state,registry)
    from .discovery_summons import validate_history as validate_discovery_summon_history
    validate_discovery_summon_history(state,registry)
    from .hand_choice_followups import validate_shape as validate_hand_followups
    validate_hand_followups(state)
    from .temporary_hands import validate_shape as validate_temporary_hands
    validate_temporary_hands(state,registry)
    from .future_hand_returns import validate_shape as validate_future_hands
    validate_future_hands(state,registry)
    from .overdraw_returns import validate_shape as validate_overdraw_returns
    validate_overdraw_returns(state,registry)
    from .quest_hand_rewards import validate_shape as validate_quest_hand_rewards
    validate_quest_hand_rewards(state,registry)
    from .minion_base_programs import validate_shape as validate_minion_base_programs
    validate_minion_base_programs(state,registry)
    from .passive_hero_powers import validate_state as validate_passive_hero_powers
    validate_passive_hero_powers(state,registry)
    from .hand_deadlines import validate_shape as validate_hand_deadlines
    validate_hand_deadlines(state,registry)
    from .live_hand_spells import validate_shape as validate_live_hand_spells
    validate_live_hand_spells(state,registry)
    from .recruit_summons import validate_history as validate_recruit_summon_history
    validate_recruit_summon_history(state,registry)
    from .rituals import validate_history as validate_ritual_history
    validate_ritual_history(state,registry)
    from .resurrection_summons import validate_history as validate_resurrection_summon_history
    validate_resurrection_summon_history(state,registry)
    from .colossal import validate_history as validate_colossal_history
    validate_colossal_history(state, registry)
    from .herald import validate_history as validate_herald_history
    validate_herald_history(state, registry)
    from .excavate import validate_history as validate_excavation_history
    validate_excavation_history(state, registry)
    from .imbue import validate_history as validate_imbue_history
    validate_imbue_history(state, registry)
    from .invoke import validate_state as validate_invoke_state
    validate_invoke_state(state, registry)
    from .jade import validate_state as validate_jade_state
    validate_jade_state(state, registry)
    from .permanent_minion_stats import validate_carrier as validate_permanent_carrier
    for entity in state.entities.values():validate_permanent_carrier(entity)
    from .cthun import validate_state as validate_cthun_state
    validate_cthun_state(state, registry)
    from .minion_families import validate_state as validate_minion_families
    validate_minion_families(state, registry)
    from .hero_powers import validate_history as validate_power_history
    validate_power_history(state, registry)
    from .battlecries import validate_history as validate_battlecry_history
    validate_battlecry_history(state, registry)
    from .combos import validate_history as validate_combo_history
    validate_combo_history(state, registry)
    from .battlecry_weapon_outputs import validate_history as validate_weapon_output_history
    validate_weapon_output_history(state, registry)
    from .deathrattles import validate_history as validate_deathrattle_history
    validate_deathrattle_history(state,registry)
    from .consumed_cards import validate_state as validate_consumed_cards
    validate_consumed_cards(state,registry)
    from .spell_auras import validate_state as validate_spell_auras
    validate_spell_auras(state, registry)
    from .end_turns import validate_history as validate_end_turn_history
    validate_end_turn_history(state, registry)
    from .temporary_hero_powers import validate_state as validate_temporary_powers
    validate_temporary_powers(state, registry)
    from .whole_card_replay_state import validate_history as validate_whole_card_replay_history
    validate_whole_card_replay_history(state, registry)
    from .battlecry_policy_uses import validate_history as validate_battlecry_policy_uses
    validate_battlecry_policy_uses(state, registry)


def _starships(state, registry):
    if type(state.starship_history) is not list:
        raise ValueError('Starship history must be a list')
    previous_turn, previous_action = 0, 0
    for index, record in enumerate(state.starship_history, 1):
        if type(record) is not StarshipLaunchRecord:
            raise ValueError('Starship history requires immutable launch records')
        record.__post_init__()
        if (record.id != index or record.entity_id not in state.entities or
                not previous_turn <= record.turn <= state.turn or
                not previous_action <= record.action <= state.action_number):
            raise ValueError('Invalid Starship launch history identity or chronology')
        if not registry.card(record.card_id).starship_for:
            raise ValueError('Launch history requires a Starship body')
        if any(registry.card(i).kind != CardType.MINION or registry.card(i).starship_for for i in record.components):
            raise ValueError('Launch history contains invalid components')
        previous_turn, previous_action = record.turn, record.action


def _board_and_turn_effects(state, registry):
    from .interactables import validate_state as validate_interactable_state
    validate_interactable_state(state, registry)
    from .game_boards import validate_state as validate_board_state
    validate_board_state(state, registry)
    from .location_rune_locks import validate_state as validate_location_rune_locks
    validate_location_rune_locks(state, registry)
    from .spell_mana_freeze import validate_state as validate_spell_mana_freeze
    validate_spell_mana_freeze(state, registry)
