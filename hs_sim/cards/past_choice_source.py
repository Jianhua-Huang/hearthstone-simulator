"""Generated historical Choose One cards for the Standard match host."""
from dataclasses import replace
import json
from pathlib import Path

from hs_sim.engine.cross_zone import TransformCapturedMinion
from hs_sim.engine.deck_shuffles import shuffled
from hs_sim.engine.effects import (AddCostModifier, Buff, ChangeManaCrystals, CopyMinion, Damage, DamageBatch, Draw, GainArmor,
                                   Heal, InvokeBehavior, RefreshHeroPower, Silence, SpendMana)
from hs_sim.engine.errors import ResolutionError
from hs_sim.engine.generation_scopes import GenerationScope, pool_digest
from hs_sim.engine.hero_power_values import armor_effect
from hs_sim.engine.jade import SummonJadeGolem
from hs_sim.engine.model import (BoardPresenceReference, CardDefinition, CardType, ChooseBranch, ChooseOneSpec,
                                 CostSpec, DamageKind, HandActionSpec, HandDerivativeSpec, HandProgressSpec,
                                 Keyword, TargetMode, TargetSpec, Zone)
from hs_sim.engine.pools import GenerateFromPool, PoolCard, PoolDefinition, PoolMember, PoolQuery, resolve_candidates
from hs_sim.engine.sacrifice import (BuffCapturedMinion, GrantCapturedDeathrattle, GrantCapturedKeyword,
                                     GrantCapturedSpellDamage, MinionReference)
from hs_sim.engine.summon_quantities import SummonByCard, SummonCause, SummonEntryMaterial
from hs_sim.engine.zones import AddToDeck, DiscardMatching, DrawMatching
from hs_sim.targets import TargetValidationError, canonical_digest
from .attack_followup_cards import living_source
from .metadata import metadata_from_record
from .native_followup_cards import minions
from .simple_followup_p89_cards import QUERIES, REALITY, REALITY_POOL


SOURCE = Path(__file__).resolve().parents[2] / 'data/cards/past-choice-source-v1.json'
PIN = '4e293d3fd5465f707ed4e16e564a8a8123f387200cbd95442ab6563de9a3d58c'
PREFIX = 'cards.past_choice.'
# The branch shown to the player and the transformed board face have distinct
# identities. The final entry is a single combined form, never a second morph.
FORMS = {
    'AT_042': ('AT_042t', 'AT_042t2', 'OG_044c'),
    'BRM_010': ('BRM_010t', 'BRM_010t2', 'OG_044b'),
    'EX1_165': ('EX1_165t1', 'EX1_165t2', 'OG_044a'),
    'GIL_188': ('GIL_188t', 'GIL_188t2', 'GIL_188t3'),
    'ICC_051': ('ICC_051t', 'ICC_051t2', 'ICC_051t3'),
    'UNG_101': ('UNG_101t', 'UNG_101t2', 'UNG_101t3'),
    'TRL_343': ('TRL_343at2', 'TRL_343bt2', 'TRL_343ct2', 'TRL_343dt2', 'TRL_343et1'),
}


def register_face(registry, row, *, extra_keywords=(), **fields):
    cid = row['id']
    keywords = tuple(k for k in (Keyword.RUSH, Keyword.TAUNT, Keyword.POISONOUS, Keyword.CHARGE, Keyword.STEALTH)
                     if row['tags'].get(k.name))
    card = CardDefinition(cid, row['name'], CardType(row['type'].lower()), cost=row['cost'] or 0,
                          attack=row['attack'] or 0, health=row['health'] or 0, keywords=keywords + extra_keywords,
                          spell_damage=row['tags'].get('SPELLPOWER', 0), metadata=metadata_from_record(row), **fields)
    registry.register_card(card)
    if card.kind != CardType.HERO_POWER and cid not in registry.pool_cards:
        registry.register_pool_card(PoolCard.from_definition(registry.card(cid)))


def transform(root, form):
    def body(c):
        if not living_source(c) or c.source.card_id != root:
            return ()
        return (TransformCapturedMinion(MinionReference.capture(c.source), form, c.source_id),)
    return body


def bind_past_choices(registry, context):
    data = json.loads(SOURCE.read_bytes())
    if canonical_digest(data) != PIN:
        raise TargetValidationError('Historical Choose One inventory changed')
    rows = {x['id']: x for x in data['roots'] + data['related']}
    for root, forms in FORMS.items():
        options = ('at1', 'bt1', 'ct1', 'dt1') if root == 'TRL_343' else ('a', 'b')
        branches = []
        for suffix, form in zip((*options, ':combined'), forms, strict=True):
            choice = root + suffix
            register_face(registry, rows[form])
            registry.register_behavior(PREFIX + choice, transform(root, form))
            label = '兼得' if suffix == ':combined' else rows[choice]['name']
            branches.append(ChooseBranch(choice, label, PREFIX + choice))
        register_face(registry, rows[root], choose_one=ChooseOneSpec(tuple(branches[:-1]), branches[-1]))
    bind_basic_choices(registry, rows)
    bind_upgrades(registry, rows)
    bind_resources(registry, rows)
    bind_treants(registry, rows)
    bind_malfurion(registry, rows)
    bind_fatespinner(registry, rows)
    members = tuple(PoolMember(row['id']) for row in data['roots'])
    pool = PoolDefinition(REALITY_POOL, 'cn37-local-past-choices-v1', context.target_id, context.mode,
                          members, complete=True)
    registry.register_pool(pool)
    registry.register_generation_scope(GenerationScope(
        pool.version + ':' + context.target_id, pool.id, context.target_id, context.mode,
        REALITY, None, QUERIES[REALITY], pool_digest(pool)))
    actual = resolve_candidates(registry, context, pool.id, QUERIES[REALITY],
                                source_card_id=REALITY, exclude_source_by_rule=True)
    if actual != members:
        raise TargetValidationError('Parallel Realities lost part of the historical Choose One inventory')


def summon(c, cid, count=1):
    cause = SummonCause.capture(c)
    return tuple(SummonByCard(c.player_id, (SummonEntryMaterial(cid),), cause) for _ in range(count))


def self_buff(c, attack, health):
    if not living_source(c):
        return ()
    return (BuffCapturedMinion(MinionReference.capture(c.source), attack, health, c.source_id),)


def copy_surger(c):
    if not living_source(c):
        return ()
    return (CopyMinion(BoardPresenceReference.capture(c.state, c.source_id), c.player_id,
                       cause=SummonCause.capture(c)),)


def fan(c, attack, health):
    if c.target_id is None:
        return ()
    ref = BoardPresenceReference.capture(c.state, c.target_id)
    return (BuffCapturedMinion(ref, attack, health, c.source_id),) + tuple(
        GrantCapturedKeyword(ref, keyword, c.source_id)
        for amount, keyword in ((attack, Keyword.RUSH), (health, Keyword.LIFESTEAL)) if amount)


def keeper(c):
    if c.target_id is None:
        return ()
    return (Damage(c.target_id, 2, c.source_id, DamageKind.MINION_ABILITY),)


def silence(c):
    return (Silence(c.target_id),) if c.target_id is not None else ()


def protect(c):
    if c.target_id is None:
        return ()
    return (GrantCapturedKeyword(BoardPresenceReference.capture(c.state, c.target_id),
                                 Keyword.IMMUNE, c.source_id, expires_turn=c.state.turn),)


def add_choice(registry, rows, root, first, second, combined, *, options=None,
               targets=(None, None, None), space=(False, False, False), **fields):
    choices = options or (root + 'a', root + 'b')
    branches = []
    for choice, body, target, needs_room in zip(
            (*choices, root + ':combined'), (first, second, combined), targets, space, strict=True):
        key = PREFIX + root + '.' + choice
        registry.register_behavior(key, body)
        label = rows[choice]['name'] if choice in choices else '兼得'
        branches.append(ChooseBranch(choice, label, key, target, requires_board_space=needs_room))
    register_face(registry, rows[root], choose_one=ChooseOneSpec(tuple(branches[:2]), branches[2]), **fields)


def bind_basic_choices(registry, rows):
    # Reuse the existing Standard printings' payloads but preserve the historic
    # card, its own metadata, and the original option IDs (Panther is option a).
    for root, core, order in (('EX1_160', 'CORE_EX1_160', 'ba'), ('OG_047', 'CORE_OG_047', 'ab'),
                              ('LOE_115', 'Core_LOE_115', 'ab')):
        original = registry.card(core).choose_one
        branches = tuple(replace(b, id=root+s, label=rows[root+s]['name'])
                         for b, s in zip(original.branches, order, strict=True))
        register_face(registry, rows[root], choose_one=ChooseOneSpec(
            branches, replace(original.combined, id=root + ':combined')))

    for token in ('OG_202c', 'RLK_654t'):
        register_face(registry, rows[token])
    for root in ('OG_202', 'WON_302'):
        add_choice(registry, rows, root, lambda c: summon(c, 'OG_202c'),
                   lambda c: (ChangeManaCrystals(c.player_id, 1),),
                   lambda c: (*summon(c, 'OG_202c'), ChangeManaCrystals(c.player_id, 1)),
                   options=('OG_202a', 'OG_202b'))

    add_choice(registry, rows, 'RLK_654', lambda c: (GainArmor(c.player_id, 12),),
               lambda c: summon(c, 'RLK_654t', 2),
               lambda c: (GainArmor(c.player_id, 12), *summon(c, 'RLK_654t', 2)), space=(False, True, False))
    add_choice(registry, rows, 'GVG_030', lambda c: self_buff(c, 1, 0),
               lambda c: self_buff(c, 0, 1), lambda c: self_buff(c, 1, 1))
    add_choice(registry, rows, 'ULD_292', lambda c: self_buff(c, 2, 2), copy_surger,
               lambda c: (*self_buff(c, 2, 2), *copy_surger(c)))

    def crystals(c):
        return tuple(ChangeManaCrystals(p, 1, filled=True) for p in (c.player_id, 3-c.player_id))

    def draws(c):
        return tuple(Draw(p, source_id=c.source_id) for p in (c.player_id, 3-c.player_id))

    add_choice(registry, rows, 'GVG_032', crystals, draws, lambda c: (*crystals(c), *draws(c)))

    def low(c):
        return (DrawMatching(c.player_id, PoolQuery(), 'skip', selection='lowest_cost', source_id=c.source_id),)

    def high(c):
        return (DrawMatching(c.player_id, PoolQuery(), 'skip', selection='highest_cost', source_id=c.source_id),)

    add_choice(registry, rows, 'AV_295', low, high, lambda c: (*low(c), *high(c)))

    def refresh(c):
        return (RefreshHeroPower(c.player_id),)

    def free_power(c):
        return (AddCostModifier(c.player_id, CostSpec(set_to=0, card_types=(CardType.HERO_POWER,)),
                                uses_remaining=1, source_id=c.source_id),)

    add_choice(registry, rows, 'JAM_026', refresh, free_power, lambda c: (*refresh(c), *free_power(c)))

    character = TargetSpec(mode=TargetMode.IF_AVAILABLE)
    minion = replace(character, zones=(Zone.BOARD,), kinds=(CardType.MINION,))
    friend = replace(minion, relation='friendly')
    add_choice(registry, rows, 'JAM_027', lambda c: fan(c, 2, 0), lambda c: fan(c, 0, 2),
               lambda c: fan(c, 2, 2), targets=(friend,) * 3)
    add_choice(registry, rows, 'MAW_025', silence, protect, lambda c: (*silence(c), *protect(c)),
               targets=(minion,) * 3)
    add_choice(registry, rows, 'EX1_166', keeper, silence, lambda c: (*silence(c), *keeper(c)),
               targets=(character, minion, minion))

    def heal(c):
        return (Heal(c.target_id, 7, c.source_id),) if c.target_id is not None else ()

    def knowledge(c):
        return (Draw(c.player_id, 2, c.source_id),)

    add_choice(registry, rows, 'NEW1_008', knowledge, heal, lambda c: (*knowledge(c), *heal(c)),
               targets=(None, character, character))


def bind_upgrades(registry, rows):
    def discard(c):
        return (DiscardMatching(c.player_id, count=2, source_id=c.source_id),)

    def lose_crystal(c):
        return (ChangeManaCrystals(c.player_id, -1),)

    register_face(registry, rows['DEEP_027t'])
    add_choice(registry, rows, 'DEEP_027', discard, lose_crystal, lambda c: (*discard(c), *lose_crystal(c)),
               hand_actions=(HandActionSpec('forge', 'forge', 2, 'DEEP_027t'),))

    def draw(c):
        return (Draw(c.player_id, source_id=c.source_id),)

    def arborist(c):
        return (*summon(c, 'DMF_061t2'), *draw(c))

    registry.register_behavior(PREFIX + 'DMF_061t', arborist)
    register_face(registry, rows['DMF_061t'], battlecry=PREFIX + 'DMF_061t', extra_keywords=(Keyword.CORRUPTED,))
    add_choice(registry, rows, 'DMF_061', draw, lambda c: summon(c, 'DMF_061t2'), arborist,
               extra_keywords=(Keyword.CORRUPT,), hand_progress=HandProgressSpec('corrupt', upgrade_card_id='DMF_061t'))

    def draw_spell(c):
        return (DrawMatching(c.player_id, PoolQuery(kinds=(CardType.SPELL,)), 'skip', source_id=c.source_id),)

    def spell_power(c):
        if not living_source(c):
            return ()
        return (GrantCapturedSpellDamage(MinionReference.capture(c.source), 1, c.source_id),)

    for root, marker in (('TOY_801', Keyword.MINIATURIZE), ('TOY_801t', Keyword.MINI)):
        derivatives = (HandDerivativeSpec(marker, 'TOY_801t'),) if root == 'TOY_801' else ()
        add_choice(registry, rows, root, draw_spell, spell_power, lambda c: (*spell_power(c), *draw_spell(c)),
                   options=('TOY_801a', 'TOY_801b'), extra_keywords=(marker,), hand_derivatives=derivatives)

    register_face(registry, rows['YOD_001t'])
    for root in ('YOD_001', 'YOD_001ts'):
        original = root == 'YOD_001'
        add_choice(registry, rows, root, draw, lambda c: summon(c, 'YOD_001t'),
                   lambda c: (*draw(c), *summon(c, 'YOD_001t')), options=('YOD_001b', 'YOD_001c'),
                   space=(False, True, False), extra_keywords=(Keyword.TWINSPELL,) if original else (),
                   hand_derivatives=(HandDerivativeSpec(Keyword.TWINSPELL, 'YOD_001ts'),) if original else ())


def fruit_reward(c, *, attack, armor):
    result = c.mana_result
    if result is None or (result.player_id, result.source_id, result.requested) != (c.player_id, c.source_id, None):
        raise ResolutionError('Forbidden Fruit requires its original all-mana debit')
    amount = result.actual
    if not amount:
        return ()
    hero = c.state.players[c.player_id].hero_id
    return ((Buff(hero, attack=amount, source_id=c.source_id, expires_turn=c.state.turn),) if attack else ()) + (
        (GainArmor(c.player_id, amount * 2),) if armor else ())


def bind_resources(registry, rows):
    def spend(name, *, attack, armor):
        key = PREFIX + 'YOG_529.' + name
        registry.register_behavior(key, lambda c: fruit_reward(c, attack=attack, armor=armor))
        return lambda c: (SpendMana(c.player_id, None, c.source_id, key),)

    add_choice(registry, rows, 'YOG_529', spend('attack', attack=True, armor=False),
               spend('armor', attack=False, armor=True), spend('both', attack=True, armor=True))

    def jade(c):
        return (SummonJadeGolem(c.player_id, c.source_id, cause=SummonCause.capture(c)),)

    def copies(c):
        return shuffled(c, (AddToDeck(c.player_id, 'CFM_602', source_id=c.source_id) for _ in range(3)))

    add_choice(registry, rows, 'CFM_602', jade, copies, lambda c: (*jade(c), *copies(c)),
               space=(True, False, False))

    def dragons(c, **bound):
        query = PoolQuery(kinds=(CardType.MINION,), collectible=True, tribes_any=('dragon',), **bound)
        return (GenerateFromPool(c.player_id, 'constructed.minions', query, count=2, source_id=c.source_id),)

    add_choice(registry, rows, 'WW_821', lambda c: dragons(c, max_cost=5), lambda c: dragons(c, min_cost=6),
               lambda c: (*dragons(c, max_cost=5), *dragons(c, min_cost=6)), options=('WW_821t1', 'WW_821t2'))


def bind_treants(registry, rows):
    from .past_summon_prices import load_batch
    family = load_batch()
    treants = frozenset(family['treant_member_ids'])
    token = next(x['record'] for x in family['evidence_only'] if x['record']['id'] == 'TTN_950t2')
    register_face(registry, token)

    def grow(c):
        return tuple(TransformCapturedMinion(MinionReference.capture(c.state.entities[eid]), 'TTN_903t4', c.source_id)
                     for eid in minions(c, registry, c.player_id) if c.state.entities[eid].card_id in treants)

    def fertilize(c):
        return tuple(BuffCapturedMinion(BoardPresenceReference.capture(c.state, eid), 1, 1, c.source_id)
                     for eid in minions(c, registry, c.player_id) if eid != c.source_id)

    # Re-read the surviving board after the new Treants and their reactions.
    for root, card, count, followup in (('TTN_926', 'TTN_950t2', 3, grow), ('BOT_422', 'GIL_663t', 2, fertilize)):
        key = PREFIX + root + '.after_summons'
        registry.register_behavior(key, followup)

        def plant(c, card=card, count=count):
            return summon(c, card, count)

        def combined(c, plant=plant, key=key):
            return (*plant(c), InvokeBehavior(key, c.source_id, c.player_id))

        if root == 'TTN_926':
            add_choice(registry, rows, root, plant, grow, combined)
        else:
            add_choice(registry, rows, root, fertilize, plant, combined)


def bind_malfurion(registry, rows):
    register_face(registry, rows['ICC_832t3'])
    # The Scarab is already shared with other effects.
    registry.card('ICC_832t4')

    def attack(c):
        return (Buff(c.state.players[c.player_id].hero_id, attack=3, source_id=c.source_id,
                     expires_turn=c.state.turn),)

    def armor(c):
        return (armor_effect(c, 3, registry),)

    add_choice(registry, rows, 'ICC_832p', armor, attack, lambda c: (*attack(c), *armor(c)))

    def scarabs(c):
        return summon(c, 'ICC_832t4', 2)

    def spiders(c):
        return summon(c, 'ICC_832t3', 2)

    add_choice(registry, rows, 'ICC_832', scarabs, spiders, lambda c: (*spiders(c), *scarabs(c)),
               hero_card=True, hero_armor=rows['ICC_832']['tags']['ARMOR'], initial_hero_power='ICC_832p')


def bind_fatespinner(registry, rows):
    root = 'ICC_047'

    def branch(option):
        def body(c):
            # The same behavior is attached to the physical minion. Ordinary
            # summoning has no choice and silence removes the granted rattle.
            if c.deathrattle is None:
                if not living_source(c) or c.source.card_id != root:
                    return ()
                return (GrantCapturedDeathrattle(MinionReference.capture(c.source),
                                                PREFIX + root + '.' + option, c.source_id),)
            targets = minions(c, registry, c.player_id) + minions(c, registry, 3-c.player_id)
            effects = []
            if option != 'ICC_047b':
                effects.extend(BuffCapturedMinion(BoardPresenceReference.capture(c.state, eid), 2, 2, c.source_id)
                               for eid in targets)
            if option != 'ICC_047a' and targets:
                effects.append(DamageBatch(tuple(Damage(eid, 3, c.source_id, DamageKind.MINION_ABILITY)
                                                 for eid in targets)))
            return tuple(effects)
        return body

    add_choice(registry, rows, root, branch('ICC_047a'), branch('ICC_047b'), branch('ICC_047:combined'))
