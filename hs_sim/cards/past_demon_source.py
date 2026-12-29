"""The Glaive uses all historical Demon identities, including dual types."""
import json
from pathlib import Path

from hs_sim.engine.damage_history import hero_damage_taken
from hs_sim.engine.effects import (ChangeManaCrystals, ChoiceOption, Damage, DamageBatch, RefreshMana)
from hs_sim.engine.forced_attack_sequences import AttackRandomEnemyCharacter, AttackRandomEnemyMinion
from hs_sim.engine.generation_scopes import DEMON_MINIONS, GenerationScope, pool_digest
from hs_sim.engine.hand_upgrades import BuffStoredCard
from hs_sim.engine.hero_attack_history import hero_attack_count
from hs_sim.engine.model import (AttackPolicySpec, AuraSpec, BoardMinionCostSpec, BoardPresenceReference, CardType,
                                 CostAuraSpec, CostSpec, DamageKind, EndTurnSpec, HandProgressSpec, HeroAttackQuery,
                                 Keyword, LimitedTriggerSpec, MinionDeathCostSpec, TargetMode, TargetSpec, TriggerSpec, Zone)
from hs_sim.engine.ordered_group_batches import FillBoardWithCard
from hs_sim.engine.pools import PoolDefinition, PoolQuery
from hs_sim.engine.random_effect_choices import ChooseRandomEffects
from hs_sim.engine.random_split_damage import NON_SPELL_PROFILE, RandomSplitDamage, SplitDamageScope
from hs_sim.engine.sacrifice import GrantCapturedKeyword, MinionReference
from hs_sim.engine.summon_quantities import SummonCause
from hs_sim.engine.tribes import has_any_tribe
from hs_sim.engine.zones import CardReference, DiscardMatching, DrawMatching, ModifyStoredCost
from hs_sim.targets import TargetValidationError, canonical_digest
from .amber_past_minions import POOL as PAST
from .attack_followup_cards import living_source
from .native_followup_cards import characters, deathrattle_position, minions
from .past_minion_effects import copy_self, grow, install, shared_printings, summon
from .simple_followup_p89_cards import GLAIVE, GLAIVE_POOL, QUERIES


SOURCE = Path(__file__).resolve().parents[2] / 'data/cards/past-demon-source-v1.json'
PIN = '9f57dea91094c9f924a98eb94ecb37bbb984e97465d544ac85a740e81ffed77c'
PREFIX = 'cards.past_demon.'
VERSION = 'cn37-local-past-demons-v1'
ABILITY = DamageKind.MINION_ABILITY
FRIEND = TargetSpec(TargetMode.IF_AVAILABLE, zones=(Zone.BOARD,), kinds=(CardType.MINION,), relation='friendly')


def bind_past_demons(registry, context):
    data = json.loads(SOURCE.read_bytes())
    if canonical_digest(data) != PIN or QUERIES[GLAIVE] != DEMON_MINIONS:
        raise TargetValidationError('Historical Demon inventory or query changed')
    rows = {r['id']: r for r in data['roots'] + data['related']}
    shared_printings(registry, rows, data['core_printings'])
    bind_simple_demons(registry, rows)
    bind_damage(registry, rows)
    bind_dormant(registry, rows)
    original = registry.pool(PAST, context)
    ids = {r['id'] for r in data['roots']}
    members = tuple(m for m in original.members if m.card_id in ids)
    excluded = tuple(i for i in original.excluded_card_ids if i in ids)
    if {m.card_id for m in members} != ids:
        raise TargetValidationError('Glaive inventory differs from the pinned Past reference')
    pool = PoolDefinition(GLAIVE_POOL, VERSION + ':' + original.version, context.target_id, context.mode,
                          members, excluded, complete=True)
    registry.register_pool(pool)
    registry.register_generation_scope(GenerationScope(VERSION + ':' + context.target_id, pool.id,
        context.target_id, context.mode, GLAIVE, None, DEMON_MINIONS, pool_digest(pool), definition_validation='selected_hand'))


def bind_simple_demons(registry, rows):
    for cid in ('AT_020','DMF_114','GIL_527','GVG_018','SCH_145','ULD_450',
                'AV_309t','DMF_247t','DMF_533t','BT_159t','BT_304t','BT_352t','BT_728t','TOY_914t','VAC_943t','DAL_751t'):
        install(registry, rows[cid])
    install(registry, rows['WON_365'], spell_damage=2)
    install(registry, rows['AV_265'], minion_death_cost=MinionDeathCostSpec())
    install(registry, rows['GDB_320'], board_minion_cost=BoardMinionCostSpec('enemy'))
    install(registry, rows['BT_734'], attack_policies=(AttackPolicySpec('cannot_attack_heroes'),))
    install(registry, rows['LOOT_136'], auras=(AuraSpec(attack=1),))
    install(registry, rows['EX1_185'], auras=(AuraSpec(attack=1, tribes_any=('demon',)),))
    install(registry, rows['WC_040'], cost_auras=(CostAuraSpec(CostSpec(delta=2, card_types=(CardType.SPELL,)), 'enemy'),))
    install(registry, rows['DMF_247'], hand_progress=HandProgressSpec('corrupt', upgrade_card_id='DMF_247t'))

    def both_boards(c):
        cause = SummonCause.capture(c)
        return tuple(FillBoardWithCard(pid, 'DAL_751t', cause) for pid in (c.player_id, 3-c.player_id))

    def lifesteal(c):
        if c.target_id is None:
            return ()
        ref = MinionReference.capture(c.state.entities[c.target_id])
        return (GrantCapturedKeyword(ref, Keyword.LIFESTEAL, c.source_id),)

    def consume(c):
        if c.state.entities[c.state.players[c.player_id].hero_id].health > 15:
            return ()
        return grow(c, 3, 3, Keyword.TAUNT)

    def attack_bonus(c):
        if not hero_attack_count(c.state, c.player_id, HeroAttackQuery(window='owner_turn')):
            return ()
        return grow(c, 1, keyword=Keyword.RUSH)

    battlecries = {
        'BT_159': lambda c: summon(c, 'BT_159t', 3, enemy=True),
        'BT_301': lambda c: (DiscardMatching(c.player_id, selection='highest_cost', source_id=c.source_id),),
        'BT_496': attack_bonus,
        'BOT_224': lambda c: copy_self(c, 1),
        'DAL_751': both_boards,
        'EX1_301': lambda c: (ChangeManaCrystals(c.player_id, -1),),
        'EX1_306': lambda c: (DiscardMatching(c.player_id, source_id=c.source_id),),
        'GIL_584': lambda c: (DrawMatching(c.player_id, PoolQuery(kinds=(CardType.MINION,)), 'skip',
                                          selection='lowest_cost', source_id=c.source_id),),
        'LOOT_018': consume,
        'REV_244': lambda c: copy_self(c, 1),
        'REV_244t': lambda c: copy_self(c, 2),
        'UNG_833': lambda c: (DiscardMatching(c.player_id, count=2, selection='lowest_cost', source_id=c.source_id),),
        'WORK_009': lifesteal,
    }
    for cid, body in battlecries.items():
        options = {}
        if cid == 'WORK_009':
            options['targeting'] = FRIEND
        if cid == 'REV_244':
            options['hand_progress'] = HandProgressSpec('infuse', rows[cid]['tags']['TAG_SCRIPT_DATA_NUM_1'], 'REV_244t')
        registry.register_behavior(PREFIX + cid, body)
        install(registry, rows[cid], battlecry=PREFIX + cid, **options)

    def tokens(c, cid, n):
        if cid == 'VAC_943' and c.state.active_player != c.player_id:
            return ()
        return summon(c, cid + 't', n, position=deathrattle_position(c))

    for cid, n in (('AV_309',1), ('DMF_533',2), ('BT_304',1), ('BT_728',1), ('TOY_914',2), ('VAC_943',1)):
        registry.register_behavior(PREFIX + cid, lambda c, cid=cid, n=n: tokens(c, cid, n))
        install(registry, rows[cid], deathrattle=PREFIX + cid)


def blast(c, ids, amount):
    return (DamageBatch(tuple(Damage(i, amount, c.source_id, ABILITY) for i in ids)),)


def bind_damage(registry, rows):
    def hit_bonus(c, cid):
        total = hero_damage_taken(c.state, c.player_id, turn=c.state.turn)
        if cid == 'BT_307':
            return (RefreshMana(c.player_id, 3),) if total else ()
        return grow(c, total, total if cid == 'VAC_942' else 0)

    def outer(c):
        enemies = minions(c, registry, 3-c.player_id)
        return blast(c, enemies if len(enemies)<2 else (enemies[0], enemies[-1]), 2)

    def other_minions(c):
        return tuple(i for p in (c.player_id, 3-c.player_id) for i in minions(c, registry, p) if i != c.source_id)

    def solo(c):
        if any(i != c.source_id for i in minions(c, registry, c.player_id)):
            return ()
        return blast(c, minions(c, registry, 3-c.player_id), 3)

    def non_demons(c):
        return blast(c, (i for i in other_minions(c)
                         if not has_any_tribe(registry, c.state.entities[i], ('demon',))), 2)

    def split(c):
        source = BoardPresenceReference.capture(c.state, c.source_id) if living_source(c) else None
        return (RandomSplitDamage(c.player_id, None, c.source_id, 6,
                scope=SplitDamageScope('any', (CardType.MINION,), source), profile=NON_SPELL_PROFILE, kind=ABILITY),)

    for cid in ('BT_307', 'BOT_226', 'VAC_942'):
        registry.register_behavior(PREFIX + cid, lambda c, cid=cid: hit_bonus(c, cid))
        install(registry, rows[cid], battlecry=PREFIX + cid)
    for cid, body in (('DED_507', outer), ('ETC_034', solo), ('DMF_110', non_demons), ('BT_732', split),
                      ('EX1_313', lambda c: (Damage(c.state.players[c.player_id].hero_id, 5, c.source_id, ABILITY),))):
        registry.register_behavior(PREFIX + cid, body)
        install(registry, rows[cid], battlecry=PREFIX + cid)

    def attack(c, effect):
        if not living_source(c):
            return ()
        return (effect(BoardPresenceReference.capture(c.state, c.source_id), c.player_id, c.source_id),)

    registry.register_behavior(PREFIX + 'BT_211', lambda c: attack(c, AttackRandomEnemyCharacter))
    install(registry, rows['BT_211'], dormant_turns=2, on_awaken=PREFIX + 'BT_211')
    for cid, body, fields in (
            ('GDB_226', lambda c: blast(c, other_minions(c), 2),
             dict(battlecry=PREFIX + 'GDB_226', deathrattle=PREFIX + 'GDB_226')),
            ('GDB_870', lambda c: grow(c, 2, keyword=Keyword.STEALTH), dict(combo=PREFIX + 'GDB_870')),
            ('GDB_330', lambda c: attack(c, AttackRandomEnemyMinion), {})):
        registry.register_behavior(PREFIX + cid, body)
        install(registry, rows[cid], limited_triggers=(LimitedTriggerSpec.spellburst(PREFIX + cid),), **fields)


def bind_dormant(registry, rows):
    def hand(c):
        return (c.state.entities[i] for i in c.state.players[c.player_id].hand
                if c.state.entities[i].kind == CardType.MINION)

    def reduce_one(c, amount):
        options = tuple(ChoiceOption(str(e.id), 'Minion', (
            ModifyStoredCost(CardReference.capture(e), CostSpec(delta=-amount), c.source_id),)) for e in hand(c))
        return (ChooseRandomEffects(c.player_id, c.source_id, options),) if options else ()

    def improve(c, demons):
        amount = 1 if demons else 2
        return tuple(BuffStoredCard(CardReference.capture(e), amount, amount, c.source_id) for e in hand(c)
                     if not demons or has_any_tribe(registry, e, ('demon',)))

    registry.register_behavior(PREFIX + 'BOT_443', lambda c: improve(c, True))
    install(registry, rows['BOT_443'], deathrattle=PREFIX + 'BOT_443')
    registry.register_behavior(PREFIX + 'WORK_015', lambda c: reduce_one(c, 6))
    install(registry, rows['WORK_015'], deathrattle=PREFIX + 'WORK_015')
    for cid, body in (('BT_127', lambda c: reduce_one(c, 5)), ('BT_305', lambda c: improve(c, False))):
        registry.register_behavior(PREFIX + cid, body)
        install(registry, rows[cid], dormant_turns=2, on_awaken=PREFIX + cid)
    registry.register_behavior(PREFIX + 'TOY_647', lambda c: blast(c, characters(c, registry, 3-c.player_id), 3))
    install(registry, rows['TOY_647'], dormant_turns=2,
            dormant_triggers=(TriggerSpec('turn_ended', PREFIX + 'TOY_647', EndTurnSpec()),))
