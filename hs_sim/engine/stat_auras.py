"""Existing minion stat declarations and printed damaged-source weapon auras.

The weapon profile uses the carrier's current controller and current damage.
Attachment source IDs are provenance; no permanent weapon modifier is created.
"""
from collections import Counter

from .lifecycle import active_abilities, refresh_entity
from .model import AuraSpec, CardType, Zone, _int


def validate_definition(card):
    # Preserve the original unconditional minion declaration guards.
    if not isinstance(card.auras, tuple):
        raise ValueError(f'card {card.id} auras must be a tuple')
    for aura in card.auras:
        if not isinstance(aura, AuraSpec):
            raise ValueError(f'card {card.id} auras must contain AuraSpec values')
        if type(aura.target) is not str:
            raise ValueError('Printed auras cannot bind a match-specific target')
        _int(aura.attack, 'aura attack')
        _int(aura.health, 'aura health', 0)
        if type(aura.include_self) is not bool:
            raise ValueError('aura include_self must be boolean')
        if type(aura.adjacent_only) is not bool or aura.adjacent_only and aura.include_self:
            raise ValueError('Adjacent aura requires a boolean and excludes its source')
        aura.__post_init__()
    if card.kind != CardType.MINION and card.auras:
        raise ValueError('Only minions support aura definitions')
    conditional = tuple(s for s in card.auras if s.condition != 'always' or s.tribes_any or s.card_ids)
    if conditional:
        from .stat_relations import validate_ordinary_face
        validate_ordinary_face(card)
        if len(set(conditional)) != len(conditional):
            raise ValueError('Duplicate printed conditional weapon aura')


def validate_carrier(registry, card_id, kind, abilities, components=()):
    rows = tuple(a for a in abilities if a.kind == 'aura')
    if not rows:
        return
    card = registry.card(card_id)
    native_conditional = any(s.condition != 'always' or s.tribes_any or s.card_ids for s in card.auras)
    conditional = tuple(a for a in rows if a.aura_condition != 'always' or a.aura_tribes_any or a.aura_card_ids)
    if not conditional and not native_conditional:
        return
    if kind != CardType.MINION or components:
        raise ValueError('Conditional weapon auras require non-composite minion carriers')
    validate_definition(card)
    from .stat_relations import validate_ordinary_face
    validate_ordinary_face(card)
    declared = Counter(card.auras)
    installed = Counter()
    for ability in rows:
        ability.__post_init__()
        if ability.origin == 'printed':
            spec = ability.aura_spec
            if spec not in declared:
                raise ValueError('Conditional weapon aura differs from its native declaration')
            installed[spec] += 1
            if installed[spec] > declared[spec]:
                raise ValueError('Duplicate native conditional weapon aura instance')


def matches_card_identity(entity, card_ids):
    """The existing player aura's current physical card-ID predicate."""
    return not card_ids or entity.card_id in card_ids


def aura_recipient(state, reference):
    """A departed minion cannot regain an old aura on a later board entry."""
    from .board_presence import resolve_board_presence
    target = resolve_board_presence(state, reference)
    if reference.presence_id >= state.next_order:
        raise ValueError('Targeted aura borrowed a future board presence')
    return target if target is not None and target.active else None


MINION_CARD_ZONES = (Zone.HAND, Zone.DECK, Zone.PLAY, Zone.BOARD)


def player_aura_targets(state, player, aura, *, registry=None):
    if aura.scope == 'active_board_totems':
        if registry is None:raise ValueError('Permanent Totem aura requires actual registered current tribes')
        from .tribes import has_any_tribe
        return tuple(state.entities[i] for i in player.board if state.entities[i].active and
            state.entities[i].kind == CardType.MINION and
            has_any_tribe(registry,state.entities[i],('totem',),basis='current'))
    if aura.scope == 'active_board':
        return tuple(state.entities[i] for i in player.board
            if state.entities[i].active and state.entities[i].kind == CardType.MINION and
            matches_card_identity(state.entities[i], aura.card_ids))
    return tuple(e for e in state.entities.values() if e.controller == player.id and
        e.kind == CardType.MINION and e.zone in MINION_CARD_ZONES and not e.starship_building and
        matches_card_identity(e, aura.card_ids))


def controlled_card_bonus(state, registry, entity):
    if entity.kind != CardType.MINION or entity.zone not in MINION_CARD_ZONES or entity.starship_building:
        return 0, 0
    auras = tuple(a for effect in state.players[entity.controller].player_effects
        for a in registry.player_effect(effect.spec_id).auras
        if a.scope == 'controlled_minion_cards' and matches_card_identity(entity, a.card_ids))
    return sum(a.attack for a in auras), sum(a.health for a in auras)


def refresh_stored_player_card_aura(state, registry, entity):
    """Publish a new stored card after local grants, before its first observer.

    The full ordinary refresh continues to own board sources and checkpoints.
    This small stored-card path neither emits events nor inserts checkpoints.
    """
    if entity.kind != CardType.MINION or entity.zone not in (Zone.HAND, Zone.DECK, Zone.PLAY):
        return
    all_auras = tuple((p.id, a) for p in state.players.values() for effect in p.player_effects
        for a in registry.player_effect(effect.spec_id).auras if a.scope == 'controlled_minion_cards')
    if not all_auras:
        return
    old_health, old_bonus = entity.health, entity.aura_health
    entity.aura_attack, entity.aura_health = controlled_card_bonus(state, registry, entity)
    if entity.aura_health < old_bonus:
        entity.damage = max(0, entity.max_health - old_health)
    refresh_entity(entity)


def weapon_bonuses(state, *, include_dying=False):
    """Pure contributions from physical active board carriers to current slots."""
    bonuses = {}
    for player in state.players.values():
        if player.weapon_id is None:
            continue
        weapon = state.entities[player.weapon_id]
        if weapon.kind != CardType.WEAPON or weapon.zone != Zone.WEAPON:
            continue
        amount = 0
        for source_id in player.board:
            source = state.entities[source_id]
            if (source.kind != CardType.MINION or not source.active or
                    not include_dying and (source.health <= 0 or source.doomed)):
                continue
            amount += sum(a.attack for a in active_abilities(source, 'aura')
                          if a.aura_target == 'friendly_weapon' and
                          (a.aura_condition != 'self_damaged' or source.damage > 0) and
                          matches_card_identity(weapon, a.aura_card_ids))
        bonuses[weapon.id] = amount
    return bonuses


def refresh_weapon_auras(state, *, include_dying=False):
    """Normalize weapon contributions without selecting old minion aura sources.

Used after settled health clamps and before event contexts freeze. Clearing old
weapon caches also removes a contribution after unequipping or source removal.
Only a changed weapon contribution updates the active hero; original keyword,
wear, attack-use and prepared-combat policies remain with equipment/combat.
"""
    bonuses = weapon_bonuses(state, include_dying=include_dying)
    changed = False
    for entity in state.entities.values():
        if entity.kind == CardType.WEAPON:
            amount = bonuses.get(entity.id, 0)
            if entity.aura_attack != amount:
                entity.aura_attack = amount
                refresh_entity(entity)
                changed = True
    if changed:
        player = state.players[state.active_player]
        hero = state.entities[player.hero_id]
        weapon = state.entities.get(player.weapon_id)
        hero.weapon_attack = weapon.attack if weapon is not None and weapon.durability > 0 and not weapon.doomed else 0
        refresh_entity(hero)


def hero_bonuses(state, *, include_dying=False):
    bonuses={p.hero_id:0 for p in state.players.values()}
    player=state.players[state.active_player]
    for eid in player.board:
        source=state.entities[eid]
        if (source.kind!=CardType.MINION or not source.active or
                not include_dying and(source.health<=0 or source.doomed)):continue
        bonuses[player.hero_id]+=sum(a.attack for a in active_abilities(source,'aura')
            if a.aura_target=='friendly_hero'and a.aura_condition=='controller_turn')
    return bonuses


def refresh_hero_auras(state, *, include_dying=False):
    bonuses=hero_bonuses(state,include_dying=include_dying)
    for entity in state.entities.values():
        if entity.kind==CardType.HERO and entity.aura_attack!=bonuses.get(entity.id,0):
            entity.aura_attack=bonuses.get(entity.id,0);refresh_entity(entity)
