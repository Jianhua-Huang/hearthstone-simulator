"""Pure conditional intrinsic price stage, before physical local attachments.

Each finite policy retains its complete original history or zone operand.
It neither writes an entity cache nor allocates or consumes a cost source.
"""
from copy import deepcopy
from dataclasses import replace

from .model import (CardType, IntrinsicCostOperationFact, IntrinsicCostSpec,
                    IntrinsicCostStageFact, OwnerTurnQueryBoundaryFact, PlayedTypeQuery, PreviousOwnerTurnMatch, HeroHealedTurnMatch, CurrentDeckCountMatch, PermanentManaMatch, HandOtherClassMatch,
                    CostPresenceMatch, PRESENCE_COST_CONDITIONS, DeckShuffleCostMatch, LocationUseCostMatch, CardDiscoveredTurnMatch, HeldOpponentCopyMatch, PreviousOwnerSpellCastMatch)
from .owner_turns import (query_for_definition, query_previous_owner_turn,
                          share_tribes, validate_accepted_prefix, validate_face,
                          validate_history)


from .deck_shuffles import intrinsic_amount

PROFILE = 'cost.intrinsic.before-local-v1'


# One ordered mapping for declaration checks, live quotes and retained history.
# Each family still owns the rule and validation of its original operand.
from . import (
    board_minion_costs, hand_count_costs, hero_missing_health_costs,
    player_spell_count_costs, player_hero_power_count_costs, player_spell_mana_costs,
    minion_death_costs, player_overload_costs, player_played_class_costs,
    hero_health_change_costs, player_draw_count_costs, player_weapon_attack_costs,
    player_armor_costs, player_summon_count_costs, player_elemental_streak_costs,
    player_corpse_spend_costs, hero_damage_taken_costs, spell_damage_costs,
    character_attack_costs,
)

_QUANTITY_RULES = (
    ('board_minion_cost', 'board_minions', board_minion_costs),
    ('hand_count_cost', 'hand_cards', hand_count_costs),
    ('hero_missing_health_cost', 'hero_missing_health', hero_missing_health_costs),
    ('player_spell_count_cost', 'player_spells', player_spell_count_costs),
    ('player_hero_power_count_cost', 'player_hero_powers', player_hero_power_count_costs),
    ('player_spell_mana_cost', 'player_spell_mana', player_spell_mana_costs),
    ('minion_death_cost', 'minion_deaths', minion_death_costs),
    ('player_overload_cost', 'player_overload', player_overload_costs),
    ('player_played_class_cost', 'player_played_class', player_played_class_costs),
    ('hero_health_change_cost', 'hero_health_changes', hero_health_change_costs),
    ('player_draw_count_cost', 'player_draws', player_draw_count_costs),
    ('player_weapon_attack_cost', 'weapon_attack', player_weapon_attack_costs),
    ('player_armor_cost', 'player_armor', player_armor_costs),
    ('player_summon_count_cost', 'player_summons', player_summon_count_costs),
    ('player_elemental_streak_cost', 'player_elemental_streak', player_elemental_streak_costs),
    ('player_corpse_spend_cost', 'player_corpses', player_corpse_spend_costs),
    ('hero_damage_taken_cost', 'hero_damage_taken', hero_damage_taken_costs),
    ('player_spell_damage_cost', 'player_spell_damage', spell_damage_costs),
    ('player_character_attack_cost', 'player_character_attacks', character_attack_costs),
)


def _retained_quantities(fact):
    return {field: value for _, field, _ in _QUANTITY_RULES
            if (value := getattr(fact, field)) is not None}


def validate_definition_intrinsics(definition):
    from .previous_turn_spell_costs import validate_definition as validate_previous_cast_price
    validate_previous_cast_price(definition)
    from .held_opponent_copies import validate_definition as validate_held_copies
    validate_held_copies(definition)
    if type(definition.pay_health_if_hero_healed)is not bool:raise ValueError('Conditional health payment requires bool')
    if definition.pay_health_if_hero_healed:
        if definition.cost_payment.value!='mana' or definition.intrinsic_costs!=(IntrinsicCostSpec(
                condition='hero_healed_this_turn',history_profile_id='healing.hero-this-turn-v1'),):
            raise ValueError('Conditional health payment requires the sole original hero-healed fact without amount changes')
    declared = set()
    for name, _, family in _QUANTITY_RULES:
        if getattr(definition, name) is not None:
            declared.add(name)
            family.validate_definition(definition)
    if definition.intrinsic_costs and definition.intrinsic_costs[0].condition in ('own_deck_shuffle_count','own_location_use_count'):
        if definition.kind != CardType.MINION or len(definition.intrinsic_costs) != 1 or declared:
            raise ValueError('Shuffle pricing requires one independent ordinary Minion formula')
    rules = definition.intrinsic_costs
    if type(rules) is not tuple or any(type(r) is not IntrinsicCostSpec for r in rules):
        raise ValueError('Intrinsic costs require complete immutable declarations')
    for rule in rules:
        rule.__post_init__()
    allowed_kinds=(CardType.MINION,CardType.WEAPON,CardType.LOCATION) if rules and rules[0].condition=='controlled_card' else (CardType.MINION,CardType.SPELL)
    if rules and (definition.kind not in allowed_kinds
                  or not definition.hand_playable):
        raise ValueError('Previous-owner intrinsic costs require a physical Minion or Spell')
    if len({rule.condition for rule in rules}) > 1:
        raise ValueError('Mixed intrinsic history conditions require a real reviewed source')
    if rules and rules[0].condition in ('current_deck_count', 'permanent_mana_at_least', 'hand_other_class'):
        expected_kind = CardType.MINION if rules[0].history_profile_id == 'deck.current-count-as-cost-v1' else CardType.SPELL
        if expected_kind == CardType.MINION:
            from .stat_relations import validate_ordinary_face
            validate_ordinary_face(definition)
        if definition.kind != expected_kind or len(rules) != 1 or declared:
            raise ValueError('Current deck price requires one physical Spell discount without other intrinsic formulas')
    if rules and rules[0].condition == 'hero_healed_this_turn' and definition.kind != CardType.MINION:
        raise ValueError('Hero-healed intrinsic condition requires an ordinary physical Minion')
    if rules and rules[0].condition == 'card_discovered_this_turn':
        if (definition.kind != CardType.SPELL or len(rules) != 1 or
                declared):
            raise ValueError('Discovery price requires one independent physical Spell rule')
    if rules and rules[0].condition in PRESENCE_COST_CONDITIONS:
        from .stat_relations import validate_ordinary_face
        expected_kind = CardType.SPELL if rules[0].condition in ('hand_edge', 'controlled_legendary') else CardType.MINION
        allowed_kinds=(CardType.MINION,CardType.WEAPON,CardType.LOCATION) if rules[0].condition=='controlled_card' else (expected_kind,)
        if definition.kind not in allowed_kinds or len(rules) != 1:
            raise ValueError('Presence condition requires one ordinary physical Minion rule')
        if definition.kind == CardType.MINION: validate_ordinary_face(definition)
    if rules and rules[0].condition == 'hero_healed_this_turn':
        from .stat_relations import validate_ordinary_face
        validate_ordinary_face(definition)
    if declared and rules and rules[0].condition in ('previous_owner_turn_elemental', 'hero_healed_this_turn'):
        from .crafted_faces import native_death_heal_price
        # The actual Nefarius pool can pair a death-count Dragon with a
        # hero-healed Undead. Keep the existing death stage followed by the
        # ordinary zero assignment; neither formula is folded into a cache.
        if declared != {'minion_death_cost'} or not native_death_heal_price(
                definition.id, definition.kind, rules, definition.minion_death_cost):
            raise ValueError('Multiple intrinsic formulas require a real reviewed source')


def _capture_current_deck_match(state, registry, player_id, rule):
    """Retain the full original physical inventory; no mutable count cache."""
    from .deck_conditions import DeckCountCondition, matches_deck_condition
    from .model import Zone
    rule.__post_init__()
    condition = DeckCountCondition(rule.card_count, rule.comparison)
    matched = matches_deck_condition(state, registry, player_id, condition)
    deck = tuple(state.players[player_id].deck)
    for eid in deck:
        entity = state.entities[eid]
        if entity.id != eid or entity.zone != Zone.DECK or entity.controller != player_id:
            raise ValueError('Deck-count price inventory differs from its physical zone/controller')
        if registry.card(entity.card_id).kind != entity.kind:
            raise ValueError('Deck-count price contains an unknown or inconsistent physical definition')
    return CurrentDeckCountMatch(player_id, state.turn, state.action_number,
        state.next_entity_id, deck, rule.card_count, rule.comparison, matched)


def _condition_query(definition):
    """One finite source query; the original same-subject policy stays unchanged."""
    if definition.intrinsic_costs[0].condition == 'previous_owner_turn_elemental':
        return PlayedTypeQuery(CardType.MINION, ('elemental',))
    if definition.intrinsic_costs[0].condition == 'hero_healed_this_turn':
        raise ValueError('Hero-healed condition uses its actual target history')
    return query_for_definition(definition)


def capture_intrinsic_stage(state, registry, player_id, card_id, base_cost, *, source_id=None):
    from .runtime_queries import audit_query_inputs
    definition = registry.card(card_id)
    quantities = {}
    for name, field, family in _QUANTITY_RULES:
        if getattr(definition, name) is None:
            continue
        args = (state, registry, player_id, definition, base_cost)
        quantities[field] = (family.capture(*args, subject_id=source_id)
                             if family is hand_count_costs else family.capture(*args))
    return _capture_stage(state, registry, player_id, card_id, base_cost, quantities,
                          source_id=source_id, _audit_history=audit_query_inputs(registry))


def _condition_fact(state, registry, player_id, definition, boundary, source_id, retained):
    """Use verified frozen inputs for zones that cannot be reconstructed from later state.

    Previous-turn type and healing queries are deliberately recomputed against
    the original history prefix, even when a retained match is available.
    """
    rule = definition.intrinsic_costs[0]
    condition = rule.condition
    if condition in ('previous_owner_turn_type', 'previous_owner_turn_elemental'):
        return query_previous_owner_turn(state, player_id, _condition_query(definition))
    if condition == 'hero_healed_this_turn':
        from .healing_history import capture_hero_healed_turn
        return capture_hero_healed_turn(state, player_id)
    if retained is not None:
        return retained
    if condition == 'previous_owner_turn_spell_cast':
        from .previous_turn_spell_costs import capture
        return capture(state, registry, player_id, boundary)
    if condition == 'held_opponent_copy':
        from .held_opponent_copies import capture_cost
        return capture_cost(state, registry, player_id, source_id)
    if condition == 'card_discovered_this_turn':
        from .card_discoveries import capture_turn_match
        return capture_turn_match(state, player_id)
    if condition == 'own_location_use_count':
        from .location_uses import capture_cost
        return capture_cost(state, player_id)
    if condition == 'own_deck_shuffle_count':
        from .deck_shuffles import capture_cost
        return capture_cost(state, player_id)
    if condition in PRESENCE_COST_CONDITIONS:
        from .cost_presence import capture
        return capture(state, registry, player_id, condition, source_id, card_ids=rule.card_ids)
    if condition == 'hand_other_class':
        from .hand_conditions import capture_hand_other_class
        return capture_hand_other_class(state, registry, player_id)
    if condition == 'permanent_mana_at_least':
        return PermanentManaMatch(player_id, state.turn, state.action_number,
                                  state.players[player_id].max_mana, rule.mana_crystals)
    if condition == 'current_deck_count':
        return _capture_current_deck_match(state, registry, player_id, rule)
    raise ValueError('Unsupported intrinsic cost condition')


def _capture_stage(state, registry, player_id, card_id, base_cost, quantities, *,
                   source_id=None, retained=None, current_kindred=None, _audit_history=True):
    """Capture the declaration once, using live or already verified historical inputs."""
    definition = registry.card(card_id)
    validate_definition_intrinsics(definition)
    if _audit_history:
        validate_history(state, registry)
    boundary = OwnerTurnQueryBoundaryFact(state.turn, state.action_number,
        state.status, len(state.owner_turn_history), len(state.play_history),
        state.owner_turn_history[-1] if state.owner_turn_history else None,
        None if state.opening is None else state.opening.stage,
        None if state.opening is None else state.opening.first_player)
    conditions = ()
    if definition.intrinsic_costs:
        conditions = (_condition_fact(state, registry, player_id, definition, boundary, source_id, retained),)
    count = next(iter(quantities.values()), None)
    amount, operations = base_cost if count is None else count.after, []
    from .kindred import sources as kindred_sources
    profile=registry.kindred_profiles.get(card_id)
    kindreds=(kindred_sources(state,registry,player_id)if current_kindred is None else current_kindred)if profile is not None and profile.mode=='cost'else()
    for index, rule in enumerate(definition.intrinsic_costs):
        matched = conditions[0].matched
        after=amount
        if matched:
            for _ in range(2 if kindreds else 1):after=intrinsic_amount(after,rule,conditions[0])
        operations.append(IntrinsicCostOperationFact(index, rule, 0, matched, amount, after))
        amount = after
    return IntrinsicCostStageFact(PROFILE, player_id, card_id, definition.kind,
        definition.cost, base_cost, amount, boundary, definition.intrinsic_costs,
        conditions, tuple(operations), kindred_sources=kindreds, **quantities)


def validate_intrinsic_stage_fact(registry, fact):
    """Replay all saved true/false rows and ordered operations, without live quotes."""
    if type(fact) is not IntrinsicCostStageFact:
        raise ValueError('Cost quote requires its complete intrinsic stage')
    fact.__post_init__()
    definition = registry.card(fact.card_id)
    validate_definition_intrinsics(definition)
    from .kindred import validate_sources
    validate_sources(registry,fact.kindred_sources)
    profile=registry.kindred_profiles.get(fact.card_id)
    if fact.kindred_sources and(profile is None or profile.mode!='cost'):
        raise ValueError('Intrinsic repeat sources have no native Kindred cost declaration')
    quantities = _retained_quantities(fact)
    for name, field, family in _QUANTITY_RULES:
        operand = quantities.get(field)
        # Unexpected saved operands must be rejected even without a declaration.
        if operand is None and getattr(definition, name) is None:
            continue
        if family is hand_count_costs:
            family.validate_fact(definition, operand, registry)
        else:
            family.validate_fact(registry, definition, operand)
    if (fact.kind, fact.printed_cost, fact.rules) != (definition.kind, definition.cost, definition.intrinsic_costs):
        raise ValueError('Frozen intrinsic stage differs from its pinned declaration')
    if fact.rules and fact.rules[0].condition == 'previous_owner_turn_spell_cast':
        from .previous_turn_spell_costs import validate_match as validate_previous_cast_match
        validate_previous_cast_match(fact.condition_facts[0],registry)
    elif fact.rules and fact.rules[0].condition == 'held_opponent_copy':
        # Typed shape, independent declaration and exact original window are
        # checked above. Live history qualification is checked by validate_match
        # in validate_accepted_intrinsic_prefix, never an owner-turn query.
        fact.condition_facts[0].__post_init__()
    elif fact.rules and fact.rules[0].condition == 'own_location_use_count':
        from .location_uses import validate_cost_match
        validate_cost_match(fact.condition_facts[0],registry)
    elif fact.rules and fact.rules[0].condition == 'own_deck_shuffle_count':
        fact.condition_facts[0].__post_init__()
    elif fact.rules and fact.rules[0].condition in PRESENCE_COST_CONDITIONS:
        from .cost_presence import validate_match
        validate_match(fact.condition_facts[0],registry)
    elif fact.rules and fact.rules[0].condition == 'current_deck_count':
        condition = fact.condition_facts[0]
        if (condition.card_count, condition.comparison) != (definition.intrinsic_costs[0].card_count, definition.intrinsic_costs[0].comparison):
            raise ValueError('Frozen current deck condition changed its printed threshold')
    elif fact.rules and fact.rules[0].condition == 'hand_other_class':
        from .hand_conditions import validate_hand_other_class_match
        validate_hand_other_class_match(fact.condition_facts[0],registry)
    elif fact.rules and fact.rules[0].condition == 'permanent_mana_at_least':
        if fact.condition_facts[0].threshold != definition.intrinsic_costs[0].mana_crystals:
            raise ValueError('Frozen permanent mana condition changed its printed threshold')
    elif fact.rules and fact.rules[0].condition == 'card_discovered_this_turn':
        from .card_discoveries import validate_turn_match
        validate_turn_match(fact.condition_facts[0], registry)
    elif fact.rules and fact.rules[0].condition == 'hero_healed_this_turn':
        from .healing_history import validate_hero_healed_match
        validate_hero_healed_match(fact.condition_facts[0], registry)
    elif fact.rules:
        condition = fact.condition_facts[0]
        if condition.query != _condition_query(definition):
            raise ValueError('Frozen intrinsic condition changed its printed subject')
        # Validate every row, including later unknown/false rows after a true one.
        expected = []
        if condition.query.kind == CardType.MINION and condition.query.tribes is None:
            raise ValueError('Intrinsic subject has unknown Minion tribes')
        for row in condition.rows:
            validate_face(row.face, registry)
            if condition.query.kind == CardType.MINION:
                tribes = None if row.face.metadata is None else row.face.metadata.tribes
                expected.append(share_tribes(condition.query.tribes, tribes))
            else:
                expected.append(condition.query.spell_school is not None
                                and condition.query.spell_school == row.face.spell_school)
        if tuple(expected) != tuple(row.matched for row in condition.rows):
            raise ValueError('Frozen intrinsic relation changed a complete true/false row')
        if any(expected) != condition.matched:
            raise ValueError('Frozen intrinsic aggregate differs from its complete relation')
    count = next(iter(quantities.values()), None)
    amount = fact.base_cost if count is None else count.after
    for index, operation in enumerate(fact.operations):
        rule = fact.rules[index]
        matched = fact.condition_facts[operation.condition_index].matched
        after=amount
        if matched:
            for _ in range(2 if fact.kindred_sources else 1):after=intrinsic_amount(after,rule,fact.condition_facts[operation.condition_index])
        if (operation.before, operation.after, operation.applied) != (amount, after, matched):
            raise ValueError('Frozen intrinsic operation differs from its complete condition or order')
        amount = after
    if amount != fact.amount:
        raise ValueError('Frozen intrinsic result differs from its ordered operations')


def validate_intrinsic_origin(fact, state, registry):
    validate_intrinsic_stage_fact(registry, fact)
    source_id = None if fact.hand_cards is None else fact.hand_cards.subject_id
    if fact.condition_facts and type(fact.condition_facts[0]) is CostPresenceMatch:
        source_id = fact.condition_facts[0].source_id
    if capture_intrinsic_stage(state, registry, fact.player_id, fact.card_id, fact.base_cost, source_id=source_id) != fact:
        raise ValueError('Intrinsic stage changed its complete original quotation window')


def validate_generated_quote_fact(registry, fact):
    from .model import GeneratedCostQuoteFact
    from .costs import apply_cost, matches_cost, matches_cost_contribution, is_final_floor, final_floor
    if type(fact) is not GeneratedCostQuoteFact:
        raise ValueError('Expected a complete generated quote fact')
    fact.__post_init__()
    validate_intrinsic_stage_fact(registry, fact.intrinsic)
    value = fact.quote_input
    definition = registry.card(value.card_id)
    native_numbers = definition.kind == CardType.SPELL and value.card_id in registry.remaining_mana_numbers_profiles
    expected_base = max(1, value.mana_numbers) if native_numbers and value.mana_numbers is not None else definition.cost
    if (not definition.hand_playable or definition.kind != value.kind or value.base_cost != expected_base or
            native_numbers != (value.mana_numbers is not None)):
        raise ValueError('Generated quote changed its pinned printed base')
    from .costs import intrinsic_payment
    amount, payment = fact.intrinsic.amount, intrinsic_payment(definition,fact.intrinsic)
    if value.initial_cost is not None:
        spec = value.initial_cost
        if not matches_cost(spec, definition):
            raise ValueError('Generated initial cost does not match its printed subject')
        amount = apply_cost(amount, spec.delta, spec.set_to, spec.minimum)
        if spec.payment is not None: payment = spec.payment
    if (amount, payment) != (fact.local_amount, fact.local_payment):
        raise ValueError('Generated local result differs from its complete initial operation')
    for contribution in fact.contributions:
        if contribution.modifier is not None:
            spec = contribution.modifier.spec
        else:
            aura = contribution.ability.cost_aura
            from .costs import cost_aura_payer_matches
            if not cost_aura_payer_matches(aura.relation,contribution.player_id,value.player_id):
                raise ValueError('Generated aura relation changed its hypothetical payer')
            spec = aura.cost
        from .cost_polarities import validate_basis as validate_polarity_basis
        validate_polarity_basis(registry,contribution,fact.local_amount)
        if not matches_cost_contribution(registry, contribution, definition, None,complete_amount=fact.amount):
            raise ValueError('Generated external operation does not match its printed subject')
        if not is_final_floor(contribution):
            amount = apply_cost(amount, spec.delta, spec.set_to, spec.minimum)
        if spec.payment is not None: payment = spec.payment
    if (max(amount, value.minimum_cost, final_floor(fact.contributions)), payment) != (fact.amount, fact.payment):
        raise ValueError('Generated result differs from its complete ordered operations')


def validate_intrinsic_history_prefix(fact, state, registry, *, _within_cast_history_check=False):
    """Bind a saved query boundary to the retained timeline, allowing real progress.

    Full original payment/acceptance states separately authenticate capture.
    This compact check does not authenticate an unsigned archive's provenance.
    """
    validate_intrinsic_stage_fact(registry, fact)
    boundary = fact.boundary
    for source in fact.kindred_sources:
        if(source.id>=state.next_attachment_id or source.entered_order>=state.next_order or
                source.created_turn>boundary.turn or source.source_id not in state.entities):
            raise ValueError('Intrinsic Kindred source changed its original physical allocation prefix')
    if fact.board_minions is not None and (fact.board_minions.next_entity_id > state.next_entity_id or
            any(row.entity_id not in state.entities for board in fact.board_minions.boards for row in board)):
        raise ValueError('Board cost lost its original physical allocation prefix')
    if fact.board_minions is not None and fact.board_minions.next_attachment_id is not None:
        if fact.board_minions.next_attachment_id > state.next_attachment_id or any(
                change.source_id is not None and change.source_id not in state.entities
                for board in fact.board_minions.boards for row in board for change in row.tribe_changes or ()):
            raise ValueError('Board tribe cost lost its original physical allocation prefix')
    hand = fact.hand_cards
    if hand is not None and (hand.next_entity_id > state.next_entity_id or
            any(eid not in state.entities for ids in hand.hands for eid in ids) or
            (hand.subject_id is not None and hand.subject_id not in state.entities)):
        raise ValueError('Hand count lost its original physical allocation prefix')
    from .model import CoinHandCountCostFact
    if type(hand) is CoinHandCountCostFact and any(ref.zone_epoch > state.entities[ref.entity_id].zone_epoch
            for rows in hand.faces for ref in rows):
        raise ValueError('Coin price contains a future original hand residence')
    hero = fact.hero_missing_health
    if hero is not None and (hero.next_entity_id > state.next_entity_id or hero.hero_id not in state.entities):
        raise ValueError('Hero price lost its original physical allocation prefix')
    if hero is not None:
        retained = state.entities[hero.hero_id]
        # Hero replacement retains the old physical hero, with its original face
        # and ownership. Health/stat changes may progress; heroes cannot transform
        # or change control through the minion-only lifecycle operations.
        if (retained.kind, retained.owner, retained.controller, retained.card_id) != (
                CardType.HERO, hero.player_id, hero.player_id, hero.hero_card_id):
            raise ValueError('Hero price borrowed another physical hero or changed its retained identity')
    quantities = _retained_quantities(fact)
    for _, field, family in _QUANTITY_RULES:
        if field not in quantities or family in (board_minion_costs, hand_count_costs, hero_missing_health_costs):
            continue  # Physical zone and hero references were checked above.
        if family is player_spell_count_costs:
            family.validate_prefix(quantities[field], state, registry,
                                   _within_cast_history_check=_within_cast_history_check)
        else:
            family.validate_prefix(quantities[field], state, registry)
    if fact.condition_facts and type(fact.condition_facts[0]) is PreviousOwnerSpellCastMatch:
        from .previous_turn_spell_costs import validate_prefix as validate_previous_cast_prefix
        validate_previous_cast_prefix(fact.condition_facts[0],state,registry,_within_cast_history_check=_within_cast_history_check)
    if (boundary.owner_history_length > len(state.owner_turn_history)
            or boundary.play_history_length > len(state.play_history)
            or boundary.action > state.action_number or boundary.turn > state.turn):
        raise ValueError('Intrinsic quotation lost its complete history prefix')
    if fact.condition_facts and type(fact.condition_facts[0]) is CurrentDeckCountMatch:
        condition = fact.condition_facts[0]
        if condition.next_entity_id > state.next_entity_id or any(eid not in state.entities for eid in condition.deck):
            raise ValueError('Current deck price lost its original physical allocation prefix')
    if fact.condition_facts and type(fact.condition_facts[0]) is HandOtherClassMatch:
        from .hand_conditions import validate_hand_other_class_prefix
        validate_hand_other_class_prefix(fact.condition_facts[0],state,registry)
    if fact.condition_facts and type(fact.condition_facts[0]) is CostPresenceMatch:
        from .cost_presence import validate_prefix
        validate_prefix(fact.condition_facts[0],state,registry)
    if fact.condition_facts and type(fact.condition_facts[0]) is HeldOpponentCopyMatch:
        from .held_opponent_copies import validate_match
        validate_match(fact.condition_facts[0], state, registry)
    # This retained-history projection is consumed only by the pure validators
    # below. Every field we rewrite gets its own list/value; the other (often
    # large) inventories are read, never modified or passed to card callbacks.
    before = replace(state)
    if fact.condition_facts and type(fact.condition_facts[0]) is CardDiscoveredTurnMatch:
        from .card_discoveries import validate_turn_prefix
        condition = fact.condition_facts[0]
        validate_turn_prefix(condition, state, registry)
        before.card_discovery_history = list(condition.records)
    if fact.condition_facts and type(fact.condition_facts[0]) is LocationUseCostMatch:
        from .location_uses import validate_cost_prefix as validate_location_prefix
        condition=fact.condition_facts[0];validate_location_prefix(condition,state,registry)
        before.location_use_history=list(condition.records)
    if fact.condition_facts and type(fact.condition_facts[0]) is DeckShuffleCostMatch:
        from .deck_shuffles import validate_cost_prefix
        condition=fact.condition_facts[0];validate_cost_prefix(condition,state,registry)
        before.deck_shuffle_history=list(condition.records)
    if fact.condition_facts and type(fact.condition_facts[0]) is HeroHealedTurnMatch:
        from .healing_history import validate_hero_healed_prefix
        condition = fact.condition_facts[0]
        validate_hero_healed_prefix(condition, state, registry)
        before.healing_history = list(condition.records)
        before.next_healing_id = condition.next_healing_id
    before.turn, before.action_number, before.status = boundary.turn, boundary.action, boundary.status
    before.owner_turn_history = before.owner_turn_history[:boundary.owner_history_length]
    before.play_history = before.play_history[:boundary.play_history_length]
    if before.owner_turn_history:
        before.owner_turn_history[-1] = boundary.last_owner_turn
        before.active_player = boundary.last_owner_turn.player_id
    if boundary.opening_stage is None:
        if before.opening is not None:
            raise ValueError('Intrinsic scenario quotation invented an opening origin')
    else:
        if before.opening is None or before.opening.first_player != boundary.opening_first_player:
            raise ValueError('Intrinsic quotation changed its original opening identity')
        before.opening = replace(before.opening, stage=boundary.opening_stage,
            starting_hands=before.opening.starting_hands if boundary.opening_stage == 'complete' else None)
    validate_accepted_prefix(before, state, registry)
    # validate_accepted_prefix above checked both complete histories.
    selected = fact.condition_facts[0] if fact.condition_facts else None
    expected = _capture_stage(before, registry, fact.player_id, fact.card_id, fact.base_cost,
                              quantities, retained=selected, current_kindred=fact.kindred_sources,
                              _audit_history=False)
    if expected != fact:
        raise ValueError('Intrinsic relation differs from its complete captured history prefix')
    # A closed selected interval cannot receive additional later hand submissions.
    if type(selected) is PreviousOwnerTurnMatch and selected.owner_turn is not None:
        current_faces = tuple(play.played_face for play in state.play_history
            if (play.played_face.owner_turn_id, play.player_id, play.kind) ==
               (selected.owner_turn.id, fact.player_id, selected.query.kind))
        if current_faces != tuple(row.face for row in selected.rows):
            raise ValueError('Intrinsic closed interval lost a complete submitted-face row')
