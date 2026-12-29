"""Held growth, draw rewards, summon timing and played-Dragon history."""
from hs_sim.engine.effects import AddToHand
from hs_sim.engine.errors import ResolutionError
from hs_sim.engine.hand_progress import progress_ability
from hs_sim.engine.minion_type_history import played_minion_type_facts
from hs_sim.engine.model import (CardDefinition, CardType, HandProgressSpec, Keyword, PlayerEffectSpec,
                                 TriggerSpec)
from hs_sim.engine.player_effects import AddPlayerEffect
from hs_sim.engine.pools import GenerateFromPool, PoolCard, PoolQuery
from hs_sim.engine.sacrifice import GrantCapturedKeyword, MinionReference
from hs_sim.engine.summon_quantities import SummonCause
from hs_sim.engine.turn_scheduling import QueueTurns
from .metadata import metadata_from_record
from .past_dragon_source import DRAGON, MINIONS, PREFIX
from .past_minion_effects import install
from .recruit_cards import PREFIX as DRAW_PREFIX


CHEESE = 'VAC_955t'
TIMEWARDEN = PREFIX + 'RLK_527.active'
ZARIMI = PREFIX + 'TOY_385.used'


def summon_upgraded(c, base, count):
    entry = progress_ability(c.source)
    upgrades = entry.progress_completions if entry is not None else 0
    cost = min(10, base + upgrades)
    query = PoolQuery(kinds=(CardType.MINION,), min_cost=cost, max_cost=cost, collectible=True)
    return (GenerateFromPool(c.player_id, MINIONS, query, count=count, destination='board',
                             source_id=c.source_id, cause=SummonCause.capture(c)),)


def timewarden(c):
    if c.event.player_id != c.player_id:
        return ()
    row = next((r for r in reversed(c.state.successful_summon_history) if r.event_sequence == c.event.sequence), None)
    if row is None or (row.entity_id, row.player_id) != (c.event.target_id, c.event.player_id):
        raise ResolutionError('Timewarden lost the original summon')
    if row.tribes is None:
        raise ResolutionError('Timewarden requires known tribes for this summon')
    if not row.tribes.matches_any(('dragon',)):
        return ()
    ref = MinionReference(row.entity_id, row.player_id, row.card_id, row.minion.zone_epoch, row.minion.entered_order)
    return tuple(GrantCapturedKeyword(ref, k, c.source_id) for k in (Keyword.TAUNT, Keyword.DIVINE_SHIELD))


def dragons_played(c):
    return sum(tribes.matches_any(('dragon',)) for _, tribes in played_minion_type_facts(c.state, c.player_id))


def extra_turn(c):
    if any(e.spec_id == ZARIMI for e in c.state.players[c.player_id].player_effects):
        return ()
    if dragons_played(c) < 8:
        return ()
    return (AddPlayerEffect(c.player_id, ZARIMI, c.source_id), QueueTurns((c.player_id,), c.source_id))


def bind_dragon_progress(registry, rows):
    registry.register_behavior(PREFIX + 'counted', lambda c: ())
    registry.register_trigger_condition(PREFIX + 'owner', lambda c: c.event.player_id == c.player_id)
    registry.register_behavior(PREFIX + 'VAC_955', lambda c: (AddToHand(c.player_id, CHEESE, c.source_id),))
    registry.register_behavior(PREFIX + CHEESE, lambda c: summon_upgraded(c, 1, 3))
    registry.register_behavior(PREFIX + 'BT_481', lambda c: summon_upgraded(c, 0, 2))
    registry.register_behavior(PREFIX + 'TTN_715', lambda c: (
        GenerateFromPool(c.player_id, MINIONS, DRAGON, source_id=c.source_id),))
    install(registry, rows['VAC_955'], battlecry=PREFIX + 'VAC_955')
    row = rows[CHEESE]
    cheese = CardDefinition(CHEESE, row['name'], CardType.SPELL, cost=row['cost'], on_play=PREFIX + CHEESE,
                            metadata=metadata_from_record(row), hand_progress=HandProgressSpec(
                                'event', event='turn_started', condition_id=PREFIX + 'owner',
                                on_complete=PREFIX + 'counted', repeat=True))
    registry.register_card(cheese)
    registry.register_pool_card(PoolCard.from_definition(cheese))
    install(registry, rows['BT_481'], battlecry=PREFIX + 'BT_481', hand_progress=HandProgressSpec(
        'event', event='minion_died', condition_id=PREFIX + 'owner', on_complete=PREFIX + 'counted', repeat=True))
    install(registry, rows['TTN_715'], hand_progress=HandProgressSpec(
        'event', event='card_drawn', condition_id=DRAW_PREFIX + 'physical_draw',
        on_complete=PREFIX + 'TTN_715', repeat=True))

    registry.register_player_effect(PlayerEffectSpec(TIMEWARDEN, 'RLK_527', kind='objective', duration=2,
        tick_event='turn_ended', next_turn_end=True, triggers=(TriggerSpec('minion_summoned', TIMEWARDEN),)))
    registry.register_behavior(TIMEWARDEN, timewarden)
    registry.register_behavior(PREFIX + 'RLK_527', lambda c: (AddPlayerEffect(c.player_id, TIMEWARDEN, c.source_id),))
    install(registry, rows['RLK_527'], battlecry=PREFIX + 'RLK_527')
    registry.register_player_effect(PlayerEffectSpec(ZARIMI, 'TOY_385'))
    registry.register_behavior(PREFIX + 'TOY_385', extra_turn)
    install(registry, rows['TOY_385'], battlecry=PREFIX + 'TOY_385')
