"""Shared minion types, distinct physical cards and native combat triggers."""
from dataclasses import replace
from itertools import combinations

from hs_sim.engine.bonus_effects import GrantRandomBonusEffects
from hs_sim.engine.copy_materials import CapturedCardCopyMaterial
from hs_sim.engine.effects import ChoiceOption, Damage, DamageBatch, Heal
from hs_sim.engine.health_outcomes import is_honorable_kill, is_overkill
from hs_sim.engine.minion_type_history import CONSTRUCTED_TYPES, match_minion_type_plays, played_minion_type_facts
from hs_sim.engine.model import (BoardMinionCostSpec, BoardPresenceReference, CardType, EndTurnSpec, HandActionSpec,
                                 LimitedTriggerSpec, TriggerSpec)
from hs_sim.engine.player_target_inputs import PlayerTargetRuleSpec
from hs_sim.engine.pools import DiscoverFromPool, GenerateFromPool, PoolQuery
from hs_sim.engine.random_effect_choices import ChooseRandomEffects
from hs_sim.engine.registry import UnsupportedDefinitionError
from hs_sim.engine.sacrifice import DestroyCapturedMinion, MinionReference
from hs_sim.engine.summon_quantities import SummonCause
from hs_sim.engine.tribes import has_any_tribe, tribe_state
from hs_sim.engine.zones import CopyCard
from .attack_followup_cards import living_source
from .native_followup_cards import characters
from .past_dragon_source import ABILITY, BLACKWING, ENEMY, MINIONS, PREFIX
from .past_minion_effects import install


def band(c):
    if not living_source(c):
        return ()
    previous = played_minion_type_facts(c.state, c.player_id)
    count = len(match_minion_type_plays(previous, CONSTRUCTED_TYPES))
    return (GrantRandomBonusEffects(c.source_id, count, c.source_id,
                                   presence=BoardPresenceReference.capture(c.state, c.source_id)),)


def copy_pair(c):
    # One weight per physical pair. Freeze the chosen materials before the
    # first hand entry, even if a reaction subsequently changes the other card.
    cards = tuple(CapturedCardCopyMaterial.capture(c.state, c.state.entities[eid])
                  for eid in c.state.players[3-c.player_id].hand)
    if not cards:
        return ()
    pairs = combinations(cards, min(len(cards), 2))
    options = tuple(ChoiceOption(str(i), 'Cards', tuple(
        CopyCard(card, c.player_id, source_id=c.source_id) for card in pair)) for i, pair in enumerate(pairs))
    return (ChooseRandomEffects(c.player_id, c.source_id, options),)


def destroy(c):
    if c.target_id is None:
        return ()
    return (DestroyCapturedMinion(MinionReference.capture(c.state.entities[c.target_id]), c.source_id),)


def bind_dragon_types(registry, rows):
    def matching(c):
        if c.target_id is None:
            return ()
        tribes = tribe_state(registry, c.state.entities[c.target_id])
        if tribes is None:
            raise UnsupportedDefinitionError('Unknown Amalgam target tribes')
        types = tuple(t for t in CONSTRUCTED_TYPES if tribes.matches_any((t,)))
        if not types:
            return ()
        query = PoolQuery(kinds=(CardType.MINION,), collectible=True, class_mode='current', tribes_any=types)
        return (DiscoverFromPool(c.player_id, MINIONS, query, source_id=c.source_id),)

    def book(c):
        if c.target_id is None or c.state.entities[c.target_id].attack > 3:
            return ()
        if not any(has_any_tribe(registry, c.state.entities[i], ('dragon',))
                   for i in c.state.players[c.player_id].hand if i != c.source_id and
                   c.state.entities[i].kind == CardType.MINION):
            return ()
        return destroy(c)

    def burn(c):
        return (DamageBatch(tuple(Damage(i, 2, c.source_id, ABILITY)
                                  for i in characters(c, registry, 3-c.player_id))),)

    def heal(c):
        if not is_honorable_kill(c.event, c.source_id):
            return ()
        return (Heal(c.state.players[c.player_id].hero_id, 4, c.source_id),)

    def one_drop(c):
        query = PoolQuery(kinds=(CardType.MINION,), collectible=True, min_cost=1, max_cost=1)
        return (GenerateFromPool(c.player_id, MINIONS, query, source_id=c.source_id, destination='board',
                                 cause=SummonCause.capture(c)),)

    def kill(c):
        if is_honorable_kill(c.event, c.source_id) or is_overkill(c.event, c.source_id):
            return one_drop(c)
        return ()

    def finale(c):
        return destroy(c) if c.play is not None and c.play.finale else ()

    held_dragon = registry.target_rule(BLACKWING + 'held_dragon')
    registry.register_player_target_rule(PlayerTargetRuleSpec(PREFIX + 'book', 'held-dragon-attack-v1'),
                                         lambda c: c.target['attack'] <= 3 and held_dragon(c))
    registry.register_player_target_rule(PlayerTargetRuleSpec(PREFIX + 'typed', 'friendly-type-v1'),
                                         lambda c: bool(c.target.get('tribes')))
    for key, body in (
        ('KAR_033', book), ('ETC_409', band), ('MAW_022', copy_pair), ('ETC_099', finale),
        ('TSC_069', matching), ('burn', burn), ('heal', heal), ('one_drop', one_drop), ('kill', kill),
        ('inspire', lambda c: one_drop(c) if c.event.player_id == c.player_id else ()),
    ):
        registry.register_behavior(PREFIX + key, body)
    install(registry, rows['KAR_033'], battlecry=PREFIX + 'KAR_033', targeting=ENEMY, target_rule=PREFIX + 'book')
    install(registry, rows['TSC_069'], battlecry=PREFIX + 'TSC_069', targeting=replace(ENEMY, relation='friendly'),
            target_rule=PREFIX + 'typed')
    install(registry, rows['ETC_409'], battlecry=PREFIX + 'ETC_409')
    install(registry, rows['MAW_022'], deathrattle=PREFIX + 'MAW_022')
    install(registry, rows['DMF_528'], board_minion_cost=BoardMinionCostSpec(
        profile_id='cost.board-friendly-distinct-types-v1'))
    install(registry, rows['ETC_099'], on_play=PREFIX + 'ETC_099', targeting=ENEMY,
            target_condition='finale', hand_actions=(HandActionSpec('trade', 'trade', 1),))
    install(registry, rows['AV_340'], triggers=(TriggerSpec('turn_ended', PREFIX + 'burn', EndTurnSpec()),
                                               TriggerSpec('health_resolved', PREFIX + 'heal')))
    install(registry, rows['WON_143'], triggers=(TriggerSpec('hero_power_used', PREFIX + 'inspire'),
                                                TriggerSpec('health_resolved', PREFIX + 'kill')),
            limited_triggers=(LimitedTriggerSpec.spellburst(PREFIX + 'one_drop'),
                              LimitedTriggerSpec.frenzy(PREFIX + 'one_drop')))
