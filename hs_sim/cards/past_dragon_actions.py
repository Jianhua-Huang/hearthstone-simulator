"""Historical Dragon actions that depend on an accepted attack, discovery or turn."""
from dataclasses import replace

from hs_sim.engine.board_presence import resolve_board_presence
from hs_sim.engine.card_discoveries import discovered_cards
from hs_sim.engine.character_attacks import record as attack_record
from hs_sim.engine.deck_conditions import DeckCondition, matches_deck_condition
from hs_sim.engine.effects import Damage, DamageBatch, ForceAttack, InvokeBehavior
from hs_sim.engine.errors import ResolutionError
from hs_sim.engine.future_minions import SendOtherMinionsFuture
from hs_sim.engine.generated_heroes import InstallGeneratedHeroCard
from hs_sim.engine.generated_placement import InstallGeneratedPlacement
from hs_sim.engine.model import CardDefinition, CardType, CostSpec, PassiveBoardObjectSpec, TriggerSpec, Zone
from hs_sim.engine.named_summon_followups import original_named_reference
from hs_sim.engine.passive_objects import InstallPassiveObject
from hs_sim.engine.pools import DiscoverFromPool
from hs_sim.engine.sacrifice import MinionReference
from hs_sim.engine.spell_casts import CastSpell
from hs_sim.engine.summon_quantities import SummonByCard, SummonCause, SummonEntryMaterial
from hs_sim.engine.whole_card_history import WholeCardHistoryQuery, capture_history_frontier
from .metadata import metadata_from_record
from .native_followup_cards import minions
from .past_dragon_source import ABILITY, DRAGON, MINIONS, PREFIX
from .past_minion_effects import install, summon


NEST = 'WW_824t'
DISCOVER = replace(DRAGON, class_mode='current')


def murozond(registry, c):
    other = 3 - c.player_id
    last = next((turn for turn in reversed(c.state.owner_turn_history) if turn.player_id == other and turn.closed), None)
    if last is None:
        return ()
    query = WholeCardHistoryQuery(other, len(c.state.play_history) + 1, owner_turn_id=last.id)
    frontier = capture_history_frontier(c.state, registry, query)
    work = []
    # Reverse the frozen submissions. Physical faces are installed without a
    # hand play or Battlecry; spells take their normal automatic target route.
    for identity in reversed(frontier.candidate_ids):
        face = frontier.rows[identity - 1].occurrence.face
        if face.kind == CardType.SPELL:
            work.append(CastSpell(c.player_id, face.card_id, c.source_id))
        elif face.kind == CardType.MINION:
            work.extend(summon(c, face.card_id))
        elif face.kind == CardType.HERO:
            work.append(InstallGeneratedHeroCard(c.player_id, face.card_id, c.source_id))
        elif face.kind in (CardType.WEAPON, CardType.LOCATION):
            work.append(InstallGeneratedPlacement(c.player_id, face.card_id, c.source_id))
        else:
            raise ResolutionError('Unsupported Murozond history entry')
    return tuple(work)


def before_attack(c):
    if c.event.source_id != c.source_id:
        return ()
    attack = attack_record(c.state, dict(c.event.data)['window_id'])
    if (attack.declaration.source_id, attack.declaration_event_cursor + 1) != (c.source_id, c.event.sequence):
        raise ResolutionError('Thorignir lost the original attack')
    material = SummonEntryMaterial('TTN_727t', on_summon=PREFIX + 'whelp_attack')
    return (SummonByCard(c.player_id, (material,), SummonCause.capture(c)),) * 2


def whelp_attack(c):
    attacker = original_named_reference(c)
    window = next((w for w in reversed(c.state.action_windows)
                   if w.kind == 'attack' and w.source_id == c.source_id and w.player_id == c.player_id), None)
    if window is None or window.countered:
        return ()
    defender = window.attack_target_presence
    if defender is not None:
        target = resolve_board_presence(c.state, defender)
    else:
        target = c.state.entities.get(window.target_id)
        if target is not None and target.zone != Zone.HERO:
            return ()
    if target is None or not target.active or target.health <= 0 or target.doomed or target.controller == c.player_id:
        return ()
    return (ForceAttack(attacker, defender or target.id),)


def bind_dragon_actions(registry, rows):
    def nest(c):
        if not matches_deck_condition(c.state, registry, c.player_id, DeckCondition('starting')):
            return ()
        return (InstallPassiveObject(c.player_id, NEST, MinionReference.capture(c.source)),)

    def hatch(c):
        if c.event.player_id != c.player_id:
            return ()
        return (DiscoverFromPool(c.player_id, MINIONS, DISCOVER, source_id=c.source_id, cost=CostSpec(delta=-4)),)

    def thief(c):
        if not matches_deck_condition(c.state, registry, c.player_id, DeckCondition('current')):
            return ()
        return (DiscoverFromPool(c.player_id, MINIONS, DISCOVER, source_id=c.source_id),
                InvokeBehavior(PREFIX + 'thief_damage', c.source_id, c.player_id))

    def thief_damage(c):
        row = next((r for r in reversed(discovered_cards(c.state, c.player_id, turn=c.state.turn))
                    if r.result.choice.source_id == c.source_id), None)
        if row is None:
            return ()
        amount = registry.card(row.result.selected[0].card_id).cost
        hits = tuple(Damage(e, amount, c.source_id, ABILITY) for p in (c.player_id, 3-c.player_id)
                     for e in minions(c, registry, p) if e != c.source_id)
        return (DamageBatch(hits),) if hits else ()

    for cid, body in (('WW_824', nest), ('WON_066', thief), ('DRG_090', lambda c: murozond(registry, c)),
                      ('RLK_919', lambda c: (SendOtherMinionsFuture(c.player_id, c.source_id),))):
        registry.register_behavior(PREFIX + cid, body)
        install(registry, rows[cid], battlecry=PREFIX + cid)
    registry.register_behavior(PREFIX + 'thief_damage', thief_damage)
    registry.register_behavior(PREFIX + NEST, hatch)
    row = rows[NEST]
    registry.register_card(CardDefinition(NEST, row['name'], CardType.MINION, cost=row['cost'], health=1,
        metadata=metadata_from_record(row), corpse_value=0, interactable=PassiveBoardObjectSpec(PREFIX + NEST, 'WW_824', None),
        triggers=(TriggerSpec('turn_started', PREFIX + NEST),)))
    registry.register_behavior(PREFIX + 'TTN_727', before_attack)
    registry.register_behavior(PREFIX + 'whelp_attack', whelp_attack)
    install(registry, rows['TTN_727t'])
    install(registry, rows['TTN_727'], triggers=(TriggerSpec('attack_declared', PREFIX + 'TTN_727'),))
