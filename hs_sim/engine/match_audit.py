"""Full match checks for restore, explicit audits and diagnostic action boundaries.

Keep the validation order stable: setup, live records, pending work, committed
history, player information and finally derived values. Release actions use
the same resolution rules without invoking this diagnostic pass.
"""
from .continuations import validate_frame
from .hand_capacity import hand_capacity
from .model import CardType, validate_invariants
from .opening import validate_opening_boundary
from .pools import GenerationContext
from .resolver import Resolution
from .resources import mana_balance


def assert_stable(game):
    _setup(game)
    validate_invariants(game._state, game.registry)
    _card_state(game)
    _play_windows(game)
    validate_frame(game, native=game._resolving and game.runtime_audits)
    _combat_history(game)
    _summon_history(game)
    _spell_history(game)
    _settled_windows(game)
    deferred = game._frame is not None and game._frame.death_deferrals > 0
    _turn_boundaries(game)
    game._information.validate(game)
    _published_events(game)
    _settled_entities(game, deferred)
    _player_zones(game)
    _derived_values(game, deferred)


def _setup(game):
    from . import (natural_turn_end, controlled_turns, tourists, deck_size_rules, fabled_decks,
                   modular_decks, sideboards, void_decks, excavate)

    natural_turn_end.validate_boundary(game)
    controlled_turns.validate_boundary(game)
    if game._match_setup is not None and game._match_setup.board_id != game._state.board_id:
        raise ValueError('Game board differs from its fixed constructed match setup')
    tourists.validate_boundary(game)
    deck_size_rules.validate_boundary(game)
    fabled_decks.validate_boundary(game)
    modular_decks.validate_boundary(game)
    sideboards.validate_boundary(game)
    void_decks.validate_boundary(game)
    excavate.validate_context(game)
    if game._generation_context is not None:
        from .starting_generation import validate_context as validate_generation_context
        validate_generation_context(game._generation_context, game._state)
    if game._match_setup is not None and game._generation_context != GenerationContext(
            game._match_setup.policy.target_id, game._match_setup.policy.mode,
            tuple(deck.cards for deck in game._match_setup.decks)):
        raise ValueError('Generation context differs from the constructed match target/mode')


def _card_state(game):
    from . import (card_discoveries, discovery_delivery, hand_mirrors, held_battlecry_forms,
                   stored_launch_forms, named_minion_boons, cost_presence, adjoining_spells,
                   composed_spells, composed_locations, suspicious_discoveries, sham_trials,
                   card_packs, coin_replacements, prison_playback, native_target_acceptance,
                   native_attack_targets, native_active_targets, native_hand_targets,
                   spell_target_groups, spell_mirrors, remaining_mana_numbers, infused_battlecries,
                   native_trigger_values, minion_ability_power, passive_objects, cost_polarities,
                   rotating_discovery_classes, next_spell_bonuses, next_spell_bodies,
                   colossal_reserves, scrambled_summons, mana_ranks, unidentified)

    card_discoveries.validate_boundary(game)
    discovery_delivery.validate_boundary(game)
    hand_mirrors.validate_game(game)
    held_battlecry_forms.validate_game(game)
    stored_launch_forms.validate_game(game)
    named_minion_boons.validate_game(game)
    cost_presence.validate_game(game)
    adjoining_spells.validate_game(game)
    composed_spells.validate_game(game)
    composed_locations.validate_game(game)
    suspicious_discoveries.validate_game(game)
    sham_trials.validate_game(game)
    card_packs.validate_game(game)
    coin_replacements.validate_boundary(game)
    prison_playback.validate_boundary(game)
    native_target_acceptance.validate_boundary(game)
    native_attack_targets.validate_boundary(game)
    native_active_targets.validate_boundary(game)
    native_hand_targets.validate_boundary(game)
    spell_target_groups.validate_boundary(game)
    spell_mirrors.validate_game(game)
    remaining_mana_numbers.validate_game(game)
    infused_battlecries.validate_game(game)
    native_trigger_values.validate_game(game)
    minion_ability_power.validate_game(game)
    passive_objects.validate_game(game)
    cost_polarities.validate_game(game)
    rotating_discovery_classes.validate_game(game)
    next_spell_bonuses.validate_game(game)
    next_spell_bodies.validate_game(game)
    colossal_reserves.validate_game(game)
    scrambled_summons.validate_boundary(game)
    mana_ranks.validate_state(game._state, game.registry)
    unidentified.validate_state(game._state, game.registry)


def _play_windows(game):
    from . import (choose_policies, body_conditions, owner_turns, kindred, paid_hand_acceptance,
                   hero_powers, battlecries, combos, combo_acceptance, deathrattles, end_turns,
                   whole_card_replay_state, shatter)

    choose_policies.boundary(game)
    body_conditions.validate_boundary(game)
    owner_turns.validate_boundary(game)
    kindred.validate_boundary(game)
    paid_hand_acceptance.validate_boundary(game)
    hero_powers.validate_boundary(game)
    battlecries.validate_boundary(game)
    combos.validate_boundary(game)
    combo_acceptance.validate_boundary(game)
    deathrattles.validate_boundary(game)
    end_turns.validate_boundary(game)
    whole_card_replay_state.validate_boundary(game)
    shatter.validate_boundary(game)


def _combat_history(game):
    from . import (resources, equipment, zones, invoke, jade, cthun, hero_attack_history,
                   attack_substitution, resource_operations, overload_history, hero_health_history,
                   armor_gains, hero_attack_gains, armor_consumption, recruit_stat_groups, rituals,
                   armor_summon_rewards, health_history, deck_shuffles, location_uses, discard_history)
    from .character_attacks import validate_boundary as validate_character_attacks

    resources.validate_mana_consumption_events(game._state, game._events)
    equipment.validate_weapon_transfer_events(game._state, game.registry, game._events)
    zones.validate_stored_destruction_events(game._state, game.registry, game._events)
    invoke.validate_events(game._state, game.registry, game._events)
    jade.validate_events(game._state, game._events)
    cthun.validate_events(game._state, game._events)
    hero_attack_history.validate_boundary(game)
    validate_character_attacks(game)
    attack_substitution.validate_boundary(game)
    resource_operations.validate_boundary(game)
    resources.validate_corpse_boundary(game)
    overload_history.validate_boundary(game)
    hero_health_history.validate_boundary(game)
    armor_gains.validate_boundary(game)
    hero_attack_gains.validate_boundary(game)
    armor_consumption.validate_events(game._state, game.registry, game._events)
    recruit_stat_groups.validate_boundary(game)
    rituals.validate_boundary(game)
    armor_summon_rewards.validate_boundary(game)
    health_history.validate_boundary(game)
    deck_shuffles.validate_boundary(game)
    location_uses.validate_boundary(game)
    discard_history.validate_boundary(game)


def _summon_history(game):
    from . import (successful_summons, summon_quantities, nythendra_reform, overdraw_returns,
                   quest_hand_rewards, minion_base_programs, fixed_reward_splits, pool_summons,
                   minion_families, ordered_group_batches, discovery_summons, hand_choice_followups,
                   temporary_hands, future_hand_returns, future_minions, consumed_cards, spell_auras, hand_deadlines,
                   interactables, recruit_summons, resurrection_summons, ability_families,
                   random_split_damage, hero_lethal_windows, concession, colossal, summon_sources)

    successful_summons.validate_boundary(game)
    summon_quantities.validate_boundary(game)
    nythendra_reform.validate_boundary(game)
    overdraw_returns.validate_boundary(game)
    quest_hand_rewards.validate_boundary(game)
    minion_base_programs.validate_boundary(game)
    fixed_reward_splits.validate_boundary(game)
    summon_quantities.validate_closed_events(game)
    pool_summons.validate_boundary(game)
    pool_summons.validate_closed_events(game)
    minion_families.validate_boundary(game)
    ordered_group_batches.validate_boundary(game)
    ordered_group_batches.validate_closed_events(game)
    discovery_summons.validate_boundary(game)
    discovery_summons.validate_closed_events(game)
    hand_choice_followups.validate_boundary(game)
    temporary_hands.validate_boundary(game)
    future_hand_returns.validate_boundary(game)
    future_minions.validate_boundary(game)
    consumed_cards.validate_boundary(game)
    spell_auras.validate_boundary(game)
    hand_deadlines.validate_boundary(game)
    interactables.validate_boundary(game)
    recruit_summons.validate_boundary(game)
    recruit_summons.validate_closed_events(game)
    resurrection_summons.validate_boundary(game)
    resurrection_summons.validate_closed_events(game)
    ability_families.validate_boundary(game)
    random_split_damage.validate_boundary(game)
    random_split_damage.validate_closed_events(game)
    hero_lethal_windows.validate_boundary(game)
    concession.validate_boundary(game)
    colossal.validate_boundary(game)
    summon_sources.validate_boundary(game)


def _spell_history(game):
    from . import (discovery, generated_spell_healing, playable_spell_generation, assemble_offers,
                   crafted_offers, pool_offers, spell_mana_budget, carved_spells, student_teaching,
                   issued_spell_sets, live_hand_spells, native_stat_gains, cross_zone, hand_progress,
                   pools, spell_repeats, spell_acceptance, spell_casts, draw_casts,
                   secret_expirations, discovery_cost_swaps, hand_history, spell_history, rewind,
                   rewind_outcomes, minion_plays, kidnap_custody)

    discovery.validate_boundary(game)
    generated_spell_healing.validate_boundary(game)
    playable_spell_generation.validate_events(game)
    assemble_offers.validate_boundary(game)
    crafted_offers.validate_boundary(game)
    pool_offers.validate_boundary(game)
    spell_mana_budget.validate_boundary(game)
    carved_spells.validate_boundary(game)
    student_teaching.validate_boundary(game)
    issued_spell_sets.validate_boundary(game)
    live_hand_spells.validate_boundary(game)
    native_stat_gains.validate_boundary(game)
    cross_zone.validate_boundary(game)
    hand_progress.validate_defining_history(game)
    pools.validate_summon_boundary(game)
    spell_repeats.validate_boundary(game)
    spell_acceptance.validate_boundary(game)
    spell_casts.validate_boundary(game)
    draw_casts.validate_boundary(game)
    secret_expirations.validate_boundary(game)
    discovery_cost_swaps.validate_boundary(game)
    hand_history.validate_publications(game)
    spell_history.validate_boundary(game)
    rewind.validate_boundary(game)
    rewind_outcomes.validate_boundary(game)
    minion_plays.validate_boundary(game)
    kidnap_custody.validate_boundary(game)


def _settled_windows(game):
    if game._state.status == 'playing' and game._frame is None and game._state.action_windows:
        raise ValueError('Unsettled action window at action boundary')
    if game._frame is None and any(not p.completed and not p.interrupted for p in game._state.play_history):
        raise ValueError('Unsettled play at action boundary')


def _turn_boundaries(game):
    from . import (turn_clocks, location_rune_locks, spell_mana_freeze, vanished_cards)

    validate_opening_boundary(game)
    turn_clocks.validate_boundary(game)
    location_rune_locks.validate_boundary(game)
    spell_mana_freeze.validate_boundary(game)
    vanished_cards.validate_boundary(game)


def _published_events(game):
    from . import (battlecry_weapon_outputs, aura_duration, deck_stat_distribution, timed_keywords,
                   corpse_summon_rewards, summon_keyword_groups, turn_scheduling, joust, deck_reveals,
                   card_creation, prepare, hand_turn_costs)

    battlecry_weapon_outputs.validate_events(game)
    aura_duration.validate_events(game)
    deck_stat_distribution.validate_events(game)
    timed_keywords.validate_boundary(game)
    corpse_summon_rewards.validate_boundary(game)
    summon_keyword_groups.validate_boundary(game)
    turn_scheduling.validate_boundary(game)
    joust.validate_boundary(game)
    deck_reveals.validate_boundary(game)
    card_creation.validate_boundary(game)
    prepare.validate_boundary(game)
    hand_turn_costs.validate_boundary(game)


def _settled_entities(game, deferred):
    for entity in game._state.entities.values():
        if any(a.expires_turn is not None and a.expires_turn < game._state.turn
               for a in [*entity.abilities, *entity.enchantments]):
            raise ValueError('Expired attachment at action boundary')
    for player in game._state.players.values():
        if player.weapon_id is not None:
            weapon = game._state.entities[player.weapon_id]
            if not deferred and (weapon.durability <= 0 or weapon.doomed):
                raise ValueError('Unsettled broken weapon at action boundary')
        hand_capacity(player, game.ruleset)  # Validate the account, including overfull held hands.
        if len(player.board) > game.ruleset.max_board:
            raise ValueError('Zone capacity exceeded')
        if (not 0 <= player.max_mana <= player.mana_cap or player.mana < 0 or
                player.mana_spent > player.max_mana or
                player.mana != max(0, mana_balance(player))):
            raise ValueError('Invalid mana state')
        if any(m.expires_turn is not None and m.expires_turn < game._state.turn for m in player.choose_both_modifiers):
            raise ValueError('Expired Choose Both policy at action boundary')
        if any(m.expires_turn is not None and m.expires_turn < game._state.turn for m in player.combo_modifiers):
            raise ValueError('Expired Combo modifier at action boundary')
        if any(m.expires_turn is not None and m.expires_turn < game._state.turn for m in player.battlecry_modifiers):
            raise ValueError('Expired Battlecry modifier at action boundary')
        if any(m.expires_turn is not None and m.expires_turn < game._state.turn for m in player.cost_modifiers):
            raise ValueError('Expired cost modifier at action boundary')
        for entity_id in player.board:
            entity = game._state.entities[entity_id]
            if not deferred and entity.active and (entity.doomed or
                    (entity.durability <= 0 if entity.kind == CardType.LOCATION else entity.health <= 0)):
                raise ValueError('Unsettled dead minion at action boundary')
    if game._state.status == 'playing' and any(game._state.entities[p.hero_id].health <= 0 or
                                              game._state.entities[p.hero_id].doomed for p in game._state.players.values()):
        from .hero_lethal_windows import permits_dying_wait
        if not permits_dying_wait(game):
            raise ValueError('A playing match cannot have a dead hero without a genuine complete fatal waiting boundary')


def _player_zones(game):
    for player in game._state.players.values():
        if len(player.quests) > game.ruleset.max_quests:
            raise ValueError('Quest capacity exceeded')
        from .secrets import area_count
        if area_count(player, game.registry) > game.ruleset.max_secret_zone:
            raise ValueError('Shared secret area capacity exceeded')
        secret_keys = [game.registry.card(game._state.entities[i].card_id).secret.key for i in player.secrets]
        if len(set(secret_keys)) != len(secret_keys):
            raise ValueError('Duplicate active secrets')
        from .player_effects import timed_count
        if timed_count(player, game.registry) > game.ruleset.max_ongoing_effects:
            raise ValueError('Ongoing effect capacity exceeded')
        cards = [game._state.entities[i].card_id for i in player.quests]
        from .quests import compatible_main_quests
        if len(set(cards)) != len(cards) or not compatible_main_quests(game._state, game.registry, player.id):
            raise ValueError('Duplicate or incompatible active quests')
        if game._state.status == 'playing' and game._frame is None and any(
                game._state.entities[i].quest_progress.completing for i in player.quests):
            raise ValueError('Unsettled quest reward at action boundary')


def _derived_values(game, deferred):
    def derived(e):
        return (e.aura_attack, e.aura_health, e.attack_bonus, e.health_bonus, e.cost_modifier,
                e.weapon_attack, frozenset(e.weapon_keywords), frozenset(e.aura_keywords),
                frozenset(e.hand_aura_keywords), frozenset(e.conditional_keywords), e.conditional_attack, e.conditional_health,
                frozenset(e.keywords), e.frozen_until_owner_turn)
    before = {i: derived(e) for i, e in game._state.entities.items()}
    Resolution(game).refresh_auras(include_dying=deferred, emit_freeze_changes=False)
    if before != {i: derived(e) for i, e in game._state.entities.items()}:
        raise ValueError('Stale derived attachment or aura values')
