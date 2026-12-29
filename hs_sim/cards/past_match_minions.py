"""Past minions reached by the standard host's random generation."""
import json
from pathlib import Path

from hs_sim.engine.character_attacks import completed_attack
from hs_sim.engine.effects import (AddToHand, ChangeManaCrystals, Damage, DamageBatch, GainArmor,
                                   GrantAura, ModifyWeapon, RandomDamage, UnlockOverload)
from hs_sim.engine.equipment import equipped_weapon
from hs_sim.engine.errors import ResolutionError
from hs_sim.engine.limited_triggers import GrantLimitedTrigger
from hs_sim.engine.model import (
    BoardPresenceReference, CardDefinition, CardType, CostSpec, EquippedWeaponReference, HandProgressSpec,
    DamageKind, HealthFlow, HealthOp, HealthRule, Keyword, LimitedTriggerSpec, OpeningHook, Rarity,
    TargetMode, TargetSpec, TriggerSpec, Zone,
)
from hs_sim.engine.nondeath_removal import RemoveFromGame
from hs_sim.engine.play_history import matches_other_played_class, play_record
from hs_sim.engine.pools import DiscoverFromPool, GenerateFromPool, PoolCard, PoolQuery
from hs_sim.engine.random_split_damage import NON_SPELL_PROFILE, RandomSplitDamage, SplitDamageScope
from hs_sim.engine.sacrifice import BuffCapturedMinion, DestroyCapturedMinion, MinionReference
from hs_sim.engine.selected_minion_memory import SilenceCapturedMinion
from hs_sim.engine.spell_casts import cast_record
from hs_sim.engine.summon_quantities import SummonByCard, SummonCause, SummonEntryMaterial
from hs_sim.engine.tribes import has_any_tribe
from hs_sim.engine.zones import CardReference, DrawMatching
from hs_sim.targets import TargetValidationError, canonical_digest
from .attack_followup_cards import living_source
from .entry_native_cards import submitted_tribes
from .metadata import metadata_from_record
from .native_followup_cards import characters, deathrattle_position, minions


SOURCE = Path(__file__).resolve().parents[2] / 'data/cards/past-match-minions-v1.json'
PIN = 'eb6f08dcf2f02e7942ed12aff8d0ff8402ca7a1798bda3b6b38812ae4999d15c'
PREFIX = 'cards.past_match_minions.'
VELAROK, DRAGON = 'WW_364', 'WW_364t'
OTHER = PoolQuery(collectible=True, class_mode='other', include_neutral=False)
NAGA = LimitedTriggerSpec('card_played', PREFIX + 'shoot_naga', PREFIX + 'played_naga')
SPELL = LimitedTriggerSpec('spell_cast_finished', PREFIX + 'shoot_spell', PREFIX + 'cast_spell')


def privateer(c):
    weapon = equipped_weapon(c.state, c.state.players[c.player_id])
    if weapon is None:
        return ()
    return (ModifyWeapon(EquippedWeaponReference.capture(weapon), attack=1, source_id=c.source_id),)


def doomkin(c):
    opponent = c.state.players[3 - c.player_id]
    # Temporary mana and locks do not represent spent permanent crystals.
    if opponent.mana_spent <= 0 or opponent.max_mana <= opponent.overload_locked:
        return ()
    return (ChangeManaCrystals(opponent.id, -1), ChangeManaCrystals(c.player_id, 1))


def reveal(c):
    if c.event is None or c.event.kind != 'card_committed':
        raise ResolutionError('Velarok requires the original played card')
    play = play_record(c.state, dict(c.event.data)['play_id'])
    if (play.player_id, play.source_id) != (c.event.player_id, c.event.source_id):
        raise ResolutionError('Velarok lost the original played card')
    return (play.player_id == c.player_id and play.source_id != c.source_id and
            matches_other_played_class(play.played_face, c.state.players[c.player_id].hero_class))


def after_attack(c):
    if c.event.source_id != c.source_id:
        return ()
    attack = completed_attack(c)
    if attack is None or attack.source_card_id != DRAGON:
        return ()
    return (DiscoverFromPool(c.player_id, 'constructed.cards', OTHER, source_id=c.source_id,
                             cost=CostSpec(delta=-3)),)


def fan(c):
    if c.target_id is None or not living_source(c):
        return ()
    target = c.state.entities[c.target_id]
    if target.zone != Zone.BOARD or target.kind != CardType.MINION or not target.active:
        return ()
    return (GrantAura(c.source_id, 4, source_id=c.source_id,
                      recipient=BoardPresenceReference.capture(c.state, target.id)),)


def avenger(c):
    if c.event.player_id != c.player_id or c.event.target_id != c.source_id or not living_source(c):
        return ()
    cast = cast_record(c.state, dict(c.event.data)['cast_id'])
    if (not cast.completed or not cast.payload_started or cast.failure is not None or cast.interrupted or
            (cast.source_id, cast.player_id, cast.target_id) != (c.event.source_id, c.player_id, c.source_id)):
        raise ResolutionError('Avenger requires an original completed targeted spell')
    target = cast.target_origin
    if target is None or (target.card_id, target.zone_epoch) != (c.source.card_id, c.source.zone_epoch):
        return ()
    return (BuffCapturedMinion(MinionReference.capture(c.source), attack=2, source_id=c.source_id),)


def dummy(c):
    return (RandomSplitDamage(c.player_id, None, c.source_id, 8,
                              scope=SplitDamageScope(kinds=(CardType.MINION,)),
                              profile=NON_SPELL_PROFILE, kind=DamageKind.MINION_ABILITY),)


def banshee(c):
    if c.event.player_id != c.player_id or c.event.source_id == c.source_id:
        return ()
    deck = c.state.players[c.player_id].deck
    cards = tuple(CardReference.capture(c.state.entities[e]) for e in deck[:3])
    return (RemoveFromGame(cards, c.source_id),) if cards else ()


def played_naga(c):
    if c.event.player_id != c.player_id or c.event.source_id == c.source_id:
        return False
    play = play_record(c.state, dict(c.event.data)['play_id'])
    return (play.kind == CardType.MINION and play.completed and not play.countered and not play.interrupted
            and submitted_tribes(play).matches_any(('naga',)))


def cast_spell(c):
    if c.event.player_id != c.player_id:
        return False
    cast = cast_record(c.state, dict(c.event.data)['cast_id'])
    return (cast.source_id == c.event.source_id and cast.player_id == c.player_id and
            cast.completed and cast.payload_started and cast.failure is None and not cast.interrupted)


def shoot(registry, c, next_trigger):
    query = (PoolQuery(kinds=(CardType.SPELL,)) if next_trigger is SPELL else
             PoolQuery(kinds=(CardType.MINION,), tribes_any=('naga',)))
    return (
        RandomDamage(characters(c, registry, 3 - c.player_id), 2, c.source_id, DamageKind.MINION_ABILITY),
        DrawMatching(c.player_id, query, 'skip', source_id=c.source_id),
        GrantLimitedTrigger(c.source_id, next_trigger, c.source_id, recipient=MinionReference.capture(c.source)),
    )


def bursting_elemental(registry, c):
    targets = (eid for pid in (c.player_id, 3-c.player_id) for eid in minions(c, registry, pid)
               if pid != c.player_id or not has_any_tribe(registry, c.state.entities[eid], ('elemental',)))
    hits = tuple(Damage(eid, 2, c.source_id, DamageKind.MINION_ABILITY) for eid in targets)
    return (DamageBatch(hits),) if hits else ()


def bayfin(c):
    if c.event is None or c.event.kind != 'minion_summoned':
        raise ResolutionError('Bayfin requires a summon event')
    if c.event.player_id == c.player_id or c.state.active_player != c.player_id:
        return ()
    row = next((r for r in reversed(c.state.successful_summon_history) if r.event_sequence == c.event.sequence), None)
    if row is None or (row.entity_id, row.player_id) != (c.event.target_id, c.event.player_id):
        raise ResolutionError('Bayfin lost the original summon')
    target = MinionReference(row.entity_id, row.player_id, row.card_id, row.minion.zone_epoch, row.minion.entered_order)
    return (SilenceCapturedMinion(target, c.source_id), DestroyCapturedMinion(target, c.source_id))


def malchezaar(registry, c):
    from hs_sim.engine.opening_deck_copies import hook_pairs
    if (c.state.opening is None or c.state.opening.stage != 'starting' or
            (c.source_id, 'KAR_096') not in hook_pairs(c.state, c.player_id)):
        raise ResolutionError('Malchezaar requires an original after-mulligan source')
    player = c.state.players[c.player_id]
    present = set(player.original_deck)
    present.update(c.state.entities[i].card_id for i in (*player.hand, *player.deck))
    excluded = {alias for cid in present for alias in registry.generation_family(cid)}
    query = PoolQuery(kinds=(CardType.MINION,), rarities=(Rarity.LEGENDARY,), collectible=True,
                      class_mode='current', exclude_card_ids=tuple(sorted(present | excluded)))
    return (GenerateFromPool(c.player_id, 'constructed.minions', query, count=5, replacement=False,
                             destination='deck', source_id=c.source_id, shuffle_actor_id=c.player_id),)


def bind_past_match_minions(registry):
    from .gelbin_deck_aura_card import load_batch as aura_inventory
    data = json.loads(SOURCE.read_bytes())
    if canonical_digest(data) != PIN:
        raise TargetValidationError('Past match minions changed their original records')
    raw = {r['id']: r for r in data['records']}
    if raw[VELAROK]['tags']['COLLECTION_RELATED_CARD_DATABASE_ID'] != raw[DRAGON]['dbf_id']:
        raise TargetValidationError('Velarok lost its original upgrade')
    shield = PoolQuery(kinds=(CardType.MINION,), keywords_all=(Keyword.DIVINE_SHIELD,))
    aura = PoolQuery(kinds=(CardType.SPELL,), card_ids=tuple(aura_inventory()['aura_ids']))

    def decorator(c):
        return tuple(DrawMatching(c.player_id, query, 'skip', source_id=c.source_id) for query in (shield, aura))

    def summoned(c, token, position=None):
        return (SummonByCard(c.player_id, (SummonEntryMaterial(token),), SummonCause.capture(c), position=position),)

    behaviors = {'BAR_061': privateer, 'JAM_029': doomkin, DRAGON: after_attack,
                 'VAC_531': bayfin, 'KAR_096': lambda c: malchezaar(registry, c),
                 'DRG_312': lambda c: summoned(c, 'DRG_311t'),
                 'TRL_531': lambda c: summoned(c, 'TRL_531t', deathrattle_position(c)),
                 'TOY_882': decorator, 'WW_397': lambda c: bursting_elemental(registry, c),
                 'BAR_535': lambda c: (GainArmor(c.player_id, 5),),
                 'OG_026': lambda c: (UnlockOverload(c.player_id),), 'ONY_020': avenger, 'ETC_107': fan,
                 'TOY_606': dummy, 'ICC_911': banshee,
                 'UNG_027': lambda c: (AddToHand(c.player_id, 'UNG_027t2', c.source_id),),
                 'UNG_027t2': lambda c: (AddToHand(c.player_id, 'UNG_027t4', c.source_id),),
                 'shoot_naga': lambda c: shoot(registry, c, SPELL),
                 'shoot_spell': lambda c: shoot(registry, c, NAGA)}
    for cid, body in behaviors.items():
        registry.register_behavior(PREFIX + cid, body)
    registry.register_trigger_condition(PREFIX + VELAROK, reveal)
    registry.register_trigger_condition(NAGA.condition_id, played_naga)
    registry.register_trigger_condition(SPELL.condition_id, cast_spell)
    effects = {
        'VAC_531': dict(triggers=(TriggerSpec('minion_summoned', PREFIX + 'VAC_531'),)),
        'KAR_096': dict(opening_hooks=(OpeningHook('after_mulligan', PREFIX + 'KAR_096'),)),
        'DRG_312': dict(battlecry=PREFIX + 'DRG_312'),
        'TOY_882': dict(battlecry=PREFIX + 'TOY_882'),
        'TRL_531': dict(deathrattle=PREFIX + 'TRL_531'),
        'TRL_531t': {},
        'OG_152': dict(keywords=(Keyword.WINDFURY,)),
        'WW_397': dict(keywords=(Keyword.TAUNT,), deathrattle=PREFIX + 'WW_397'),
        'BAR_535': dict(keywords=(Keyword.TAUNT,), deathrattle=PREFIX + 'BAR_535'),
        'BAR_061': dict(battlecry=PREFIX + 'BAR_061'),
        'JAM_029': dict(battlecry=PREFIX + 'JAM_029'),
        'CFM_039': dict(spell_damage=2),
        'OG_026': dict(battlecry=PREFIX + 'OG_026'),
        'ONY_020': dict(triggers=(TriggerSpec('spell_cast_finished', PREFIX + 'ONY_020'),)),
        'ETC_107': dict(battlecry=PREFIX + 'ETC_107', targeting=TargetSpec(
            TargetMode.IF_AVAILABLE, zones=(Zone.BOARD,), kinds=(CardType.MINION,))),
        'TOY_606': dict(keywords=(Keyword.TAUNT,), deathrattle=PREFIX + 'TOY_606'),
        'UNG_027': dict(deathrattle=PREFIX + 'UNG_027'),
        'UNG_027t2': dict(deathrattle=PREFIX + 'UNG_027t2'),
        'UNG_027t4': {},
        'ICC_911': dict(triggers=(TriggerSpec('card_committed', PREFIX + 'ICC_911'),)),
        'WW_402': dict(limited_triggers=(NAGA,)),
        'YOD_008': dict(health_rules=(HealthRule(HealthFlow.DAMAGE, HealthOp.ADD, 2,
                                                source_relation='friendly', damage_kinds=(DamageKind.HERO_POWER,)),)),
        VELAROK: dict(hand_progress=HandProgressSpec(
            'event', 1, DRAGON, event='card_committed', condition_id=PREFIX + VELAROK)),
        DRAGON: dict(keywords=(Keyword.CHARGE,), triggers=(TriggerSpec('attack_finished', PREFIX + DRAGON),)),
    }
    for cid, fields in effects.items():
        row = raw[cid]
        card = CardDefinition(cid, row['name'], CardType.MINION, cost=row['cost'],
                              attack=0 if cid in data['zero_attack'] else row['attack'], health=row['health'],
                              metadata=metadata_from_record(row), **fields)
        registry.register_card(card)
        if cid not in registry.pool_cards:
            registry.register_pool_card(PoolCard.from_definition(card))
