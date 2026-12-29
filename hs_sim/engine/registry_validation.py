"""Cross-check registered declarations against their actual dependencies.

Unlike single-card validation, these checks depend on the complete inventory.
Only the context-free part of each card can use the immutable-record memo.
"""
from .model import CardClass, CardType, CostQueryProfile
from .pools import validate_pools


def validate_registry(registry):
    _card_families(registry)
    _power_and_spell_profiles(registry)
    _effect_profiles(registry)
    _assembly_and_decks(registry)
    _targets_and_bindings(registry)
    _generation_and_dependencies(registry)
    _player_effects(registry)
    _card_references(registry)


def _profiles(registry, rows, validate):
    for profile in rows.values():
        validate(registry, profile)


def _card_families(registry):
    from . import (native_random_targets, prison_playback, coin_replacements, composed_spells,
                   composed_locations, suspicious_discoveries, sham_trials, vanished_cards,
                   turn_clocks, card_packs, adjoining_spells, passive_hero_powers, secret_repeats,
                   minion_base_programs, consumed_cards, turn_start_draws, spell_mana_freeze,
                   school_freeze, native_trigger_values, minion_ability_power, colossal_crew)

    for card_id in registry._random_target_cards: native_random_targets.validate_source_card(registry,card_id)
    _profiles(registry, registry._prison_profiles, prison_playback.validate_profile)
    _profiles(registry, registry._coin_replacement_profiles, coin_replacements.validate_profile)
    if any(registry.card(cid).kind!=CardType.MINION for cid in registry._second_player_cards):
        raise ValueError('Second-player declaration lost its original minion')
    _profiles(registry, registry._composed_spell_profiles, composed_spells.validate_profile)
    _profiles(registry, registry._composed_location_profiles, composed_locations.validate_profile)
    _profiles(registry, registry._suspicious_discovery_profiles, suspicious_discoveries.validate_profile)
    _profiles(registry, registry._sham_trial_profiles, sham_trials.validate_profile)
    _profiles(registry, registry._vanished_card_profiles, vanished_cards.validate_profile)
    _profiles(registry, registry._turn_clock_profiles, turn_clocks.validate_profile)
    _profiles(registry, registry._standard_pack_profiles, card_packs.validate_profile)
    _profiles(registry, registry._adjoining_spell_profiles, adjoining_spells.validate_profile)
    for card in registry._cards.values():
        for rule in card.intrinsic_costs:
            if rule.condition=='controlled_card' and any(registry.card(cid).kind not in (
                    CardType.MINION,CardType.LOCATION,CardType.WEAPON) for cid in rule.card_ids):
                raise ValueError('Controlled-card price requires known resident or equipped card faces')
    _profiles(registry, registry._passive_hero_power_profiles, passive_hero_powers.validate_profile)
    _profiles(registry, registry._native_secret_repeat_profiles, secret_repeats.validate_profile)
    _profiles(registry, registry._minion_base_stats_profiles, minion_base_programs.validate_profile)
    _profiles(registry, registry._consumption_profiles, consumed_cards.validate_profile)
    if any(registry.card(cid).kind != CardType.SPELL for cid in registry._historical_deathrattle_spells):
        raise ValueError('Historical Deathrattle prerequisites require registered spells')
    _profiles(registry, registry._turn_draw_profiles, turn_start_draws.validate_profile)
    _profiles(registry, registry._turn_draw_replacement_profiles, turn_start_draws.validate_replacement_profile)
    _profiles(registry, registry._spell_mana_freeze_profiles, spell_mana_freeze.validate_profile)
    _profiles(registry, registry._school_freeze_profiles, school_freeze.validate_profile)
    _profiles(registry, registry._trigger_value_profiles, native_trigger_values.validate_profile)
    _profiles(registry, registry._minion_ability_power_profiles, minion_ability_power.validate_profile)
    _profiles(registry, registry._colossal_crew_profiles, colossal_crew.validate_profile)
    for card in registry._cards.values():
        if card.native_deathrattle is not None and card.native_deathrattle.kind == 'colossal_crew' and not any(
                p.ship_card_id == card.id for p in registry._colossal_crew_profiles.values()):
            raise ValueError('Native crew Ship has no complete original producer declaration')


def _power_and_spell_profiles(registry):
    from . import (native_producer_quantities, temporary_hero_powers, hero_power_discovery,
                   hero_power_values, hero_power_targets, discovery_trigger_sources, hand_parity,
                   native_spell_values, source_attack_spells, spell_source_costs, dormant_spell_mana,
                   armor_gains, discovery_guesses, spell_target_groups, hand_cost_rank,
                   summon_entry_stats, next_spell_bodies, spell_mirrors, defining_hand_copies,
                   carved_spells, live_hand_spells, native_stat_gains, cost_polarities,
                   attack_substitution, generation_scopes)

    _profiles(registry, registry._native_producer_quantity_profiles, native_producer_quantities.validate_profile)
    _profiles(registry, registry._temporary_hero_power_profiles, temporary_hero_powers.validate_profile)
    _profiles(registry, registry._hero_power_discovery_profiles, hero_power_discovery.validate_profile)
    hero_power_values.validate_configuration(registry)
    _profiles(registry, registry._hero_power_target_profiles, hero_power_targets.validate_profile)
    _profiles(registry, registry._discovery_trigger_profiles, discovery_trigger_sources.validate_profile)
    _profiles(registry, registry._hand_parity_profiles, hand_parity.validate_profile)
    _profiles(registry, registry._spell_value_profiles, native_spell_values.validate_profile)
    _profiles(registry, registry._source_attack_spell_profiles, source_attack_spells.validate_profile)
    _profiles(registry, registry._spell_source_cost_profiles, spell_source_costs.validate_profile)
    _profiles(registry, registry._spell_source_cost_observers, spell_source_costs.validate_observer)
    _profiles(registry, registry._dormant_spell_mana_profiles, dormant_spell_mana.validate_profile)
    _profiles(registry, registry._armor_gain_bonus_profiles, armor_gains.validate_profile)
    _profiles(registry, registry._discovery_guess_profiles, discovery_guesses.validate_profile)
    _profiles(registry, registry._spell_target_group_profiles, spell_target_groups.validate_profile)
    _profiles(registry, registry._hand_cost_rank_profiles, hand_cost_rank.validate_profile)
    _profiles(registry, registry._summon_entry_stats_profiles, summon_entry_stats.validate_profile)
    _profiles(registry, registry._next_spell_body_profiles, next_spell_bodies.validate_profile)
    for card_id in registry._spell_mirror_ids:spell_mirrors.validate_declaration(registry,card_id)
    for card_id in registry._defining_hand_copy_ids:defining_hand_copies.validate_declaration(registry,card_id)
    _profiles(registry, registry._carved_spell_profiles, carved_spells.validate_profile)
    _profiles(registry, registry._live_hand_spell_profiles, live_hand_spells.validate_profile)
    _profiles(registry, registry._native_stat_gain_profiles, native_stat_gains.validate_profile)
    for profile in registry._recruit_expansion_profiles.values():profile.__post_init__()
    _profiles(registry, registry._attack_substitution_profiles, attack_substitution.validate_profile)
    _profiles(registry, registry._generation_scopes, generation_scopes.validate_scope)
    _profiles(registry, registry._cost_polarity_profiles, cost_polarities.validate_profile)
    for card in registry._cards.values():
        if any(s.relation==cost_polarities.RELATION for s in card.cost_auras) != (card.id in registry._cost_polarity_profiles):
            raise ValueError('Native polarity declaration and actual cost aura disagree')


def _effect_profiles(registry):
    from . import (infused_battlecries, remaining_mana_numbers, ability_families, lifesteal_recipients,
                   rotating_discovery_classes, held_battlecry_forms, stored_launch_forms,
                   named_minion_boons, colossal_reserves, hero_health_targets, kindred_targets,
                   secret_expirations, summon_attack_groups, summon_keyword_groups, corpse_gains,
                   corpse_summon_rewards, spell_target_conditions)

    for profile in registry._infused_battlecry_profiles.values():
        infused_battlecries.validate_profile(registry,profile)
        if profile.upgrade_card_id is not None:
            next_profile=registry._infused_battlecry_profiles.get(profile.upgrade_card_id)
            if next_profile is None or (next_profile.initial_damage,next_profile.period)!=(profile.initial_damage+1,profile.period):
                raise ValueError('Native Infuse upgrade lost its next damage declaration')
    _profiles(registry, registry._remaining_mana_numbers_profiles, remaining_mana_numbers.validate_profile)
    _profiles(registry, registry._ability_family_profiles, ability_families.validate_profile)
    _profiles(registry, registry._lifesteal_recipient_profiles, lifesteal_recipients.validate_profile)
    _profiles(registry, registry._rotating_discovery_class_profiles, rotating_discovery_classes.validate_profile)
    _profiles(registry, registry._held_battlecry_forms_profiles, held_battlecry_forms.validate_profile)
    _profiles(registry, registry._stored_launch_form_profiles, stored_launch_forms.validate_profile)
    _profiles(registry, registry._named_minion_boon_profiles, named_minion_boons.validate_profile)
    _profiles(registry, registry._colossal_reserve_profiles, colossal_reserves.validate_profile)
    _profiles(registry, registry._hero_health_target_profiles, hero_health_targets.validate_profile)
    _profiles(registry, registry._kindred_target_profiles, kindred_targets.validate_profile)
    _profiles(registry, registry._secret_expiry_profiles, secret_expirations.validate_profile)
    _profiles(registry, registry._summon_attack_profiles, summon_attack_groups.validate_profile)
    _profiles(registry, registry._outcast_summon_profiles, summon_keyword_groups.validate_profile)
    _profiles(registry, registry._corpse_gain_profiles, corpse_gains.validate_profile)
    _profiles(registry, registry._corpse_summon_profiles, corpse_summon_rewards.validate_profile)
    _profiles(registry, registry._spell_target_profiles, spell_target_conditions.validate_profile)
    if registry._hand_mirror_ids!=frozenset(cid for cid,c in registry._cards.items()if c.hand_mirror is not None):
        raise ValueError('Compiled native mirror declarations differ from registered faces')


def _assembly_and_decks(registry):
    from . import (assemble_faces, assembled_powers, assemble_restrictions, crafted_faces,
                   modular_decks, fabled_decks, rafaams, deck_size_rules, sideboards)

    assembled_powers.validate_profiles(registry)
    assemble_faces.validate_templates(registry)
    for key, profile in registry._assemble_local_restrictions.items():
        if key != profile.card_id:raise ValueError('Local assembly restriction changed its source identity')
        assemble_restrictions.validate_restriction(registry, profile)
    for blueprint in registry._crafted_minion_blueprints.values():crafted_faces.validate_blueprint(registry,blueprint)
    for card_id in registry._crafted_minion_parts:crafted_faces.validate_part_shape(registry,registry._cards[card_id])
    modular_decks.validate_profiles(registry)
    if any(cid not in registry._cards and cid not in registry._pool_cards for cid in registry._fabled_generation_exclusions):
        raise ValueError('Fabled generation exclusion requires independent known card inventory')
    fabled_decks.validate_specs(registry)
    rafaams.validate_registry(registry)
    deck_size_rules.validate_rules(registry)
    sideboards.validate_profiles(registry)


def _targets_and_bindings(registry):
    from . import (historical_body_targets, generated_body_targets, indirect_body_targets,
                   player_target_inputs, target_predicates, body_root_targets, body_targets)

    for key,binding in registry._historical_battlecry_bindings.items():
        historical_body_targets.validate_binding(registry,binding)
        if key != (binding.carrier_card_id,binding.profile_id):
            raise ValueError('Historical Battlecry binding changed its registered identity')
    for key,binding in registry._generated_whole_target_bindings.items():
        generated_body_targets.validate_binding(registry,binding)
        if key != (binding.carrier_card_id,binding.profile_id):
            raise ValueError('Generated whole target binding differs from its registered identity')
    for key,binding in registry._indirect_battlecry_bindings.items():
        indirect_body_targets.validate_binding(registry,binding)
        if key != (binding.carrier_card_id,binding.profile_id):
            raise ValueError('Indirect Battlecry binding differs from its registered identity')
    for rule_id, spec in registry._player_target_rules.items():
        if (type(spec) is not player_target_inputs.PlayerTargetRuleSpec or spec.id != rule_id
                or registry._target_visibility.get(rule_id) != 'player'):
            raise ValueError('Player target rule differs from its registered original-input identity')
        spec.__post_init__()
    for rule_id, spec in registry._target_predicates.items():
        if (type(spec) is not target_predicates.TargetPredicateSpec or spec.id != rule_id or
                registry._target_visibility.get(rule_id) != 'builtin'):
            raise ValueError('Declarative target rule differs from its registered engine-owned identity')
        spec.__post_init__()
    for key, binding in registry._body_root_target_bindings.items():
        body_root_targets.validate_root_binding(registry, binding)
        if key != (binding.carrier_card_id, binding.profile_id):
            raise ValueError('Root targeting policy identity differs from its registered key')
    from .body_target_authority import validate_binding
    for key, binding in registry._body_target_bindings.items():
        validate_binding(registry, binding)
        if key != (binding.declaration_card_id, binding.family, binding.profile_id):
            raise ValueError('Body target binding identity differs from its registered key')
    for profile_id, profile in registry._body_target_profiles.items():
        if type(profile) is not body_targets.BodyTargetProfile or profile.id != profile_id:
            raise ValueError('Body target profile identity differs from its registered key')
        profile.__post_init__()
    for profile in registry._end_turn_profiles.values():
        profile.__post_init__()
    for profile in registry._end_turn_candidate_profiles.values():
        profile.__post_init__()
    for profile in registry._repeat_witness_profiles.values():
        profile.__post_init__()
    for profile_id, profile in registry._cost_query_profiles.items():
        if type(profile) is not CostQueryProfile or profile.id != profile_id:
            raise ValueError('Cost query profile identity differs from its registered key')
        profile.__post_init__()


def _generation_and_dependencies(registry):
    from . import (imbue, invoke, mana_ranks, unidentified, game_boards, tourists, jade, cthun,
                   minion_families, excavate, shatter, quests, hand_combinations, temporary_cards,
                   hand_derivatives, rewind)

    family_members = {}
    for key, members in registry._generation_families.items():
        if (type(members) is not tuple or len(members) < 2 or
                any(type(cid) is not str or not cid.strip() for cid in members) or
                members != tuple(sorted(set(members))) or key != members[0] or
                any(cid in family_members for cid in members)):
            raise ValueError('Invalid registered generation family')
        family_members.update((cid, key) for cid in members)
    if family_members != registry._generation_family_members:
        raise ValueError('Generation family lookup differs from its complete declarations')
    validate_pools(registry)
    imbue.validate_profiles(registry)
    invoke.validate_profile(registry)
    mana_ranks.validate_families(registry)
    unidentified.validate_families(registry)
    game_boards.validate_families(registry)
    tourists.validate_specs(registry)
    jade.validate_families(registry)
    cthun.validate_profile(registry)
    minion_families.validate_profiles(registry)
    excavate.validate_profiles(registry)
    shatter.validate_definitions(registry)
    quests.validate_paired_definitions(registry)
    hand_combinations.validate_profiles(registry)
    temporary_cards.validate_definitions(registry)
    hand_derivatives.validate_definitions(registry)
    rewind.validate_definitions(registry)


def _player_effects(registry):
    from .repeat_source_conditions import validate_source_declaration
    for profile in registry._summon_producer_profiles.values():
        profile.__post_init__()
    logical_units = {profile.unit_id for profile in registry._summon_producer_profiles.values()}
    for spec in registry._player_effects.values():
        if spec.capture_health_source and registry.card(spec.card_id).kind != CardType.SPELL:
            raise ValueError('Captured Sigil source requires its physical spell definition')
        if any(declaration.unit_id not in logical_units for declaration in spec.producer_quantities):
            raise ValueError('Player effect refers to an unknown logical summon unit')
        spec.__post_init__()
        for repeat in (*spec.deathrattle_repeats, *spec.end_turn_repeats):
            validate_source_declaration(registry, repeat, allow_source=False)
        if registry.card(spec.card_id).choice_only and not (spec.kind == 'ritual' and
                registry.card(spec.card_id).kind == CardType.SPELL):
            raise ValueError('Player effects require a physical display or an explicit Ritual choice spell')
        if spec.kind == 'adaptations':
            from .adapt_memory import validate_options
            if registry.card(spec.card_id).kind != CardType.MINION:
                raise ValueError('Remembered Adaptations require their physical minion display')
            validate_options(registry)
        if spec.kind == 'aura':
            card = registry.card(spec.card_id)
            if (card.kind != CardType.SPELL or card.metadata is None or
                    CardClass.PALADIN not in card.metadata.classes or card.ongoing_effect_id != spec.id):
                raise ValueError('Native Paladin Aura requires its own typed ongoing spell')
        for behavior_id in (spec.on_expire, *(t.behavior_id for t in spec.triggers)):
            if behavior_id is not None:
                registry.behavior(behavior_id)
        for trigger in spec.triggers:
            if trigger.end_turn is not None: registry.trigger_condition(trigger.end_turn.condition_id)
        for aura in spec.auras:
            for card_id in aura.card_ids:
                if aura.scope == 'controlled_minion_cards' and card_id not in registry._cards:
                    # A named predicate is not an executable adapter. A later
                    # attempt to create this identity still fails explicitly.
                    continue
                if registry.card(card_id).kind != CardType.MINION:
                    raise ValueError('Player stat auras only filter minion definitions')
        for modifier in spec.spell_effects:
            for card_id in modifier.card_ids:
                if registry.card(card_id).kind != CardType.SPELL or registry.card(card_id).choice_only:
                    raise ValueError('Spell effect modifiers require registered physical spell definitions')


def _card_references(registry):
    from .model import PassiveBoardObjectSpec
    from .repeat_matching import validate_repeat_cost_declaration
    from .passive_hero_powers import validate_declared_card as validate_passive_declared_card
    from .repeat_source_conditions import validate_source_declaration
    ship_classes = set()
    herald_classes = set()
    # _validate_card reads only the definition; repeat registries share the
    # same immutable definitions, so its verdict is reused (record_memo).
    from .record_memo import scope as record_memo_scope
    memo = record_memo_scope(len(registry._cards))
    for card in (*registry._cards.values(), *registry._modular_modules.values()):
        for aura in (*card.auras, *card.keyword_auras):
            for card_id in aura.card_ids:
                kind = CardType.WEAPON if aura.target == 'friendly_weapon' else CardType.MINION
                if registry.card(card_id).kind != kind:
                    raise ValueError('Native card identity auras require registered recipients of their declared kind')
        if card.choose_one is not None:
            for selected in (*card.choose_one.branches,card.choose_one.combined):
                registry.behavior(selected.behavior_id)
                if selected.targeting is not None: registry.target_rule(selected.target_rule)
        if card.cast_when_drawn is not None and card.cast_when_drawn.after_draw is not None:
            registry.behavior(card.cast_when_drawn.after_draw)
        if card.herald_soldier_for is not None:
            if card.herald_soldier_for in herald_classes:
                raise ValueError('Multiple Herald Soldiers registered for one class')
            herald_classes.add(card.herald_soldier_for)
        for spec in card.colossal:
            limb=registry.card(spec.card_id)
            if limb.kind!=CardType.MINION or limb.choice_only or limb.starship_for or limb.colossal:
                raise ValueError('Appendages must be physical, non-composite, non-Colossal minions')
        if memo is None or not memo.has('validated_card', card):
            registry._validate_card(card)
            if memo is not None:
                memo.put('validated_card', card, True)
        validate_passive_declared_card(registry,card)
        for spec in (*card.spell_repeats, *card.battlecry_repeats,
                     *card.combo_repeats, *card.deathrattle_repeats,
                     *card.hero_power_repeats, *card.end_turn_repeats):
            validate_source_declaration(registry, spec)
        for spec in card.spell_repeats:
            validate_repeat_cost_declaration(registry, spec)
        if ship_classes.intersection(card.starship_for):
            raise ValueError('Multiple Starship bodies registered for one class')
        ship_classes.update(card.starship_for)
        references = (card.interactable.behavior_id if card.interactable is not None else None,
                      card.on_play, card.battlecry, card.combo, card.on_use, card.on_launch, card.on_awaken, card.deathrattle, card.on_discard, card.on_destroyed,
                      *(trigger.behavior_id for trigger in (*card.triggers, *card.dormant_triggers)),
                      *(hook.behavior_id for hook in card.opening_hooks))
        if type(card.interactable) is PassiveBoardObjectSpec:
            if registry.card(card.interactable.binding_card_id).kind != CardType.MINION:
                raise ValueError('Passive object binding requires its declared minion face')
        for behavior_id in references:
            if behavior_id is not None:
                registry.behavior(behavior_id)
        for trigger in (*card.triggers,*card.dormant_triggers):
            if trigger.end_turn is not None:
                registry.trigger_condition(trigger.end_turn.condition_id)
        if card.quest is not None:
            for stage in card.quest.stages:
                registry.behavior(stage.progress_behavior)
                registry.behavior(stage.reward_behavior)
                if card.quest.kind != 'paired_quest' and stage.card_id != card.id and not registry.card(stage.card_id).choice_only:
                    raise ValueError('Additional quest stages require nonphysical descriptors')
        if card.secret is not None:
            registry.secret_condition(card.secret.condition_id)
            registry.behavior(card.secret.behavior_id)
        if card.ongoing_effect_id is not None:
            spec = registry.player_effect(card.ongoing_effect_id)
            if spec.kind == 'persistent' or spec.card_id != card.id:
                raise ValueError('Ongoing spells require their own timed effect specification')
        for spec in card.activated_abilities:
            registry.validate_activation(spec)
        for spec in card.limited_triggers:
            registry.validate_limited_trigger(spec)
        if card.hand_progress is not None:
            registry.validate_hand_progress(card.hand_progress, card.kind)
        if card.defining_hand_source is not None:
            registry.validate_hand_progress(card.defining_hand_source, card.kind)
        for spec in card.hand_actions:
            registry.use_rule(spec.use_rule)
            if spec.on_use is not None:
                registry.behavior(spec.on_use)
            if spec.upgrade_card_id is not None and registry.card(spec.upgrade_card_id).kind != card.kind:
                raise ValueError('Forge upgrade must preserve card type')
        if card.requires_target or card.targeting is not None:
            registry.target_rule(card.target_rule)
        if card.kind in (CardType.SPELL, CardType.HERO_POWER, CardType.LOCATION):
            registry.use_rule(card.use_rule)
        if card.initial_hero_power is not None and registry.card(card.initial_hero_power).kind != CardType.HERO_POWER:
            raise ValueError('Initial hero power must identify a hero power definition')
        if card.native_deathrattle is not None and card.native_deathrattle.kind=='summon_growth':
            token=registry.card(card.native_deathrattle.card_id)
            if token.kind!=CardType.MINION or token.choice_only:
                raise ValueError('Native Deathrattle summon requires its complete physical minion dependency')
