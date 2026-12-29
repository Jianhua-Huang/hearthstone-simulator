"""Historical dragon cards driven by the existing combat, draw and hand records."""
from dataclasses import replace

from hs_sim.engine.bonus_effects import GrantRandomBonusEffects
from hs_sim.engine.effects import AddToHand, ChoiceOption, Damage, DamageBatch
from hs_sim.engine.hand_upgrades import BuffStoredCard
from hs_sim.engine.health_swaps import SwapCapturedMinionStats
from hs_sim.engine.invoke import invoke_count
from hs_sim.engine.model import (BoardPresenceReference, CardType, CostSpec, EndTurnSpec, HealthFlow,
                                 Keyword, LimitedTriggerSpec, PlayerSummonCountCostSpec, SpellSchool, TriggerSpec, Zone)
from hs_sim.engine.player_summon_count_costs import DRAGON_PROFILE
from hs_sim.engine.pools import GenerateFromPool, PoolQuery
from hs_sim.engine.random_effect_choices import ChooseRandomEffects
from hs_sim.engine.sacrifice import GrantCapturedKeyword, MinionReference
from hs_sim.engine.spell_casts import cast_record
from hs_sim.engine.starting_hands import starting_hand
from hs_sim.engine.tribes import has_any_tribe
from hs_sim.engine.zones import CardReference, ChooseFromZone, ModifyStoredCost
from .attack_followup_cards import living_source
from .native_followup_cards import minions
from .past_dragon_source import ABILITY, ENEMY, PREFIX
from .past_minion_effects import copy_self, grow, install, summon
from .past_live_provider_pools import survived


def hand(c):
    return (c.state.entities[i] for i in c.state.players[c.player_id].hand if i != c.source_id)


def double_attack(c):
    return grow(c, c.source.attack)


def on_spell(c):
    cast = cast_record(c.state, dict(c.event.data)['cast_id'])
    if cast.player_id == c.player_id and cast.target_id == c.source_id:
        return grow(c, 1, 1)
    return ()


def healed(c):
    h = c.health_result
    if (h is not None and h.flow == HealthFlow.HEALING.value and h.target_controller == c.player_id
            and h.target_kind == CardType.MINION.value and h.healed > 0):
        return summon(c, 'GIL_190t')
    return ()


def after_damage(c):
    if not survived(c):
        return ()
    ref = BoardPresenceReference.capture(c.state, c.source_id)
    return (GrantRandomBonusEffects(c.source_id, source_id=c.source_id, presence=ref),)


def exchange(c):
    if c.target_id is None or not living_source(c):
        return ()
    return (SwapCapturedMinionStats(MinionReference.capture(c.source),
                                    MinionReference.capture(c.state.entities[c.target_id]), c.source_id),)


def own_attack(c):
    if c.target_id is None:
        return ()
    target = c.state.entities[c.target_id]
    return (Damage(target.id, max(0, target.attack), c.source_id, ABILITY),)


def weapon_discount(c):
    options = tuple(ChoiceOption(str(e.id), 'Weapon', (
        ModifyStoredCost(CardReference.capture(e), CostSpec(delta=-2), c.source_id),))
                    for e in hand(c) if e.kind == CardType.WEAPON)
    return (ChooseRandomEffects(c.player_id, c.source_id, options),) if options else ()


def starting_card(c):
    cards = starting_hand(c.state, c.player_id)
    options = tuple(ChoiceOption(str(i), 'Starting card', (AddToHand(c.player_id, card.card_id, c.source_id),))
                    for i, card in enumerate(cards))
    return (ChooseRandomEffects(c.player_id, c.source_id, options),) if options else ()


def reduce_hand(c):
    if invoke_count(c.state, c.player_id) < 2:
        return ()
    return tuple(ModifyStoredCost(CardReference.capture(e), CostSpec(delta=-1), c.source_id) for e in hand(c))


def bind_dragon_triggers(registry, rows):
    install(registry, rows['GIL_190t'])
    install(registry, rows['VAC_511t'])
    install(registry, rows['WW_825'], player_summon_count_cost=PlayerSummonCountCostSpec(DRAGON_PROFILE))
    registry.register_behavior(PREFIX + 'VAC_511', lambda c: summon(c, 'VAC_511t'))
    install(registry, rows['VAC_511'], dormant_turns=2,
            dormant_triggers=(TriggerSpec('turn_ended', PREFIX + 'VAC_511', EndTurnSpec()),))

    for cid, event, body in (
        ('BRM_020', 'spell_cast_started', on_spell),
        ('GIL_190', 'health_resolved', healed),
        ('GDB_321', 'health_resolved', after_damage),
        ('OG_271', 'turn_started', lambda c: double_attack(c) if c.event.player_id == c.player_id else ()),
    ):
        registry.register_behavior(PREFIX + cid, body)
        install(registry, rows[cid], triggers=(TriggerSpec(event, PREFIX + cid),))

    def spells(c):
        query = PoolQuery(kinds=(CardType.SPELL,), collectible=True, class_mode='current', include_neutral=False)
        return (GenerateFromPool(c.player_id, 'constructed.cards', query, count=2, source_id=c.source_id),)

    for cid, body in (('GDB_860', double_attack), ('SCH_232', lambda c: grow(c, 1, keyword=Keyword.TAUNT)),
                      ('SCH_230', spells)):
        registry.register_behavior(PREFIX + cid, body)
        install(registry, rows[cid], limited_triggers=(LimitedTriggerSpec.spellburst(PREFIX + cid),))

    def emissary(c):
        return tuple(BuffStoredCard(CardReference.capture(e), 1, 1, c.source_id, cost=CostSpec(delta=-1))
                     for e in hand(c) if e.kind == CardType.MINION and has_any_tribe(registry, e, ('dragon',)))

    def scales(c):
        return tuple(GrantCapturedKeyword(MinionReference.capture(e), Keyword.DIVINE_SHIELD, c.source_id)
                     for i in minions(c, registry, c.player_id) for e in (c.state.entities[i],)
                     if has_any_tribe(registry, e, ('murloc',)))

    def drakonid(c):
        if not any(e.kind == CardType.MINION and has_any_tribe(registry, e, ('dragon',)) for e in hand(c)):
            return ()
        return (ChooseFromZone(c.player_id, 3-c.player_id, Zone.DECK, operation='copy_current',
                               source_id=c.source_id, discovery=True),)

    def netherdrake(c):
        schools = {registry.card(e.card_id).spell_school for e in hand(c) if e.kind == CardType.SPELL}
        if not {SpellSchool.HOLY, SpellSchool.SHADOW} <= schools:
            return ()
        hits = tuple(Damage(eid, 3, c.source_id, ABILITY) for p in (c.player_id, 3-c.player_id)
                     for eid in minions(c, registry, p) if eid != c.source_id)
        return (DamageBatch(hits),) if hits else ()

    for cid, body in (
        ('CFM_605', drakonid), ('LOOT_118', weapon_discount), ('ONY_026', netherdrake),
        ('DRG_019', lambda c: copy_self(c, 2) if invoke_count(c.state, c.player_id) >= 2 else ()),
        ('DRG_300', reduce_hand), ('WON_140', emissary), ('YOD_043', scales),
        ('TOY_896', exchange), ('YOD_014', own_attack), ('TTN_718', starting_card),
    ):
        registry.register_behavior(PREFIX + cid, body)
        target = replace(ENEMY, relation='any') if cid in ('TOY_896', 'YOD_014') else None
        install(registry, rows[cid], battlecry=PREFIX + cid, targeting=target)
