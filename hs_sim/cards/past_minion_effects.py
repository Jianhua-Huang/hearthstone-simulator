"""Shared installation and physical effects of historic minion printings."""
from dataclasses import replace

from hs_sim.engine.effects import CopyMinion
from hs_sim.engine.model import BoardPresenceReference, CardDefinition, CardType, Keyword
from hs_sim.engine.pools import PoolCard
from hs_sim.engine.sacrifice import BuffCapturedMinion, GrantCapturedKeyword, MinionReference
from hs_sim.engine.summon_quantities import SummonByCard, SummonCause, SummonEntryMaterial
from .attack_followup_cards import living_source
from .metadata import metadata_from_record


def install(registry, row, **fields):
    cid = row['id']
    tags = row['tags']
    keywords = tuple(k for k in Keyword if k != Keyword.CASTS_WHEN_DRAWN and
                     (tags.get(k.name) or (k == Keyword.CORRUPTED and tags.get('CORRUPTED_CARD'))))
    cost = row['cost'] if row['cost'] is not None else registry.pool_card(cid).cost
    card = CardDefinition(cid, row['name'], CardType.MINION, cost=cost, attack=row['attack'] or 0,
                          health=row['health'], keywords=keywords, metadata=metadata_from_record(row), **fields)
    registry.register_card(card)
    if cid not in registry.pool_cards:
        registry.register_pool_card(PoolCard.from_definition(card))


def shared_printings(registry, rows, printings):
    for cid, core in printings.items():
        row = rows[cid]
        registry.register_card(replace(registry.card(core), id=cid, metadata=metadata_from_record(row),
                                       keywords=registry.pool_card(cid).keywords))


def summon(c, cid, count=1, *, enemy=False, position=None):
    player = 3-c.player_id if enemy else c.player_id
    cause = SummonCause.capture(c)
    return tuple(SummonByCard(player, (SummonEntryMaterial(cid),), cause, position=position) for _ in range(count))


def grow(c, attack=0, health=0, keyword=None):
    if not living_source(c):
        return ()
    ref = MinionReference.capture(c.source)
    stats = (BuffCapturedMinion(ref, attack, health, c.source_id),) if attack or health else ()
    return (*stats, GrantCapturedKeyword(ref, keyword, c.source_id)) if keyword else stats


def copy_self(c, count):
    if not count or not living_source(c):
        return ()
    ref = BoardPresenceReference.capture(c.state, c.source_id)
    return tuple(CopyMinion(ref, c.player_id, cause=SummonCause.capture(c)) for _ in range(count))
