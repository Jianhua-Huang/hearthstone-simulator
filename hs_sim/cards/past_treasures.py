"""Kazakusan's independent treasure inventory and deck replacement."""
from dataclasses import replace
import json

from hs_sim.engine.board_presence import resolve_board_presence
from hs_sim.engine.card_discoveries import discovered_cards
from hs_sim.engine.character_attacks import completed_attack, record as attack_record
from hs_sim.engine.cross_zone import TransformMinionFromPool
from hs_sim.engine.effects import (CopyMinion, Damage, DamageBatch, DestroyBatch, Draw, Freeze, GainArmor,
                                   Heal, InvokeBehavior, RandomDamage, Silence, SilenceBatch)
from hs_sim.engine.errors import ResolutionError
from hs_sim.engine.generation_scopes import GenerationScope, pool_digest
from hs_sim.engine.model import (BoardPresenceReference, CardDefinition, CardType, CostSpec, DamageKind,
                                 EndTurnSpec, HealingKind, Keyword, MinionDeathCostSpec, Rarity,
                                 StatReference, StatRelationLayer, StatRelationOperand, StatRelationSpec,
                                 SummonStats, TargetMode, TargetSpec, TriggerSpec, Zone)
from hs_sim.engine.nondeath_removal import RemoveFromGame
from hs_sim.engine.pools import (DiscoverFromPool, FillBoardFromPool, GenerateFromPool, PoolCard, PoolDefinition, PoolMember, PoolQuery,
                                 resolve_candidates)
from hs_sim.engine.sacrifice import (BuffCapturedMinion, DestroyCapturedMinion, GrantCapturedDeathrattle,
                                     GrantCapturedKeyword, MinionReference, TransformCapturedMinion)
from hs_sim.engine.summon_attack_groups import AttackSummonedGroup, SummonAttackProfile
from hs_sim.engine.summon_quantities import SummonByCard, SummonCause, SummonEntryMaterial
from hs_sim.engine.zones import AddToDeck, CardReference, CopyMatching, ShuffleDeck
from hs_sim.targets import TargetValidationError, canonical_digest
from .attack_followup_cards import living_source
from .health_cards import SCHOOLS
from .metadata import metadata_from_record
from .native_followup_cards import characters, deathrattle_position, minions
from .past_dragon_progress import dragons_played
from .past_dragon_source import ENEMY, MINIONS, SOURCE
from .past_minion_effects import copy_self, grow, install, summon


FILE = SOURCE.with_name('past-dragon-treasures-v1.json')
PIN = '145fc81802132fb15e991a91e3aec941d8cde06a461e340c9ea2517d66db8b05'
KAZAKUSAN = 'ONY_005'
PREFIX = 'cards.past_treasures.'
POOL = 'constructed.local-kazakusan-treasures-v1'
QUERY = PoolQuery(collectible=False)
PARTS = {'ONY_005tc5', 'ONY_005tc6'}
SWORD = 'ONY_005tc7'
HORN = ('ETC_109', 'GVG_085', 'BOT_911', 'OG_145', 'ETC_321')
HORN_POOL = 'constructed.local-kazakusan-horn-v1'
HORN_QUERY = PoolQuery(kinds=(CardType.MINION,), collectible=True)
TARGET = TargetSpec(zones=(Zone.BOARD,), kinds=(CardType.MINION,))
SPELL = DamageKind.SPELL


def rebuild(c):
    if dragons_played(c) < 4:
        return ()
    old = tuple(CardReference.capture(c.state.entities[i]) for i in c.state.players[c.player_id].deck)
    return (RemoveFromGame(old, c.source_id),
            DiscoverFromPool(c.player_id, POOL, QUERY, source_id=c.source_id, discoveries=5,
                             destination='deck', position='bottom', replacement=False, delivery='after_all'),
            InvokeBehavior(PREFIX + 'finish', c.source_id, c.player_id))


def finish_deck(c):
    # The five originals use ordinary discovery delivery. Only those selections
    # earn a second copy, even if other effects added unrelated cards to the deck.
    picks = [row.result.selected[0].card_id for row in discovered_cards(c.state, c.player_id, turn=c.state.turn)
             if row.result.choice.source_id == c.source_id][-5:]
    if len(set(picks)) != 5:
        raise ResolutionError('Kazakusan lost its five distinct treasure selections')
    work = []
    if PARTS.issubset(picks):
        refs = {}
        for eid in reversed(c.state.players[c.player_id].deck):
            e = c.state.entities[eid]
            if e.card_id in PARTS:
                refs.setdefault(e.card_id, CardReference.capture(e))
        if refs.keys() == PARTS:
            work.append(RemoveFromGame(tuple(refs.values()), c.source_id))
            picks = [cid for cid in picks if cid not in PARTS] + [SWORD, SWORD]
    work.extend(AddToDeck(c.player_id, cid, 'bottom', c.source_id) for cid in picks)
    return (*work, ShuffleDeck(c.player_id))


def bind_treasures(registry, context, root):
    data = json.loads(FILE.read_bytes())
    if canonical_digest(data) != PIN:
        raise TargetValidationError('Kazakusan treasure inventory changed')
    rows = {r['id']: r for r in data['treasures'] + data['related']}
    registry.register_behavior(PREFIX + 'rebuild', rebuild)
    registry.register_behavior(PREFIX + 'finish', finish_deck)
    install(registry, root, battlecry=PREFIX + 'rebuild')
    bind_minions(registry, rows)
    bind_weapons(registry, rows)
    bind_spells(registry, rows)
    registry.register_pool(PoolDefinition(HORN_POOL, 'cn37-local-horn-v1', context.target_id, context.mode,
                           tuple(PoolMember(i) for i in HORN), complete=True))
    members = tuple(PoolMember(r['id']) for r in data['treasures'])
    pool = PoolDefinition(POOL, 'cn37-local-treasures-v1', context.target_id, context.mode, members, complete=True)
    registry.register_pool(pool)
    registry.register_generation_scope(GenerationScope(pool.version + ':' + context.target_id, pool.id,
        context.target_id, context.mode, KAZAKUSAN, None, QUERY, pool_digest(pool)))
    if resolve_candidates(registry, context, POOL, QUERY, source_card_id=KAZAKUSAN, exclude_source_by_rule=True) != members:
        raise TargetValidationError('Kazakusan lost part of the treasure inventory')


def register_item(registry, row, **fields):
    tags = row['tags']
    card = CardDefinition(row['id'], row['name'], CardType(row['type'].lower()), cost=row['cost'],
                          attack=row['attack'] or 0, durability=row['health'] or 0, metadata=metadata_from_record(row),
                          spell_school=SCHOOLS.get(tags.get('SPELL_SCHOOL')), **fields)
    registry.register_card(card)
    registry.register_pool_card(PoolCard.from_definition(card))


def target(c):
    return MinionReference.capture(c.state.entities[c.target_id])


def dogs(c):
    work = summon(c, 'ONY_005ta5t', 6)
    if c.target_id is None:
        return work
    return (*work, AttackSummonedGroup(c, BoardPresenceReference.capture(c.state, c.target_id)))


def crab(c):
    if c.target_id is None:
        return ()
    victim = c.state.entities[c.target_id]
    return (DestroyCapturedMinion(target(c), c.source_id, grow(c, max(0, victim.attack), victim.health)),)


def beast(c):
    attack = completed_attack(c)
    if (attack is None or attack.declaration.source_id != c.source_id or not living_source(c)
            or attack.combat.source_entered_order != c.source.entered_order
            or c.state.entities[attack.combat.target_id].kind != CardType.MINION):
        return ()
    return (TransformCapturedMinion(MinionReference.capture(c.source), 'ONY_005ta9t', c.source_id),)


def bind_minions(registry, rows):
    for cid in ('GVG_085', 'ONY_005ta5t', 'ONY_005ta9t', 'ONY_005tb5t'):
        install(registry, rows[cid])
    for cid in (*HORN, 'GVG_110t'):
        registry.card(cid)
    count = StatRelationOperand.CONTROLLER_SPELL_CAST_COUNT
    install(registry, rows['ONY_005ta11'], stat_relations=(
        StatRelationSpec(operand=count, layer=StatRelationLayer.CONDITIONAL_ATTACK, amount=1),
        StatRelationSpec(target=StatReference.HEALTH, operand=count, layer=StatRelationLayer.CONDITIONAL_HEALTH, amount=1)))
    registry.register_behavior(PREFIX + 'copy', lambda c: copy_self(c, 1))
    install(registry, rows['ONY_005ta12'], triggers=(TriggerSpec('turn_ended', PREFIX + 'copy', EndTurnSpec()),))
    registry.register_behavior(PREFIX + 'wax', lambda c: summon(c, 'ONY_005tb13', position=deathrattle_position(c)))
    install(registry, rows['ONY_005tb13'], deathrattle=PREFIX + 'wax')
    registry.register_behavior(PREFIX + 'dogs', dogs)
    install(registry, rows['ONY_005ta5'], targeting=ENEMY, battlecry=PREFIX + 'dogs')
    registry.register_summon_attack_profile(SummonAttackProfile('ONY_005ta5', 'ONY_005ta5t', 6))
    registry.register_behavior(PREFIX + 'crab', crab)
    install(registry, rows['ONY_005ta7'], targeting=replace(TARGET, mode=TargetMode.IF_AVAILABLE), battlecry=PREFIX + 'crab')
    registry.register_behavior(PREFIX + 'beast', beast)
    install(registry, rows['ONY_005ta9'], triggers=(TriggerSpec('attack_finished', PREFIX + 'beast'),))


def bind_weapons(registry, rows):
    def dispel(c):
        owner = c.state.players[c.player_id]
        if c.event.source_id != owner.hero_id or owner.weapon_id != c.source_id:
            return ()
        attack = attack_record(c.state, dict(c.event.data)['window_id'])
        ref = attack.declaration.attack_target_presence
        if ref is None:
            entity = c.state.entities.get(attack.declaration.target_id)
        else:
            entity = resolve_board_presence(c.state, ref)
        return (Silence(entity.id),) if entity and entity.kind == CardType.MINION and entity.active else ()

    def cleave(c):
        attack = completed_attack(c)
        if attack is None or attack.combat.weapon_id != c.source_id:
            return ()
        return (DamageBatch(tuple(Damage(i, 4, c.source_id) for i in characters(c, registry, 3-c.player_id))),)

    registry.register_behavior(PREFIX + 'dispel', dispel)
    registry.register_behavior(PREFIX + 'cleave', cleave)
    register_item(registry, rows['ONY_005ta3'], triggers=(TriggerSpec('attack_declared', PREFIX + 'dispel'),))
    register_item(registry, rows['ONY_005tb1'], keywords=(Keyword.POISONOUS, Keyword.IMMUNE_WHILE_ATTACKING))
    register_item(registry, rows['ONY_005tc5'])
    register_item(registry, rows[SWORD], triggers=(TriggerSpec('attack_finished', PREFIX + 'cleave'),))


def holy_book(c):
    victim = target(c)
    entry = SummonEntryMaterial(victim.card_id, stats=SummonStats(10, 10))
    return (Silence(c.target_id), DestroyCapturedMinion(victim, c.source_id),
            SummonByCard(c.player_id, (entry,), SummonCause.capture(c)))


def fangs(c):
    heal = Heal(c.state.players[c.player_id].hero_id, c.state.entities[c.target_id].health,
                c.source_id, HealingKind.SPELL)
    return (DestroyCapturedMinion(target(c), c.source_id, (heal,)),)


def copies(c, n, stats=None):
    ref = BoardPresenceReference.capture(c.state, c.target_id)
    return (CopyMinion(ref, c.player_id, cause=SummonCause.capture(c), stats=stats),) * n


def horn(c):
    return (FillBoardFromPool(c.player_id, HORN_POOL, HORN_QUERY, c.source_id, SummonCause.capture(c)),)


def bind_spells(registry, rows):
    def box(c):
        return tuple(TransformMinionFromPool(MinionReference.capture(c.state.entities[i]), MINIONS, 3,
                                          cost_basis='local', source_id=c.source_id)
                     for pid in (c.player_id, 3-c.player_id) for i in minions(c, registry, pid))

    def cold(c):
        hero = c.state.players[3-c.player_id].hero_id
        return (Damage(hero, 8, c.source_id, SPELL), Freeze(hero, c.source_id))

    def knife(c):
        ref = target(c)
        return tuple(GrantCapturedKeyword(ref, kw, c.source_id) for kw in (
            Keyword.RUSH, Keyword.WINDFURY, Keyword.DIVINE_SHIELD, Keyword.LIFESTEAL,
            Keyword.POISONOUS, Keyword.TAUNT, Keyword.STEALTH))

    def wand(c):
        enemies = minions(c, registry, 3-c.player_id)
        return (SilenceBatch(enemies), DestroyBatch(enemies, c.source_id)) if enemies else ()

    def jars(c):
        return tuple(GrantCapturedDeathrattle(MinionReference.capture(c.state.entities[i]),
                    PREFIX + 'legend', c.source_id) for i in minions(c, registry, c.player_id))

    def legend(c):
        query = PoolQuery(kinds=(CardType.MINION,), collectible=True, rarities=(Rarity.LEGENDARY,))
        return (GenerateFromPool(c.player_id, MINIONS, query, source_id=c.source_id, destination='board',
                                 cause=SummonCause.capture(c), board_position=deathrattle_position(c)),)

    def fireball(c):
        enemies = characters(c, registry, 3-c.player_id)
        return (RandomDamage(enemies, 8, c.source_id, SPELL),) if enemies else ()

    def book(c):
        return (DamageBatch(tuple(Damage(i, 7, c.source_id, SPELL) for i in characters(c, registry, 3-c.player_id))),)

    registry.register_behavior(PREFIX + 'legend', legend)
    registry.register_behavior(PREFIX + 'fireball', fireball)
    targeted = {
        'ta1': lambda c: (DestroyCapturedMinion(target(c), c.source_id),),
        'ta2': lambda c: (BuffCapturedMinion(target(c), 4, 4, c.source_id),
                          GrantCapturedKeyword(target(c), Keyword.TAUNT, c.source_id)),
        'ta6': holy_book,
        'tb2': knife,
        'tb8': lambda c: copies(c, 7-len(c.state.players[c.player_id].board), SummonStats(1, 1)),
        'tb9': lambda c: (BuffCapturedMinion(target(c), 2, 2, c.source_id), *copies(c, 2)),
        'tb14': fangs,
        'tc6': lambda c: (BuffCapturedMinion(target(c), 3, 3, c.source_id),),
    }
    plain = {
        'ta4': cold,
        'ta8': lambda c: (Draw(c.player_id, 2, c.source_id), GainArmor(c.player_id, 4)),
        'ta10': lambda c: (CopyMatching(c.player_id, 3-c.player_id, Zone.HAND, source_id=c.source_id,
                                       cost=CostSpec(delta=-3)),),
        'ta13': box,
        'tb4': wand,
        'tb5': lambda c: summon(c, 'ONY_005tb5t', 3),
        'tb7': jars,
        'tb12': lambda c: summon(c, 'GVG_110t', 7),
        'tc1': lambda c: (InvokeBehavior(PREFIX + 'fireball', c.source_id, c.player_id),) * 3,
        'tc2': book,
        'tc3': horn,
    }
    for suffix, body in (targeted | plain).items():
        name = PREFIX + suffix
        registry.register_behavior(name, body)
        fields = {}
        if suffix in targeted:
            fields['targeting'] = replace(TARGET, relation='friendly') if suffix == 'tb9' else TARGET
        if suffix == 'tc2':
            fields['minion_death_cost'] = MinionDeathCostSpec('cost.minion-deaths-both-game-v1')
        register_item(registry, rows[KAZAKUSAN + suffix], on_play=name, **fields)
