"""Pure queries over original settled damage; no second damage executor."""
from . import health_history
from .model import CardType, HealthFlow


def validate_record(record):
    return health_history.validate_record(record, HealthFlow.DAMAGE)


def checked_packets(state, registry=None):
    return health_history.checked_rows(state, HealthFlow.DAMAGE, registry)


def validate_state(state, registry=None):
    checked_packets(state, registry)


def check_price_packet(fact, index, record, result, previous, label):
    """A quoted prefix cannot include a later action, packet or allocation."""
    last_turn, last_action, last_packet = previous
    packet = (result.batch_id, result.packet_index)
    if (record.id != index or not last_turn <= result.turn <= fact.turn or
            not last_action <= record.action <= fact.action or packet <= last_packet):
        raise ValueError(label + ' changed its original packet chronology')
    ids = (result.target_id, result.original_target_id, *result.redirect_path,
           result.source_id, result.weapon_id)
    orders = (result.target_entered_order, result.source_entered_order, result.weapon_entered_order)
    if (any(i is not None and i >= fact.next_entity_id for i in ids) or
            any(order is not None and order >= fact.next_order for order in orders)):
        raise ValueError(label + ' borrowed a future physical allocation')
    return result.turn, record.action, packet


def damage_records(state, *, source_player=None, target_player=None, target_kind=None,
                   turn=None, before_id=None, target_own_turn=False):
    """Complete original occurrences, including zero/prevented/converted packets."""
    return health_history.select_records(state, HealthFlow.DAMAGE, source_player=source_player,
        target_player=target_player, target_kind=target_kind, turn=turn, before_id=before_id,
        target_own_turn=target_own_turn)


def hero_damage_taken(state, player_id, *, own_turn_only=False, turn=None):
    """Actual received damage, including armor, using original target ownership."""
    if type(player_id) is not int or player_id not in (1, 2):
        raise ValueError('Hero damage query requires an actual target player')
    rows = health_history.selected_rows(state, HealthFlow.DAMAGE, target_player=player_id,
        target_kind=CardType.HERO, turn=turn, target_own_turn=own_turn_only)
    return sum(result.damage_dealt for _, result in rows)


def _source_card_damage(state, registry, player_id, kind, *, turn=None, before_id=None):
    if type(player_id) is not int or player_id not in (1, 2):
        raise ValueError('Card damage query requires an actual source player')
    rows = health_history.selected_rows(state, HealthFlow.DAMAGE, registry=registry,
        source_player=player_id, turn=turn, before_id=before_id)
    return sum(result.damage_dealt for _, result in rows
        if result.source_card_id is not None and registry.card(result.source_card_id).kind is kind)


def hero_power_damage(state, registry, player_id, *, turn=None):
    """Actual units from captured HERO_POWER sources, regardless of current slot.

This finite direct-source policy does not invent credit for indirect cast or
summoned sources. Unknown positive attribution raises explicitly.
"""
    return _source_card_damage(state, registry, player_id, CardType.HERO_POWER, turn=turn)


def spell_damage_dealt(state, registry, player_id, *, turn=None, before_id=None):
    """Actual units attributed to the original SPELL face and controller.

Damage kind, number of casts and current source face cannot replace these
captured operands. Includes all targets and final converted damage; summoned
minions remain their own sources. The exclusive prefix supports original-window
consumers without an extra counter or damage executor.
"""
    return _source_card_damage(state, registry, player_id, CardType.SPELL,
                               turn=turn, before_id=before_id)


def rows_from_dict(value):
    health_history.rows_from_dict(value, HealthFlow.DAMAGE)


def record_from_dict(value):
    return health_history.record_from_dict(value, HealthFlow.DAMAGE)
