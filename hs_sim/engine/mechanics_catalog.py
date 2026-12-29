"""Explicit installation order of standard mechanics.

Each match receives its own editable Mechanics instance. Registration happens
only when requested, after the resolver and extension modules can be imported.
"""


def _install(mechanics, *modules):
    for module in modules:
        module.register(mechanics)


def register_opening_and_actions(mechanics):
    from . import (hero_attack_gains, paid_minion_copies, deathrattle_hand_deliveries,
                   hand_exchange_discovery, random_zone_destruction, opponent_deck_copies, model,
                   attack_substitution, minion_ability_power, native_trigger_values, devoured_minions,
                   summon_deathrattle_qualifications, spell_mana_freeze, sideboards, interactables,
                   passive_objects, nondeath_removal, deck_conditions, choose_one, choose_branch_state,
                   choose_policies, battlecries, combos, ordered_choices, opening, pools,
                   battlecry_weapon_outputs, aura_duration, deck_auras, spell_auras,
                   deck_stat_distribution, weapon_forms, weapon_attack_freeze, random_weapon_equipment,
                   opponent_deck_gift_copy, one_cost_casts, zones, discovery_delivery,
                   discovery_offers, dredge, excavate, imbue, invoke, hand_actions, joust,
                   deck_reveals, reveals, turn_scheduling, starships, bonus_effects, locations,
                   dormancy, minion_abilities, ability_families, quests, player_effects, adapt_memory,
                   void_decks, secrets, secret_repeats, health_swaps, secret_expirations,
                   discovery_cost_swaps, discovered_spell_casts, interrupts, counter_policies,
                   limited_triggers, hand_upgrades, cross_zone, native_copy_consumers,
                   turn_event_consumers, minion_copy_destruction, previous_turn_spell_costs,
                   hand_progress, hand_choice_followups)

    _install(mechanics, hero_attack_gains, paid_minion_copies, deathrattle_hand_deliveries,
                        hand_exchange_discovery, random_zone_destruction, opponent_deck_copies)
    mechanics.register_payload_type(model.StartingDeckCostFact)
    _install(mechanics, attack_substitution, minion_ability_power, native_trigger_values,
                        devoured_minions, summon_deathrattle_qualifications, spell_mana_freeze,
                        sideboards, interactables, passive_objects, nondeath_removal, deck_conditions,
                        choose_one, choose_branch_state, choose_policies, battlecries, combos)
    ordered_choices.register_ordered_choices(mechanics)
    opening.register_opening(mechanics)
    pools.register_generation(mechanics)
    _install(mechanics, battlecry_weapon_outputs, aura_duration, deck_auras, spell_auras,
                        deck_stat_distribution, weapon_forms, weapon_attack_freeze,
                        random_weapon_equipment, opponent_deck_gift_copy, one_cost_casts)
    zones.register_zones(mechanics)
    _install(mechanics, discovery_delivery, discovery_offers, dredge, excavate, imbue, invoke)
    hand_actions.register_hand_actions(mechanics)
    _install(mechanics, joust, deck_reveals, reveals, turn_scheduling)
    starships.register_starships(mechanics)
    bonus_effects.register_bonus_effects(mechanics)
    locations.register_locations(mechanics)
    dormancy.register_dormancy(mechanics)
    minion_abilities.register_minion_abilities(mechanics)
    ability_families.register(mechanics)
    quests.register_quests(mechanics)
    player_effects.register_player_effects(mechanics)
    _install(mechanics, adapt_memory, void_decks)
    secrets.register_secrets(mechanics)
    _install(mechanics, secret_repeats, health_swaps, secret_expirations, discovery_cost_swaps,
                        discovered_spell_casts)
    interrupts.register_interrupts(mechanics)
    counter_policies.register(mechanics)
    limited_triggers.register_limited_triggers(mechanics)
    hand_upgrades.register_hand_upgrades(mechanics)
    _install(mechanics, cross_zone, native_copy_consumers, turn_event_consumers,
                        minion_copy_destruction, previous_turn_spell_costs)
    hand_progress.register_hand_progress(mechanics)
    hand_choice_followups.register(mechanics)


def register_attacks_and_triggers(mechanics):
    from . import (forced_attack_sequences, magnetic, stored_spell_damage, attack_policies, colossal,
                   herald, effects, resolver, deathrattles, source_kills, consumed_cards,
                   power_payloads, end_turns, end_turn_producers, end_turn_repeats, prison_playback,
                   native_target_acceptance, native_attack_targets, native_active_targets,
                   native_hand_targets, spell_target_groups, sacrifice, random_minion_keywords,
                   keyword_auras, spell_repeats, spell_modifiers, spell_acceptance)

    _install(mechanics, forced_attack_sequences, magnetic, stored_spell_damage, attack_policies,
                        colossal, herald)
    mechanics.register(effects.TriggerDeathrattles, resolver.trigger_deathrattles)
    _install(mechanics, deathrattles, source_kills, consumed_cards, power_payloads, end_turns,
                        end_turn_producers, end_turn_repeats, prison_playback,
                        native_target_acceptance, native_attack_targets, native_active_targets,
                        native_hand_targets, spell_target_groups, sacrifice, random_minion_keywords,
                        keyword_auras, spell_repeats, spell_modifiers, spell_acceptance)


def register_payment_and_spells(mechanics):
    from . import (spell_cost_proof, paid_hand_acceptance, rewind, card_spell_repeats, body_grants,
                   body_conditions, named_transform_groups, card_creation, dark_gifts, dark_gift_echo,
                   dark_gift_generation, stored_gift_discovery, health_loss, health_loss_floors,
                   temporary_cards, hand_derivatives, hand_keywords, hand_turn_costs, summon_sources,
                   spell_casts, adjoining_spells, composed_spells, hero_powers, spell_history,
                   deck_spell_casts, draw_casts, deck_exchange, deathrattle_memory,
                   transform_replacements, deck_card_plays, deathrattle_inheritance, discard_history,
                   successful_summons)

    mechanics.register_payload_type(spell_cost_proof.HandPlayCostProof)
    mechanics.register_payload_type(paid_hand_acceptance.PaidHandCostProof)
    mechanics.register_payload_type(paid_hand_acceptance.PaidHandChoiceBoundaryProof)
    mechanics.register(paid_hand_acceptance.FinishPaidHandAcceptance, paid_hand_acceptance.finish)
    mechanics.register_payload_type(rewind.HandSpellRewindAnchor)
    _install(mechanics, card_spell_repeats, body_grants, body_conditions, named_transform_groups)
    mechanics.register_payload_type(card_creation.CardSpellRepeatGrant)
    mechanics.register_payload_type(card_creation.CreatedMinionGrant)
    mechanics.register_payload_type(card_creation.CreatedMinionStats)
    _install(mechanics, dark_gifts, dark_gift_echo, dark_gift_generation, stored_gift_discovery,
                        health_loss, health_loss_floors, temporary_cards, hand_derivatives,
                        hand_keywords, hand_turn_costs, summon_sources, spell_casts)
    mechanics.register(adjoining_spells.CastAdjoiningSpells, adjoining_spells.progress)
    mechanics.register(composed_spells.CreateRandomComposedSpell, composed_spells.create)
    mechanics.register(composed_spells.ResolveComposedSpell, composed_spells.resolve)
    mechanics.register(hero_powers.AddHeroPower, hero_powers.add_hero_power)
    mechanics.register(hero_powers.RemoveHeroPower, hero_powers.remove_hero_power)
    mechanics.register(hero_powers.TriggerHeroPower, hero_powers.trigger_hero_power)
    mechanics.register(hero_powers.CheckHeroPowerTrigger, hero_powers.check_power_trigger)
    _install(mechanics, spell_history, deck_spell_casts, draw_casts, deck_exchange, deathrattle_memory,
                        transform_replacements, deck_card_plays, deathrattle_inheritance)
    mechanics.register_payload_type(discard_history.DiscardRecord)
    mechanics.register_payload_type(successful_summons.SuccessfulSummonRecord)
    mechanics.register(successful_summons.BuffSummonedMinion, successful_summons.buff_summoned_minion)
    mechanics.register(successful_summons.GrantSummonedKeyword,
                       successful_summons.grant_summoned_keyword)
    mechanics.register(successful_summons.DamageSummonedMinion,
                       successful_summons.damage_summoned_minion)


def register_summons_and_choices(mechanics):
    from . import (guarded_corpse_spends, corpse_summon_rewards, kindred, mana_summon_rewards,
                   mana_worth_summons, spell_mana_budget, carved_spells, rewind, rewind_outcomes,
                   resource_operations, hero_lethal_windows, random_split_damage, stat_relations,
                   tribes, weapon_wear, summon_quantities, pool_summons, ordered_group_batches,
                   discovery_summons, assemble_offers, assemble_faces)

    _install(mechanics, guarded_corpse_spends, corpse_summon_rewards, kindred, mana_summon_rewards,
                        mana_worth_summons, spell_mana_budget, carved_spells, rewind, rewind_outcomes,
                        resource_operations, hero_lethal_windows, random_split_damage, stat_relations,
                        tribes, weapon_wear, summon_quantities, pool_summons, ordered_group_batches,
                        discovery_summons, assemble_offers)
    mechanics.register(assemble_faces.CheckAssembledEndCondition, assemble_faces.check_end_condition)


def register_crafting_and_zones(mechanics):
    from . import (crafted_offers, student_teaching, issued_spell_sets, copy_materials,
                   death_self_copies, copy_followups, hand_identity_shuffle, joint_hand_shuffle,
                   hand_order, hand_inspection, minion_hand_swaps, deck_shuffles, location_uses,
                   hidden_damage_pairs, recruit_summons, resurrection_summons, whole_card_replay_state,
                   whole_card_replays, jade, cthun, minion_families, temporary_hands,
                   future_hand_returns, future_minions, hand_deadlines, rotating_discovery_classes, colossal_reserves,
                   scrambled_summons, starting_hands, temporary_deck_hands, hand_capacity,
                   return_followups)

    _install(mechanics, crafted_offers, student_teaching, issued_spell_sets, copy_materials,
                        death_self_copies, copy_followups, hand_identity_shuffle, joint_hand_shuffle,
                        hand_order, hand_inspection, minion_hand_swaps, deck_shuffles, location_uses,
                        hidden_damage_pairs, recruit_summons, resurrection_summons)
    whole_card_replay_state.register_payloads(mechanics)
    _install(mechanics, whole_card_replays, jade, cthun, minion_families, temporary_hands,
                        future_hand_returns, future_minions, hand_deadlines, rotating_discovery_classes,
                        colossal_reserves, scrambled_summons, starting_hands, temporary_deck_hands,
                        hand_capacity, return_followups)


def register_damage_and_followups(mechanics):
    from . import (excess_damage, secret_source_operations, infinite_damage, health_theft,
                   health_followups, assemble_health_prefixes, assemble_reveals, adjacent_stat_gains,
                   spell_sequences, minion_damage_waves, physical_draw_chains, selected_minion_memory,
                   destroyed_group_memory, spell_target_sequences, captured_minion_spell_groups,
                   draw_beneficiaries, physical_draw_groups, board_conditions, assemble_death_programs,
                   assemble_corpse_prefixes, destruction_resources, terminal_spell_loops,
                   random_control, hand_play_locks, spent_spells, death_hand_returns,
                   death_summon_entries, countered_spell_secrets, attack_redirects,
                   summoned_attack_targets, dead_minion_shuffles, growing_weapon_shuffles,
                   spell_targets, source_stat_summons, summon_attack_groups, summon_keyword_groups)

    _install(mechanics, excess_damage, secret_source_operations, infinite_damage, health_theft,
                        health_followups, assemble_health_prefixes, assemble_reveals,
                        adjacent_stat_gains, spell_sequences, minion_damage_waves,
                        physical_draw_chains, selected_minion_memory, destroyed_group_memory,
                        spell_target_sequences, captured_minion_spell_groups, draw_beneficiaries,
                        physical_draw_groups, board_conditions, assemble_death_programs,
                        assemble_corpse_prefixes, destruction_resources, terminal_spell_loops,
                        random_control, hand_play_locks, spent_spells, death_hand_returns,
                        death_summon_entries, countered_spell_secrets, attack_redirects,
                        summoned_attack_targets, dead_minion_shuffles, growing_weapon_shuffles,
                        spell_targets, source_stat_summons, summon_attack_groups, summon_keyword_groups)


def register_turns_and_card_effects(mechanics):
    from . import (turn_start_draws, native_spell_values, natural_turn_end, controlled_turns,
                   temporary_hero_powers, after_play_grants, hand_minion_split, linked_hand_costs,
                   hand_minion_jars, live_hand_spells, native_stat_gains, deck_generation,
                   nythendra_reform, overdraw_returns, quest_hand_rewards, fixed_reward_splits,
                   composed_locations, suspicious_discoveries, sham_trials, card_packs, turn_clocks,
                   vanished_cards, death_neighbors, next_spell_bodies, armor_gains, armor_consumption,
                   armor_summon_rewards, deathrattle_copies, minion_attack_damage, recruit_stat_groups,
                   hero_power_discovery, hero_power_values, hand_deck_movement, played_minion_copies,
                   permanent_minion_stats, original_minion_shuffles, summon_completions,
                   discovery_trigger_sources, discovered_card_copies, random_effect_choices,
                   deck_discovery_actions, kidnap_custody, decreasing_spell_damage,
                   random_secret_generation, deck_cost_order)

    _install(mechanics, turn_start_draws, native_spell_values, natural_turn_end, controlled_turns,
                        temporary_hero_powers, after_play_grants, hand_minion_split, linked_hand_costs,
                        hand_minion_jars, live_hand_spells, native_stat_gains, deck_generation,
                        nythendra_reform, overdraw_returns, quest_hand_rewards, fixed_reward_splits,
                        composed_locations, suspicious_discoveries, sham_trials, card_packs,
                        turn_clocks, vanished_cards, death_neighbors, next_spell_bodies, armor_gains,
                        armor_consumption, armor_summon_rewards, deathrattle_copies,
                        minion_attack_damage, recruit_stat_groups, hero_power_discovery,
                        hero_power_values, hand_deck_movement, played_minion_copies,
                        permanent_minion_stats, original_minion_shuffles, summon_completions,
                        discovery_trigger_sources, discovered_card_copies, random_effect_choices,
                        deck_discovery_actions, kidnap_custody, decreasing_spell_damage,
                        random_secret_generation, deck_cost_order)
