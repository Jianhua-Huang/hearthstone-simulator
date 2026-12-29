"""Finite price consumers of original successful summon traits."""
from .model import CardType, PlayerSummonCountCostSpec, PlayerSummonCountCostFact, TreantSummonCountCostSpec
from .successful_summons import SuccessfulSummonRecord, _matching_rows, validate_state
from .tribes import tribe_state_for


DEATHRATTLE_PROFILE = 'cost.player-summoned-deathrattle-count-v1'
DRAGON_PROFILE = 'cost.player-summoned-dragon-count-v1'
TRIBES = {
    'cost.player-summoned-totem-count-v1': ('TOTEM',),
    'cost.player-summoned-beast-count-v1': ('BEAST',),
    DRAGON_PROFILE: ('dragon',),
}


def selected_rows(records, player_id, spec, qualifications=()):
    spec.__post_init__()
    if type(spec) is TreantSummonCountCostSpec:
        from .assemble_faces import PREFIX, recipe_from_id
        def original_header(card_id):
            return recipe_from_id(card_id).primary_card_id if card_id.startswith(PREFIX) else card_id
        return tuple(row for row in records if row.player_id==player_id and original_header(row.card_id) in spec.card_ids)
    if spec.profile_id == DEATHRATTLE_PROFILE:
        qualified={q.summon_id for q in qualifications}
        return tuple(row for row in records if row.player_id==player_id and (row.deathrattle_ids or row.id in qualified))
    return _matching_rows(records,player_id,TRIBES[spec.profile_id],'current',None)


def validate_definition(definition):
    spec = definition.player_summon_count_cost
    if spec is None:
        return
    if type(spec) not in (PlayerSummonCountCostSpec, TreantSummonCountCostSpec):
        raise ValueError('Expected PlayerSummonCountCostSpec')
    spec.__post_init__()
    kind = CardType.SPELL if type(spec) is TreantSummonCountCostSpec else CardType.MINION
    if definition.kind != kind or not definition.hand_playable or definition.starship_for:
        raise ValueError('Successful summon price belongs to its reviewed ordinary minion or Treant spell')
    if definition.intrinsic_costs or any(value is not None for value in (
            definition.board_minion_cost, definition.hand_count_cost, definition.hero_missing_health_cost,
            definition.player_spell_count_cost, definition.player_hero_power_count_cost,
            definition.player_spell_mana_cost, definition.minion_death_cost, definition.player_overload_cost,
            definition.player_played_class_cost, definition.hero_health_change_cost, definition.player_draw_count_cost,
            definition.player_weapon_attack_cost, definition.player_armor_cost)):
        raise ValueError('Multiple intrinsic formulas require a real reviewed source')


def validate_operand(fact):
    """Complete immutable original prefix; selection shares the original query."""
    if type(fact.records) is not tuple or any(type(r) is not SuccessfulSummonRecord for r in fact.records):
        raise ValueError('Summon price requires its complete immutable original prefix')
    if len(fact.records) + 1 != fact.next_successful_summon_id:
        raise ValueError('Summon price lost its complete occurrence cursor')
    last_turn = last_action = last_event = 0
    seen = set()
    for index, row in enumerate(fact.records, 1):
        row.__post_init__()
        allocation = row.minion
        identity = (row.entity_id, allocation.zone_epoch, allocation.entered_order)
        if (row.id != index or not last_turn <= row.turn <= fact.turn or
                not last_action <= row.action <= fact.action or row.event_sequence <= last_event or
                allocation.next_entity_id > fact.next_entity_id or allocation.next_order > fact.next_order or
                identity in seen):
            raise ValueError('Summon price changed its original physical allocation or chronology')
        seen.add(identity)
        last_turn, last_action, last_event = row.turn, row.action, row.event_sequence
    from .summon_deathrattle_qualifications import validate_operand as validate_qualifications
    validate_qualifications(fact.deathrattle_qualifications,fact.records,fact.action)
    selected = tuple(row.id for row in selected_rows(fact.records, fact.player_id, fact.spec, fact.deathrattle_qualifications))
    if (fact.selected_ids != selected or fact.quantity != len(selected) or
            fact.after != max(0, fact.before - len(selected))):
        raise ValueError('Summon price differs from its complete original successful tribe quantity')


def capture(state, registry, player_id, definition, base_cost):
    validate_definition(definition)
    if definition.player_summon_count_cost is None:
        return None
    validate_state(state, registry)
    records = tuple(state.successful_summon_history)
    qualifications=tuple(state.summon_deathrattle_qualifications)
    selected = tuple(row.id for row in selected_rows(records, player_id, definition.player_summon_count_cost, qualifications))
    fact = PlayerSummonCountCostFact(definition.player_summon_count_cost, player_id,
        state.turn, state.action_number, state.next_entity_id, state.next_order,
        state.next_successful_summon_id, records, selected, len(selected),
        base_cost, max(0, base_cost - len(selected)),qualifications)
    validate_fact(registry, definition, fact)
    return fact


def validate_fact(registry, definition, fact):
    validate_definition(definition)
    if definition.player_summon_count_cost is None:
        if fact is not None:
            raise ValueError('A minion without summon pricing invented an occurrence stage')
        return
    if type(fact) is not PlayerSummonCountCostFact:
        raise ValueError('Summon price lost its complete original success prefix')
    fact.__post_init__()
    if fact.spec != definition.player_summon_count_cost:
        raise ValueError('Summon price changed its pinned finite declaration')
    for row in fact.records:
        if (registry.card(row.card_id).kind != CardType.MINION or
                tribe_state_for(registry, row.card_id, basis='printed') != row.printed_tribes):
            raise ValueError('Summon price changed an original pinned minion or printed tribe set')


def validate_prefix(fact, state, registry):
    fact.__post_init__()
    validate_state(state, registry)
    if (fact.turn > state.turn or fact.action > state.action_number or
            fact.next_entity_id > state.next_entity_id or fact.next_order > state.next_order or
            fact.next_successful_summon_id > state.next_successful_summon_id or
            fact.records != tuple(state.successful_summon_history[:len(fact.records)]) or
            fact.deathrattle_qualifications != tuple(state.summon_deathrattle_qualifications[:len(fact.deathrattle_qualifications)])):
        raise ValueError('Summon price rewrote its complete original success prefix')
