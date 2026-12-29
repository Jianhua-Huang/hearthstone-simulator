"""Standard match bindings for Wo's Shaman view and Wave of Nostalgia."""
import json
from pathlib import Path

from hs_sim.engine.cross_zone import LEGENDARY_BOARD_QUERY, TransformPoolTarget, minion_references
from hs_sim.engine.errors import ResolutionError
from hs_sim.engine.generation_scopes import GenerationScope, pool_digest
from hs_sim.engine.model import CardClass, CardDefinition, CardType, Rarity, SpellSchool
from hs_sim.engine.pools import GenerationPolicy, PoolCard, PoolDefinition, PoolMember, resolve_candidates
from hs_sim.targets import TargetValidationError, canonical_digest
from . import amber_past_minions, past_priest_nature_source, past_shaman_transforms_joust
from .metadata import metadata_from_record
from .simple_followup_p89_cards import QUERIES, SHAMAN_NATURE_PAST_POOL, WO


WAVE = 'MIS_701'
BODY = 'cards.past_shaman_nature.wave'
LEGENDARY_POOL = 'constructed.past.legendary_board'
POLICY = 'cn37-local-shaman-past-nature-v1'
REFERENCE = Path(__file__).resolve().parents[2] / 'data/cards/past-legendary-reference-v1.json'
REFERENCE_HASH = 'cd58a796a9175c0a3590506157f19ca0892f87d0f7b15c0ad98590f9f6018107'


def _wave(registry, context):
    if (context.cast is None or context.cast.card_id != WAVE or
            (context.cast.source_id, context.cast.player_id) != (context.source_id, context.player_id)):
        raise ResolutionError('Wave requires its accepted spell cast')
    # Capture both boards before any replacement or resulting reaction. Use
    # the caster's starting-deck eligibility even on the opposing board.
    work = []
    for player in (context.player_id, 3 - context.player_id):
        targets = minion_references(context.state, registry, player,
                                    past_shaman_transforms_joust.BOARD, context.source_id)
        for target in targets:
            work.append(TransformPoolTarget(
                target, LEGENDARY_POOL, LEGENDARY_BOARD_QUERY, GenerationPolicy(),
                context.player_id, source_card_id=context.cast.card_id, source_id=context.source_id))
    return tuple(work)


def bind_shaman_nature(registry, context):
    reference = json.loads(REFERENCE.read_bytes())
    if canonical_digest(reference) != REFERENCE_HASH or reference['source_card_id'] != WAVE:
        raise TargetValidationError('Past Legendary reference or its Wave source changed')
    nature = past_priest_nature_source.load_batch()['full_union_records']
    ids = past_shaman_transforms_joust.load_batch()['original_shaman_member_ids']
    derived = [item['record']['id'] for item in nature
               if set(metadata_from_record(item['record']).classes) & {CardClass.SHAMAN, CardClass.NEUTRAL}]
    raw = reference['source_card_record']
    if (sorted(derived) != ids or raw not in [item['record'] for item in nature] or
            raw['id'] != WAVE or raw['type'] != 'SPELL' or raw['tags']['SPELL_SCHOOL'] != 4):
        raise TargetValidationError('Past Shaman Nature reference does not match its full union')

    # Membership comes from the pinned inventory. Missing implementations
    # stay eligible and fail explicitly if selected by a transformation.
    original = registry.pool(amber_past_minions.POOL, context)
    members = tuple(m for m in original.members if registry.pool_card(m.card_id).metadata.rarity == Rarity.LEGENDARY)
    if ([m.card_id for m in members] != sorted(reference['candidate_ids']) or
            any(m.weight != 1 for m in members)):
        raise TargetValidationError('Past Legendary identities or weights changed')
    included = set(reference['candidate_ids'])
    exclusions = tuple(cid for cid in original.excluded_card_ids if cid in included)
    legendary = PoolDefinition(LEGENDARY_POOL, POLICY + ':legendary', context.target_id, context.mode,
                               members, exclusions, complete=True)
    spells = PoolDefinition(SHAMAN_NATURE_PAST_POOL, POLICY, context.target_id, context.mode,
                            tuple(PoolMember(cid) for cid in ids), complete=True)
    card = CardDefinition(WAVE, raw['name'], CardType.SPELL, cost=raw['cost'], on_play=BODY,
                          spell_school=SpellSchool.NATURE, metadata=metadata_from_record(raw))
    registry.register_behavior(BODY, lambda c: _wave(registry, c))
    registry.register_card(card)
    registry.register_pool_card(PoolCard.from_definition(card))
    for pool, source, hero, query, validation in (
        (legendary, WAVE, None, LEGENDARY_BOARD_QUERY, 'selected_transform'),
        (spells, WO, CardClass.SHAMAN, QUERIES[WO], 'all_candidates'),
    ):
        registry.register_pool(pool)
        registry.register_generation_scope(GenerationScope(
            POLICY + ':' + source + ':' + context.target_id, pool.id, context.target_id, context.mode,
            source, hero, query, pool_digest(pool), definition_validation=validation))
    actual = resolve_candidates(registry, context, spells.id, QUERIES[WO], current_class=CardClass.SHAMAN,
                                source_card_id=WO, exclude_source_by_rule=True)
    if actual != spells.members:
        raise TargetValidationError('Wo lost part of the Shaman Nature inventory')
