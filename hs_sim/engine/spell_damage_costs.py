"""Current-turn actual spell damage prices over the original settled ledger."""
from .damage_history import checked_packets, check_price_packet, validate_state
from .model import (CardType, DamageKind, PlayerSpellDamageCostSpec,
                    PlayerSpellDamageCostRow, PlayerSpellDamageCostFact)


def validate_definition(definition):
    spec = definition.player_spell_damage_cost
    if spec is None:
        return
    if type(spec) is not PlayerSpellDamageCostSpec:
        raise ValueError('Expected PlayerSpellDamageCostSpec')
    spec.__post_init__()
    if definition.kind is not CardType.SPELL or not definition.hand_playable or definition.starship_for:
        raise ValueError('Current-turn spell damage pricing requires an ordinary physical Spell')
    if definition.intrinsic_costs or any(value is not None for value in (
            definition.board_minion_cost, definition.hand_count_cost, definition.hero_missing_health_cost,
            definition.player_spell_count_cost, definition.player_hero_power_count_cost,
            definition.player_spell_mana_cost, definition.minion_death_cost, definition.player_overload_cost,
            definition.player_played_class_cost, definition.hero_health_change_cost, definition.player_draw_count_cost,
            definition.player_weapon_attack_cost, definition.player_armor_cost, definition.player_summon_count_cost,
            definition.player_elemental_streak_cost, definition.player_corpse_spend_cost,
            definition.hero_damage_taken_cost)):
        raise ValueError('Multiple intrinsic formulas require a real reviewed source')


def source_kind(result, registry):
    cid = result.source_card_id
    return None if cid is None else registry.card(cid).kind


def contribution(result, kind, player_id, turn):
    if result.turn != turn:
        return 0
    if (result.source_controller is None and result.damage_dealt > 0 and
            result.damage_kind != DamageKind.FATIGUE.value):
        from .registry import UnsupportedDefinitionError
        raise UnsupportedDefinitionError('Actual spell damage price has unknown original source controller')
    if result.source_controller == player_id and kind is CardType.SPELL:
        return result.damage_dealt
    return 0


def validate_operand(fact):
    if type(fact.rows) is not tuple or fact.next_damage_id != len(fact.rows) + 1:
        raise ValueError('Spell damage price lost its complete original packet prefix')
    previous = (0, 0, (0, 0))
    quantity = 0
    for index, row in enumerate(fact.rows, 1):
        if type(row) is not PlayerSpellDamageCostRow:
            raise ValueError('Spell damage price requires typed original rows')
        result = row._checked_result()
        previous = check_price_packet(fact, index, row.record, result, previous, 'Spell damage price')
        quantity += contribution(result, row.source_kind, fact.player_id, fact.turn)
    if fact.quantity != quantity or fact.after != max(0, fact.before - quantity):
        raise ValueError('Spell damage price differs from actual original current-turn units')


def capture(state, registry, player_id, definition, base_cost):
    validate_definition(definition)
    if definition.player_spell_damage_cost is None:
        return None
    # Bind original faces once. The fact validates its own frozen prefix.
    packets = checked_packets(state, registry)
    rows = []
    quantity = 0
    for record, result in packets:
        kind = source_kind(result, registry)
        rows.append(PlayerSpellDamageCostRow(record, kind))
        quantity += contribution(result, kind, player_id, state.turn)
    return PlayerSpellDamageCostFact(definition.player_spell_damage_cost, player_id, state.turn,
        state.action_number, state.next_entity_id, state.next_order, state.next_damage_id,
        tuple(rows), quantity, base_cost, max(0, base_cost - quantity))


def validate_fact(registry, definition, fact):
    validate_definition(definition)
    if definition.player_spell_damage_cost is None:
        if fact is not None:
            raise ValueError('A card without spell damage pricing invented a packet operand')
        return
    if type(fact) is not PlayerSpellDamageCostFact:
        raise ValueError('Spell damage price lost its complete original packet prefix')
    fact.__post_init__()
    if fact.spec != definition.player_spell_damage_cost:
        raise ValueError('Spell damage price changed its finite declaration')
    for row in fact.rows:
        result = row.record.health_result
        if registry.card(result.target_card_id).kind.value != result.target_kind:
            raise ValueError('Spell damage price changed an original target kind')
        if row.source_kind is not source_kind(result, registry):
            raise ValueError('Spell damage price rewrote an original source kind')


def validate_prefix(fact, state, registry):
    fact.__post_init__()
    validate_state(state, registry)
    if (fact.turn > state.turn or fact.action > state.action_number or
            fact.next_entity_id > state.next_entity_id or fact.next_order > state.next_order or
            fact.next_damage_id > state.next_damage_id or
            tuple(row.record for row in fact.rows) != tuple(state.damage_history[:len(fact.rows)]) or
            any(row.action < fact.action for row in state.damage_history[len(fact.rows):])):
        raise ValueError('Spell damage price rewrote its complete original packet prefix')
