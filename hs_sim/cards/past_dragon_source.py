"""Past Dragons for the Standard host. Membership is independent of coverage."""
from dataclasses import replace
import json
from pathlib import Path

from hs_sim.engine.effects import (AddCostModifier, AddToHand, ChangeManaCrystals, Damage, DamageBatch,
                                   Draw, GainArmor, RandomBuff, RandomDamageBatch, RandomDestroy, RefreshMana)
from hs_sim.engine.model import (CardType, CostSpec, DamageKind, EndTurnSpec,
                                 HandDerivativeSpec, HandProgressSpec, HealthFlow, HealthLayer, HealthOp, HealthRule,
                                 HeroPowerUseAuraSpec, Keyword, SpellSchool, TargetMode, TargetSpec, TriggerSpec, Zone)
from hs_sim.engine.pools import DiscoverFromPool, GenerateFromPool, PoolQuery
from hs_sim.engine.summon_quantities import SummonCause
from hs_sim.engine.tribes import has_any_tribe
from hs_sim.engine.zones import DiscardMatching, DrawMatching
from hs_sim.targets import TargetValidationError, canonical_digest
from .past_minion_effects import copy_self, grow, install, shared_printings, summon
from .native_followup_cards import characters, deathrattle_position, minions
from .simple_followup_p83_cards import PREFIX as BLACKWING


SOURCE = Path(__file__).resolve().parents[2] / 'data/cards/past-dragon-source-v1.json'
PIN = '956f74492288db13a5c0086f7abc912a8037f7f4e63ef826e9c06b45cb54e482'
PREFIX = 'cards.past_dragon.'
MINIONS = 'constructed.minions'
DRAGON = PoolQuery(kinds=(CardType.MINION,), collectible=True, tribes_any=('dragon',))
ENEMY = TargetSpec(TargetMode.IF_AVAILABLE, zones=(Zone.BOARD,), kinds=(CardType.MINION,), relation='enemy')
ABILITY = DamageKind.MINION_ABILITY


def bind_past_dragons(registry, context):
    data = json.loads(SOURCE.read_bytes())
    if canonical_digest(data) != PIN:
        raise TargetValidationError('Historical dragon inventory changed')
    rows = {row['id']: row for row in data['roots'] + data['related']}
    shared_printings(registry, rows, data['core_printings'])
    bind_simple_dragons(registry, rows)
    bind_held_dragons(registry, rows)
    from .past_dragon_triggers import bind_dragon_triggers
    bind_dragon_triggers(registry, rows)
    from .past_dragon_types import bind_dragon_types
    bind_dragon_types(registry, rows)
    from .past_dragon_progress import bind_dragon_progress
    bind_dragon_progress(registry, rows)
    from .past_dragon_actions import bind_dragon_actions
    bind_dragon_actions(registry, rows)
    from .past_treasures import bind_treasures
    bind_treasures(registry, context, rows['ONY_005'])
    bind_wings(registry, context, data['roots'])


def bind_wings(registry, context, roots):
    from hs_sim.engine.generation_scopes import GenerationScope, pool_digest
    from hs_sim.engine.model import PLAYABLE_CARD_CLASSES
    from hs_sim.engine.pools import PoolDefinition
    from .amber_past_minions import POOL
    from .simple_followup_p89_cards import QUERIES, WINGS, WINGS_POOL

    original = registry.pool(POOL, context)
    ids = {row['id'] for row in roots}
    members = tuple(m for m in original.members if m.card_id in ids)
    excluded = tuple(cid for cid in original.excluded_card_ids if cid in ids)
    if {m.card_id for m in members} != ids:
        raise TargetValidationError('Historical dragon inventory differs from the pinned Past reference')
    version = 'cn37-local-past-dragons-v1'
    pool = PoolDefinition(WINGS_POOL, version + ':' + original.version, context.target_id, context.mode,
                          members, excluded, complete=True)
    registry.register_pool(pool)
    digest = pool_digest(pool)
    for hero in sorted(PLAYABLE_CARD_CLASSES):
        registry.register_generation_scope(GenerationScope(
            version + ':' + context.target_id + ':' + hero.value, pool.id, context.target_id, context.mode,
            WINGS, hero, QUERIES[WINGS], digest))


def bind_simple_dragons(registry, rows):
    for cid in ('DRG_073', 'DRG_310', 'BT_726t', 'GIL_683t', 'DAL_146t', 'TOY_380t2', 'YOP_025t'):
        install(registry, rows[cid])
    install(registry, rows['AT_008'], hero_power_use_aura=HeroPowerUseAuraSpec(None))
    install(registry, rows['VAC_527'], health_rules=(
        HealthRule(HealthFlow.DAMAGE, HealthOp.CAP, 1, layer=HealthLayer.TARGET, target_relation='self'),))
    install(registry, rows['YOP_025'], hand_progress=HandProgressSpec('corrupt', upgrade_card_id='YOP_025t'))

    def discover(c):
        return (DiscoverFromPool(c.player_id, MINIONS, replace(DRAGON, class_mode='current'), source_id=c.source_id),)

    def solo(c):
        if any(e != c.source_id for e in minions(c, registry, c.player_id)):
            return ()
        return grow(c, 2, 2, Keyword.RUSH)

    def scavenger(c):
        died = any(row.turn == c.state.turn and row.zone == Zone.BOARD and registry.card(row.card_id).kind == CardType.MINION
                   for row in c.state.death_history)
        return grow(c, keyword=Keyword.POISONOUS) if died else ()

    def hungry(c):
        return (GenerateFromPool(3-c.player_id, MINIONS, PoolQuery(kinds=(CardType.MINION,), collectible=True,
                                 min_cost=1, max_cost=1), source_id=c.source_id, destination='board',
                                 cause=SummonCause.capture(c)),)

    def twilight(c):
        return (GenerateFromPool(c.player_id, 'constructed.cards', PoolQuery(kinds=(CardType.SPELL,),
                class_mode='current', include_neutral=False, collectible=True, min_cost=1, max_cost=1),
                count=2, source_id=c.source_id),)

    def midnight(c):
        return grow(c, attack=len(c.state.players[c.player_id].hand))

    def egg(c):
        return summon(c, 'TOY_380t2', position=deathrattle_position(c))

    def gift(c):
        return (GenerateFromPool(c.player_id, MINIONS, DRAGON, source_id=c.source_id),)

    def attack_buff(c):
        targets = tuple(e for e in minions(c, registry, c.player_id) if e != c.source_id)
        return (RandomBuff(targets, attack=3, source_id=c.source_id),)

    battles = {
        'BRM_018': lambda c: (AddCostModifier(c.player_id, CostSpec(delta=-2, card_types=(CardType.MINION,)),
                                             uses_remaining=1, source_id=c.source_id, tribes_any=('dragon',)),),
        'BRM_024': lambda c: grow(c, 3, 3) if c.state.entities[c.state.players[3-c.player_id].hero_id].health <= 15 else (),
        'BRM_026': hungry,
        'DRG_075': twilight,
        'DRG_102': discover, 'DRG_229': discover, 'DRG_313': discover,
        'DRG_213': lambda c: (RandomDamageBatch(minions(c, registry, 3-c.player_id), 2, 4, c.source_id, ABILITY),),
        'ETC_035': solo,
        'EX1_284': lambda c: (Draw(c.player_id, source_id=c.source_id),),
        'GIL_683': lambda c: summon(c, 'GIL_683t', enemy=True),
        'GIL_905': scavenger,
        'OG_320': midnight,
        'ONY_035': lambda c: (RandomDestroy(minions(c, registry, 3-c.player_id), c.source_id),
                              DiscardMatching(c.player_id, source_id=c.source_id)),
        'WON_052': lambda c: copy_self(c, 1) if c.source.attack >= 5 else (),
    }
    rattles = {
        'BT_726': lambda c: summon(c, 'BT_726t', position=deathrattle_position(c)),
        'DAL_146': lambda c: (AddToHand(c.player_id, 'DAL_146t', c.source_id),) * 2,
        'ICC_027': gift,
        'LOOT_144': lambda c: (AddToHand(3-c.player_id, 'GAME_005', c.source_id),) * 2,
        'TOY_380': egg, 'TOY_380t': egg,
        'WW_344': lambda c: (DrawMatching(c.player_id, PoolQuery(kinds=(CardType.SPELL,),
                                spell_schools=(SpellSchool.HOLY,)), 'skip', source_id=c.source_id),),
    }
    for cid, body in battles.items():
        registry.register_behavior(PREFIX + cid, body)
        install(registry, rows[cid], battlecry=PREFIX + cid, spell_damage={'EX1_284': 1, 'DRG_102': 2}.get(cid, 0))
    for cid, body in rattles.items():
        registry.register_behavior(PREFIX + cid, body)
        derivatives = (HandDerivativeSpec(Keyword.MINIATURIZE, 'TOY_380t'),) if cid == 'TOY_380' else ()
        install(registry, rows[cid], deathrattle=PREFIX + cid, hand_derivatives=derivatives)
    for cid, body in (('BT_341', gift), ('ICC_029', attack_buff)):
        registry.register_behavior(PREFIX + cid, body)
        install(registry, rows[cid], triggers=(TriggerSpec('turn_ended', PREFIX + cid, EndTurnSpec()),))


def bind_held_dragons(registry, rows):
    def held(c):
        return tuple(i for i in c.state.players[c.player_id].hand if i != c.source_id
                     and c.state.entities[i].kind == CardType.MINION
                     and has_any_tribe(registry, c.state.entities[i], ('dragon',)))

    def damage(c, amount):
        return (Damage(c.target_id, amount, c.source_id, ABILITY),) if c.target_id is not None else ()

    def blast(c, scope):
        targets = []
        for pid in (c.player_id, 3-c.player_id):
            if pid == c.player_id and scope == 'enemy':
                continue
            group = characters if scope == 'characters' else minions
            targets.extend(i for i in group(c, registry, pid) if i != c.source_id)
        return (DamageBatch(tuple(Damage(i, 3, c.source_id, ABILITY) for i in targets)),) if targets else ()

    def murlocs(c):
        return (GenerateFromPool(c.player_id, MINIONS, PoolQuery(kinds=(CardType.MINION,), tribes_any=('murloc',),
                                 collectible=True), count=2, source_id=c.source_id, destination='board',
                                 cause=SummonCause.capture(c)),)

    def golem(c):
        return copy_self(c, len(held(c)))

    def conditional(body):
        return lambda c: body(c) if held(c) else ()

    bodies = {
        'AT_017': lambda c: grow(c, 1, keyword=Keyword.TAUNT),
        'DRG_072': murlocs,
        'DRG_201': lambda c: blast(c, 'characters'),
        'DRG_304': lambda c: blast(c, 'enemy'),
        'LOOT_410': lambda c: blast(c, 'minions'),
        'ONY_001': lambda c: summon(c, 'ONY_001t', 2),
        'RLK_915': lambda c: damage(c, 3),
        'RLK_916': lambda c: grow(c, 1, 1),
        'TRL_323': lambda c: (GainArmor(c.player_id, 5),),
        'TRL_569': lambda c: damage(c, 7),
        'WW_819': lambda c: (ChangeManaCrystals(c.player_id, 1),),
        'WW_820': lambda c: damage(c, 5),
        'WW_822': golem,
        'WW_826': lambda c: (RefreshMana(c.player_id, 4),),
        'YOD_036': lambda c: (RandomDestroy(minions(c, registry, 3-c.player_id), c.source_id),),
    }
    for cid, body in bodies.items():
        registry.register_behavior(PREFIX + cid, body if cid == 'WW_822' else conditional(body))
        fields = {'deathrattle' if cid == 'DRG_304' else 'battlecry': PREFIX + cid}
        if cid in ('TRL_569', 'WW_820', 'RLK_915'):
            fields.update(target_rule=BLACKWING + 'held_dragon',
                          targeting=TargetSpec(TargetMode.IF_AVAILABLE) if cid == 'RLK_915' else ENEMY)
        install(registry, rows[cid], **fields)
