"""Rule-specific validation for suspended work.

Only the exact built-in types listed below receive these calls. Generic field
validation is shared with the frame codec. Extensions cannot opt into native
dispatch by defining a similarly named method.
"""
from .continuations import deck_origin, reject_injected_choice_controls
from .model import CardType
from .registry import RuleContext
from . import (
    adapt_memory, after_play_grants, assemble_corpse_prefixes, assemble_death_programs,
    assemble_faces, assemble_health_prefixes, assemble_reveals, attack_policies, attack_redirects,
    attack_substitution, automatic_spell_groups, automatic_targets, battlecry_repeats,
    battlecry_weapon_outputs, bonus_effects, captured_minion_spell_groups, card_spell_repeats,
    carved_spells, choose_policies, combo_acceptance, composed_locations, composed_spells,
    controlled_turns, copy_materials, corpse_summon_rewards, costs, countered_spell_secrets,
    dark_gift_echo, dark_gift_generation, dead_minion_shuffles, death_hand_returns,
    death_self_copies, death_summon_entries, deathrattle_copies, deathrattle_memory, deathrattles,
    deck_auras, deck_card_plays, deck_generation, deck_spell_casts, destroyed_group_memory,
    destruction_resources, destruction_resummon_spells, discard_history, discovered_spell_casts,
    discovery, discovery_cost_swaps, draw_beneficiaries, draw_cast_grants, draw_transformations,
    effects, end_turn_acceptance, end_turns, forced_attack_sequences, growing_weapon_shuffles,
    guarded_corpse_spends, hand_history, hand_play_locks, health_swaps, hero_powers, imbue, invoke,
    jade, kidnap_custody, kindred, limited_triggers, linked_hand_costs, mana_summon_rewards,
    minion_attack_damage, minion_damage_waves, minion_families, model, native_active_targets,
    native_attack_targets, native_copy_consumers, native_hand_targets, native_stat_gains,
    native_target_acceptance, natural_turn_end, next_spell_bodies, ordered_group_batches,
    ordered_summon_groups, paid_hand_acceptance, physical_draw_chains, physical_draw_groups,
    played_minion_copies, player_effects, pools, power_payloads, producer_amounts, random_control,
    random_effect_choices, random_split_damage, resolver, retained_spell_damage, sacrifice,
    secret_expirations, secret_repeats, selected_minion_memory, source_kills, spell_acceptance,
    spell_auras, spell_cost_proof, spell_history, spell_mana_budget, spell_sequences,
    spell_target_sequences, spell_targets, spent_spells, stored_spell_damage, successful_summons,
    summon_attack_groups, summon_keyword_groups, summon_quantities, summoned_attack_targets,
    terminal_spell_loops, turn_event_consumers, whole_card_physical, whole_card_replays, zones,
)

_STATE_ONLY = (
    deathrattle_copies.GainAdjacentDeathrattles, bonus_effects.StealBonusEffects,
    dark_gift_generation.DiscoverDarkGift, spell_targets.DamageResidentSpellTarget,
    spell_targets.ApplyResidentSpellTarget, successful_summons.DamageSummonedMinion,
    costs.DestroyPaidMinion, bonus_effects.SpendManaForRandomGrowth,
    bonus_effects.GrantManaRandomGrowth, successful_summons.GrantSummonedKeyword,
    successful_summons.BuffSummonedMinion, random_effect_choices.ChooseRandomEffects,
    bonus_effects.GrantRandomBonusEffects, sacrifice.BuffCapturedMinion,
    sacrifice.GrantCapturedKeyword, sacrifice.GrantCapturedSpellDamage,
    bonus_effects.RotatePrintedHandBonuses, random_control.TakeRandomEnemyMinions,
    effects.ForceAttack, effects.CopyMinion, forced_attack_sequences.AttackRandomEnemyMinion,
    forced_attack_sequences.AttackLowestHealthEnemy,
    forced_attack_sequences.AttackRandomEnemyCharacter,
    forced_attack_sequences.AttackAllOtherMinions, forced_attack_sequences.ForceEachMinionAttack,
    minion_attack_damage.EachMinionDealsAttackDamage, sacrifice.SetCapturedMinionStats,
    sacrifice.BuffCapturedMinionWithStartTrigger, sacrifice.TransformCapturedMinion,
    sacrifice.DoubleCapturedMinionStats, stored_spell_damage.GrantStoredSpellDamage,
    stored_spell_damage.DrawMatchingSpellDamage, sacrifice.DestroyCapturedMinion,
)

_STATE_AND_REGISTRY = (
    health_swaps.SwapCapturedMinionHealth, health_swaps.SwapCapturedMinionStats, spell_mana_budget.CastManaWorth,
    draw_beneficiaries.CaptureMatchingDraw, spell_sequences.FinishDrawDiscount,
    minion_damage_waves.RepeatBattlecryMinionDamage,
    minion_damage_waves.ContinueBattlecryDamageIfDeaths,
    physical_draw_chains.DrawBattlecryUntilNonDragon,
    physical_draw_chains.ContinueBattlecryDragonDraws,
    selected_minion_memory.RememberBattlecryMinion, selected_minion_memory.ReturnRememberedMinion,
    selected_minion_memory.SilenceCapturedMinion, native_copy_consumers.TransformIntoDeckDemon,
    native_copy_consumers.CopyMinionToThreeZones, native_copy_consumers.TransformHeldPlayedMinion,
    native_copy_consumers.SwapDeathrattleWithDeck, turn_event_consumers.ResurrectFriendlyTurnDeaths,
    turn_event_consumers.BuffUnattackedOtherMinions, turn_event_consumers.EatOpponentDeckMinion,
    turn_event_consumers.AttackRandomEnemyAndGrow,
    turn_event_consumers.GrowAfterOriginalForcedAttack, jade.SummonJadeGolem,
    destroyed_group_memory.DestroyForDeathrattleGroup,
    destroyed_group_memory.ResummonDestroyedGroups, countered_spell_secrets.CounterReturnSpell,
    countered_spell_secrets.CounterReplaceSpell, death_summon_entries.ResurrectOneHealth,
    death_summon_entries.SummonDormantDeathCopy, death_hand_returns.ReturnDeadMinion,
    death_self_copies.SummonDeathrattleSelfCopy, assemble_faces.CheckAssembledEndCondition,
    dark_gift_echo.CopyReceivedDarkGift, carved_spells.CastCarvedSpell,
    natural_turn_end.RequestNaturalTurnEnd, natural_turn_end.FinishNaturalTurnEnd,
    controlled_turns.RequestControlledTurn, controlled_turns.FinishControlledTurnRequest,
    deck_auras.PutStoredAura, deck_card_plays.PlayTopDeckCards,
    linked_hand_costs.SetRandomHandCostForDeathrattle, linked_hand_costs.RestoreRememberedCost,
    captured_minion_spell_groups.DamageCapturedMinionGroup,
    spell_targets.RandomDestroyEnemySpellGroup, spell_targets.DestroySelectedSpellGroup,
    zones.PutMatchingDeckMinionOnTop, physical_draw_groups.TriggerDrawnDeathrattle,
    assemble_death_programs.ContinueAssembledDeathrattle,
    assemble_corpse_prefixes.ContinueAssembledPaidBattlecry,
    terminal_spell_loops.CastSpellUntilHeroDies,
    destruction_resummon_spells.DestroyForResummonSpells,
    destruction_resummon_spells.CompleteResummonSpells, deathrattle_memory.DiscardForDeathrattle,
    deathrattle_memory.ImprisonForDeathrattle, deathrattle_memory.AwakenRememberedDormancy,
    deathrattle_memory.ShuffleRememberedTargetSpell, zones.DrawSpellsUntilHandFull,
    kidnap_custody.KidnapPlayedMinion, kidnap_custody.ReturnSackCaptive,
)

_STATE_AND_EVENTS = (
    secret_repeats.RepeatSecretBody,
    discovered_spell_casts.CastAffordableDiscoveredSpell, deck_spell_casts.CastRandomDeckSpell,
    discovery_cost_swaps.DeliverCostSwappedSpell, secret_expirations.ExpireSecret,
    draw_transformations.TransformDrawnCard, summoned_attack_targets.TransformAttackedMinion,
    attack_redirects.RandomRedirectAttack,
)


def validate_work(codec, value):
    state = codec.origin_state
    if state is not None:
        kind = type(value)
        if kind in _STATE_ONLY:
            value.validate_in_state(state)
        elif kind in _STATE_AND_REGISTRY:
            value.validate_in_state(state, codec.registry)
        elif kind in _STATE_AND_EVENTS:
            value.validate_in_state(state, codec.registry, codec.origin_events)

    _draw_and_attack(codec, value)
    _targets_and_sources(codec, value)
    _summon_and_resource(codec, value)
    _kindred(codec, value)
    _assembly(codec, value)
    _captured_effects(codec, value)
    _card_references(codec, value)


def validate_proofs(codec, value):
    if type(value) is choose_policies.ChoosePolicyProof:
        choose_policies.validate_proof(value, codec.registry)
    if type(value) is automatic_targets.AutomaticTargetProof:
        automatic_targets.validate_proof(value, codec.registry)
    if type(value) is card_spell_repeats.CardCastRepeatProof:
        card_spell_repeats.validate_automatic_proof(value, codec.registry)
    if type(value) is automatic_spell_groups.AutomaticSpellGroupProof:
        automatic_spell_groups.validate_proof(value, codec.registry)
    if type(value) is whole_card_replays.ReplayAcceptanceProof:
        whole_card_replays.validate_acceptance(value, codec.registry)
    if type(value) is whole_card_replays.ReplaySpellProof:
        whole_card_replays.validate_spell_proof(value, codec.registry)
    if type(value) is whole_card_physical.PhysicalBodyProof:
        whole_card_physical.validate_body_proof(value, codec.registry)
    if type(value) is RuleContext and value.physical is not None:
        if type(value.physical) is not whole_card_physical.PhysicalReplayProgress:
            raise ValueError('Physical callback requires its concrete activation context')
        child = value.state.whole_card_replay_ledger.children[value.physical.child_id - 1]
        if child.physical != value.physical or value.source_id != value.physical.source.entity_id:
            raise ValueError('Physical callback changed its actual current activation context')
    if type(value) is random_split_damage.SplitAcceptanceProof:
        random_split_damage.validate_acceptance(value, codec.registry)
    if type(value) is random_split_damage.SplitPacketProof:
        random_split_damage.validate_packet_proof(value, codec.registry)
    if codec.origin_state is not None:
        if type(value) is kidnap_custody.StoredMinionCustody:
            kidnap_custody.validate_custody(codec.origin_state, codec.registry, value)


def validate_captures(codec, value):
    _event_and_repeat_facts(codec, value)
    _end_turn(codec, value)
    _acceptance(codec, value)
    if type(value) is RuleContext:
        _callback(codec, value)


def _draw_and_attack(codec, value):
    if codec.origin_state is not None:
        if type(value) is secret_expirations.SecretExpiry:
            secret_expirations.validate_value(codec.origin_state, codec.registry, value)
        if type(value) is spell_history.CastFromPool:
            secret_expirations.validate_batch(codec.origin_state, codec.registry, value, allow_closed=True)
    if type(value) is draw_transformations.DrawTransformation and codec.origin_state is not None:
        draw_transformations.validate_transformation(codec.origin_state, codec.registry, value)
    if codec.origin_state is not None:
        if type(value) is native_copy_consumers.DeathrattleDeckPartner:
            native_copy_consumers.validate_deck_partner(codec.origin_state, codec.registry, value)
    if codec.origin_state is not None:
        if type(value) is summon_quantities.SummonByCard and any(
                type(x) is summon_quantities.JadeEntryMaterial for x in value.materials):
            summon_quantities.validate_request(codec.origin_state, codec.registry, value)
    if type(value) is pools.SummonFromPool and value.attack_window is not None and codec.origin_state is not None:
        from .summoned_attack_targets import validate_request
        validate_request(codec.origin_state, codec.registry, value, codec.origin_events)
    if type(value) is attack_substitution.CheckAttackSubstitutes and codec.origin_state is not None:
        from .allocation_facts import validate_allocation
        from .native_attack_targets import original_event
        validate_allocation(codec.origin_state, codec.registry, value.source)
        original_event(codec.origin_state,value.event)


def _targets_and_sources(codec, value):
    if type(value) is draw_cast_grants.GrantedDrawCastBasis and codec.origin_state is not None:
        draw_cast_grants.validate_basis(codec.origin_state, codec.registry, value)
    if type(value) is native_hand_targets.NativeHandTargetProof:
        native_hand_targets.validate_proof(value, codec.registry)
    if type(value) is native_active_targets.NativeActiveTargetProof:
        native_active_targets.validate_proof(value, codec.registry)
    if type(value) is native_attack_targets.NativeAttackTargetProof:
        native_attack_targets.validate_proof(value, codec.registry)
    if type(value) is native_target_acceptance.NativeTargetProof:
        native_target_acceptance.validate_proof(value, codec.registry)
    if type(value) is deck_generation.ShuffleGeneratedCopies and codec.origin_state is not None:
        deck_generation.validate_request(codec.origin_state, codec.registry, value)
    if type(value) is model.BattlecryPayload:
        from .remaining_mana_numbers import validate_payload
        validate_payload(codec.registry, value)
        from .rotating_discovery_classes import validate_payload as validate_discovery_class_payload
        validate_discovery_class_payload(codec.registry, value)
    if type(value) is native_stat_gains.RewardNativeStatGain and codec.origin_state is not None:
        native_stat_gains.validate_request(codec.origin_state, codec.registry, value)
    if type(value) is effects.AddToHand:
        carved_spells.validate_creation(codec.registry, value)
    if type(value) is model.AbilityInstance and value.carved_spell_id is not None:
        carved_spells.validate_ability(codec.registry, value)
    if type(value) is deathrattle_copies.CopiedDeathrattleSource and codec.origin_state is not None:
        deathrattle_copies.validate_material(codec.origin_state, codec.registry, value)
    if type(value) is model.AbilityInstance and value.deathrattle_copied_from is not None and codec.origin_state is not None:
        from .deathrattle_copies import validate_ability as validate_copied_deathrattle_ability
        validate_copied_deathrattle_ability(codec.origin_state, codec.registry, value)
    if type(value) is spell_auras.CastAuraSpell and codec.origin_state is not None:
        spell_auras.validate_instance(codec.origin_state, codec.registry, value.instance)
        if value.player_id != value.instance.spell_aura_player_id:
            raise ValueError('Captured Aura trigger changed its original beneficiary')
    if type(value) is after_play_grants.RunAfterPlay and codec.origin_state is not None:
        after_play_grants.accepted_ability(codec.origin_state, codec.registry, value)
    if codec.origin_state is not None:
        if type(value) is minion_families.UpgradeMinionFamily:
            minion_families.validate_request(codec.origin_state, codec.registry, value, closed=True)
        elif type(value) is minion_families.SummonFamilyMember:
            minion_families.validate_summon(codec.origin_state, codec.registry, value, closed=True)
    if (type(value) is model.PaidTargetObservation and codec.origin_events is not None and
            value.original_event_cursor > len(codec.origin_events)):
        raise ValueError('Original player target cursor exceeds actual retained events')
    if type(value) is dead_minion_shuffles.ShuffleDeadMinion and codec.origin_state is not None:
        dead_minion_shuffles.validate_request(codec.origin_state, codec.registry, value)
    if type(value) is growing_weapon_shuffles.ShuffleGrowingWeapon and codec.origin_state is not None:
        growing_weapon_shuffles.validate_request(codec.origin_state, codec.registry, value)
    if type(value) in (battlecry_weapon_outputs.GenerateBattlecryCard, battlecry_weapon_outputs.GenerateBattlecryWeapon):
        battlecry_weapon_outputs.validate_work(value, codec.registry, codec.origin_state)
    if type(value) is RuleContext and codec.origin_state is not None and codec.origin_events is not None:
        battlecry_weapon_outputs.validate_context(value, codec.origin_state, codec.origin_events)
    if type(value) is adapt_memory.AdaptAndRemember:
        adapt_memory.validate_request(value, codec.registry, codec.origin_state)


def _summon_and_resource(codec, value):
    if type(value) is resolver.BehaviorCall:
        from .named_summon_followups import validate_call as validate_named_call
        validate_named_call(value)
    if (type(value) is effects.GrantDeathrattle and value.deathrattle_memory is not None
            and codec.origin_state is not None):
        from .deathrattle_memory import validate_copy_memory
        validate_copy_memory(codec.origin_state, codec.registry, value.deathrattle_memory)
    if type(value) is effects.SpendResource and value.requires_board_space and codec.origin_state is not None:
        from .summon_quantities import validate_cause
        validate_cause(codec.origin_state, codec.registry, value.on_success[0].cause)
    if type(value) is discovery.HealHeroFromDiscoveredSpell:
        discovery.validate_cost_healing(codec.registry, value)
    if type(value) is discovery.DeliverAndSummonDiscoveredMinion:
        discovery.validate_selected_copy(codec.registry, value)
    if type(value) in (
            spell_target_sequences.FreezeAdjacentThenDestroyDamaged,
            spell_target_sequences.FreezeOriginalGroupMember,
            spell_target_sequences.DestroyDamagedFrozenGroup) and codec.origin_state is not None:
        spell_target_sequences.validate_frozen_group(codec.origin_state, codec.registry, value)
    if type(value) is summon_attack_groups.AttackSummonedGroup:
        summon_attack_groups.validate_request(codec.registry, value, codec.origin_state, codec.origin_events)
    if type(value) is summon_keyword_groups.GrantOutcastSummonedGroup:
        summon_keyword_groups.validate_request(codec.registry, value, codec.origin_state)
    if type(value) is model.AbilityInstance and value.kind == 'corpse_gain':
        from .corpse_gains import validate_ability as validate_corpse_gain_ability
        validate_corpse_gain_ability(codec.registry, value)
    if type(value) is guarded_corpse_spends.SpendCorpsesForMinion and codec.origin_state is not None:
        guarded_corpse_spends.validate_request(codec.origin_state, codec.registry, value)
    if type(value) is corpse_summon_rewards.ResolveCorpseSummons:
        corpse_summon_rewards.validate_request(codec.registry, value)
    if type(value) is corpse_summon_rewards.FinishCorpseSummons:
        corpse_summon_rewards.validate_finish(codec.registry, value, codec.origin_state)
    if type(value) is mana_summon_rewards.SpendManaForSummonedPair:
        mana_summon_rewards.validate_request(codec.registry, value)
    if type(value) is mana_summon_rewards.BuffManaSummonedPair:
        mana_summon_rewards.validate_reward(codec.registry, value, codec.origin_state)


def _kindred(codec, value):
    if type(value) is model.KindredActivation:
        kindred.validate_activation(value, codec.registry)
    if type(value) is kindred.ResolveKindred:
        kindred.validate_request(value, codec.registry)
    if type(value) is kindred.RunKindredComponent:
        kindred.validate_component(value, codec.registry)
        if value.prepared_choice is not None and codec.origin_state is not None:
            from .kindred import validate_preparation
            validate_preparation(codec.origin_state, codec.registry, value.activation)
            if value.prepared_choice.choice.id>=codec.origin_state.next_choice_id:
                raise ValueError('Prepared Kindred group has a future choice identity')
    if type(value) in (effects.RequestChoice,resolver.ResolveChoiceResult)and value.kindred is not None:
        kindred.validate_activation(value.kindred,codec.registry)
        if codec.origin_state is not None:
            from .kindred import validate_preparation
            validate_preparation(codec.origin_state, codec.registry, value.kindred)
            if type(value) is resolver.ResolveChoiceResult and value.result.choice.id>=codec.origin_state.next_choice_id:
                raise ValueError('Sampled Kindred callback has a future choice identity')
    if type(value) is sacrifice.FreezeCapturedMinion and codec.origin_state is not None:
        value.validate_in_state(codec.origin_state)
        if codec.registry.card(value.beneficiary.card_id).kind!=CardType.MINION:
            raise ValueError('Captured freeze requires an actual original minion definition')
    if type(value) is kindred.FinishKindred:
        kindred.validate_activation(value.activation,codec.registry)
    if type(value) is RuleContext and value.kindred is not None:
        kindred.validate_activation(value.kindred,codec.registry)
        old=value.kindred.original
        if(value.source_id,value.player_id,value.target_id)!=(old.source_id,old.player_id,old.target_id):
            raise ValueError('Saved Kindred body changed its original caller')
        from .owner_turns import validate_accepted_prefix
        validate_accepted_prefix(old.state,value.state,codec.registry)


def _assembly(codec, value):
    if type(value) is hand_play_locks.LockHandCard and codec.origin_state is not None:
        hand_play_locks.validate_request(codec.origin_state, codec.registry, value)
    if type(value) is hand_play_locks.TrapRandomHandCards and codec.origin_state is not None:
        hand_play_locks.validate_random_request(codec.origin_state,value)
    if type(value) in (
            physical_draw_groups.ContinuePhysicalDrawGroup,
            physical_draw_groups.CapturePhysicalDrawGroup) and codec.origin_state is not None:
        physical_draw_groups.validate_material(codec.origin_state, codec.registry, value)
    if type(value) is assemble_death_programs.AssembleDeathContinuation:
        assemble_death_programs.validate_material(codec.registry, value)
    if type(value) is assemble_corpse_prefixes.AssemblePaidBattlecryContinuation:
        assemble_corpse_prefixes.validate_material(codec.registry, value)
    if type(value) is assemble_health_prefixes.AssembleHealthContinuation:
        assemble_health_prefixes.validate_material(codec.registry, value)
    if type(value) is assemble_reveals.AssembleRevealContinuation:
        assemble_reveals.validate_material(codec.registry, value)
    if type(value) in (
            assemble_reveals.RevealAssembledPrefix, assemble_reveals.ResolveAssembledRevealResult) and codec.origin_state is not None:
        value.validate_in_state(codec.origin_state, codec.registry)
        if type(value) is assemble_reveals.ResolveAssembledRevealResult and codec.origin_events is not None:
            event=value.context.event
            if event.sequence>len(codec.origin_events)or codec.origin_events[event.sequence-1]!=event:
                raise ValueError('Assembled reveal lost its original committed event')
    if type(value) in (
            assemble_health_prefixes.ApplyAssembledHealthPrefix,
            assemble_health_prefixes.AssembledHealthDamageBatch,
            assemble_health_prefixes.ResolveAssembledHealthResult,
            assemble_health_prefixes.RecheckAssembledHealthResult) and codec.origin_state is not None:
        value.validate_in_state(codec.origin_state, codec.registry)
        if type(value) in (
                assemble_health_prefixes.ResolveAssembledHealthResult,
                assemble_health_prefixes.RecheckAssembledHealthResult) and codec.origin_events is not None:
            event=value.context.event if type(value) is assemble_health_prefixes.ResolveAssembledHealthResult else value.event
            if event.sequence>len(codec.origin_events)or codec.origin_events[event.sequence-1]!=event:
                raise ValueError('Assembly health continuation lost its original committed event')


def _captured_effects(codec, value):
    if type(value) is effects.GrantAura and value.recipient is not None and codec.origin_state is not None:
        from .stat_auras import aura_recipient
        aura_recipient(codec.origin_state, value.recipient)
    if type(value) in (
            next_spell_bodies.ContinueNextSpellBodies, next_spell_bodies.FinishNextSpellBody) and codec.origin_state is not None:
        next_spell_bodies.validate_queued(codec.origin_state, codec.registry, value)
    if type(value) is composed_spells.ResolveComposedSpell and codec.origin_state is not None:
        composed_spells.validate_queued(codec.origin_state, codec.registry, value)
    if type(value) is destruction_resummon_spells.DestroyedSpellGroup and codec.origin_state is not None:
        destruction_resummon_spells.validate_group(codec.origin_state, codec.registry, value)
    if type(value) is destruction_resummon_spells.SpellResummonValue and codec.origin_state is not None:
        destruction_resummon_spells.validate_value(codec.origin_state, codec.registry, value)
    if type(value) in (
            destruction_resources.DestroyMinionsForResources,
            destruction_resources.DestroyMinionsForDiscard,
            destruction_resources.DestroyMinionsForStats,
            destruction_resources.CompleteDestroyedResources) and codec.origin_state is not None:
        destruction_resources.validate_material(codec.origin_state, codec.registry, value)
    if type(value) is source_kills.KillSourceReference and codec.origin_state is not None:
        source_kills.validate_reference(codec.origin_state, codec.registry, value)
    if type(value) is source_kills.ResurrectKilledMinions and codec.origin_state is not None:
        source_kills.validate_effect(codec.origin_state, codec.registry, value)
    if type(value) is sacrifice.DoubleCapturedMinionStats and codec.registry.card(value.beneficiary.card_id).kind != CardType.MINION:
        raise ValueError('Captured doubling requires an original minion definition')
    if type(value) is sacrifice.TransformCapturedMinion and (
            codec.registry.card(value.beneficiary.card_id).kind!=CardType.MINION or
            codec.registry.card(value.card_id).kind!=CardType.MINION):
        raise ValueError('Captured transform requires original and resulting minion definitions')
    if type(value) is sacrifice.BuffCapturedMinionWithStartTrigger:
        codec.registry.behavior(value.behavior_id)
        codec.registry.trigger_condition(value.condition_id)
        if codec.registry.card(value.beneficiary.card_id).kind != CardType.MINION:
            raise ValueError('Numeric/start grant requires an original minion definition')
    if type(value) is attack_policies.GrantAttackPolicy and codec.origin_state is not None:
        value.validate_in_state(codec.origin_state)
        if value.recipient is not None and codec.registry.card(value.recipient.card_id).kind != CardType.MINION:
            raise ValueError('Captured attack recipient requires a minion definition')
    if type(value) is limited_triggers.GrantLimitedTrigger and codec.origin_state is not None:
        value.validate_in_state(codec.origin_state)
        if value.recipient is not None and codec.registry.card(value.recipient.card_id).kind!=CardType.MINION:
            raise ValueError('Captured finite trigger recipient requires a minion definition')
    if type(value) is copy_materials.CapturedCardCopyMaterial and codec.origin_state is not None:
        copy_materials.validate_captured_card_copy(codec.origin_state, codec.registry, value)
    if type(value) is played_minion_copies.PlayedMinionCopyMaterial and codec.origin_state is not None:
        played_minion_copies.validate_material(codec.origin_state, codec.registry, value)
    if codec.origin_state is not None and (
            type(value) is retained_spell_damage.DamageReturningSpell
            or type(value) is spent_spells.ReturnSpentSpell and value.native_value is not None):
        value.validate_in_state(codec.origin_state, codec.registry)
    if type(value) is zones.CopyCard and type(value.card) is model.FrozenPlayedFaceFact and codec.origin_state is not None:
        from .played_card_copies import original_entity
        original_entity(codec.origin_state, codec.registry, value.card)
    if type(value) is zones.CopyCard and type(value.card) is discard_history.DiscardRecord and codec.origin_state is not None:
        discard_history.validate_base_copy(codec.origin_state, codec.registry, value.card)


def _card_references(codec, value):
    if type(value) is player_effects.PlayerEffectDamage and codec.origin_state is not None:
        player_effects.validate_player_damage(codec.origin_state, codec.registry, value)
    if type(value) is player_effects.ConsumePlayerEffect and codec.origin_state is not None:
        player_effects.validate_consumption(codec.origin_state, codec.registry, value)
    if type(value) is model.HandOtherClassMatch:
        from .hand_conditions import validate_hand_other_class_match
        validate_hand_other_class_match(value, codec.registry)
    if type(value) is model.CardDiscoveredTurnMatch:
        from .card_discoveries import validate_turn_match
        validate_turn_match(value, codec.registry)
    if type(value) is model.CostPresenceMatch:
        from .cost_presence import validate_match
        validate_match(value, codec.registry)
    if type(value) is resolver.BehaviorCall:
        from .discard_history import validate_call as validate_discard_call
        validate_discard_call(value, codec.registry)
        from .zones import validate_destroyed_call
        validate_destroyed_call(value, codec.registry)
        from .physical_draw_groups import validate_qualified_call
        validate_qualified_call(value, codec.registry)
        from .assemble_death_programs import validate_call as validate_death_followup
        validate_death_followup(value, codec.registry)
        from .assemble_corpse_prefixes import validate_call as validate_paid_followup
        validate_paid_followup(value, codec.registry)
    if type(value) is effects.RequestChoice:
        reject_injected_choice_controls(value.options)
    if type(value) is model.PrintedAttackPolicyDeclaration:
        from .printed_attack_permits import declaration_spec
        declaration_spec(codec.registry, value)
    if type(value) in (model.SelfPrintedAttackReference, model.PrintedAttackPermitRequest, model.PrintedAttackPermit):
        from .printed_attack_permits import declaration_spec
        declaration = value.reference.declaration if type(value) is model.PrintedAttackPermitRequest else value.declaration
        declaration_spec(codec.registry, declaration, restriction=True)
    if type(value) is model.IntrinsicCostStageFact:
        from .intrinsic_costs import validate_intrinsic_stage_fact
        validate_intrinsic_stage_fact(codec.registry, value)
    if type(value) is model.GeneratedCostQuoteFact:
        from .intrinsic_costs import validate_generated_quote_fact
        validate_generated_quote_fact(codec.registry, value)
    if type(value) is model.FrozenPlayedFaceFact:
        from .owner_turns import validate_face
        validate_face(value, codec.registry)
    if type(value) is model.HeroPowerReference and codec.registry.card(value.card_id).kind != CardType.HERO_POWER:
        raise ValueError('Captured power reference requires a hero power definition')
    if isinstance(value, imbue.Imbue) and value.count:
        codec.registry.imbue_profile(value.profile_id)
    if type(value) is pools.GenerateFromCandidates:
        pools.validate_hand_candidates(codec.registry, value.card_ids)
        if codec.origin_state is not None and value.source_id is not None and value.source_id not in codec.origin_state.entities:
            raise ValueError('Finite hand generation has an unknown original source')
    if isinstance(value, pools.SummonFromCandidates):
        pools.validate_summon_candidates(codec.registry, value.card_ids)
    if type(value) is zones.DrawMatching:
        for card_id in value.card_ids: codec.registry.card(card_id)
    if type(value) is producer_amounts.AcceptedProducerAmount:
        producer_amounts.validate(codec.registry, value)
    if type(value) is ordered_summon_groups.OrderedGroupSelection:
        ordered_summon_groups.validate_selection(codec.registry, value)
    if type(value) is ordered_group_batches.SummonOrderedGroup:
        ordered_group_batches.request_profile(codec.registry, value)
    if type(value) is model.SummonProducerProfile and codec.registry.summon_producer_profile(value.id)!=value:
        raise ValueError('Captured logical producer profile differs from its registry')


def _event_and_repeat_facts(codec, value):
    if type(value) is model.EquippedWeaponReference and codec.registry.card(value.card_id).kind!=model.CardType.WEAPON:
        raise ValueError('Equipped weapon frame reference requires a Weapon definition')
    if type(value) is model.Event:
        from .zones import destruction_result
        destroyed = destruction_result(value)
        if destroyed is not None and codec.registry.card(destroyed.card.card_id).kind != destroyed.kind:
            raise ValueError('Stored destruction frame event changed its original type')
        from .resources import armor_loss_result, mana_consumption_result
        armor_loss_result(value)
        mana_consumption_result(value)
        from .mana_exhaustion import payment_available
        payment_available(value)
        if value.kind=='hero_health_set':
            from .hero_health_history import validate_health_set_event
            validate_health_set_event(value)
        from .equipment import weapon_transfer_reference
        ref=weapon_transfer_reference(value)
        if ref is not None and codec.registry.card(ref.card_id).kind!=model.CardType.WEAPON:
            raise ValueError('Weapon transfer frame event changed its original type')
    if type(value) is RuleContext:
        from .resources import mana_consumption_result
        row=mana_consumption_result(value.event)
        if row is not None and (row.id>len(value.state.mana_consumption_history) or value.state.mana_consumption_history[row.id-1]!=row):
            raise ValueError('Mana callback lost its original captured consumption')
        if value.event is not None and value.event.kind=='hero_health_set':
            from .hero_health_history import validate_event as validate_hero_event
            validate_hero_event(value.state,value.event)
    if type(value) in (model.SpellRepeatSpec, model.BattlecryRepeatSpec,
                       model.ComboRepeatSpec, model.DeathrattleRepeatSpec,
                       model.HeroPowerRepeatSpec, model.EndTurnRepeatSpec):
        from .repeat_source_conditions import validate_source_declaration
        validate_source_declaration(codec.registry, value)
    if type(value) is model.BattlecryRecipient:
        if codec.registry.card(value.card_id).kind != value.kind:
            raise ValueError('Captured Battlecry recipient differs from its registered physical kind')
    if type(value) is model.ComboRecipient:
        if codec.registry.card(value.card_id).kind != value.kind:
            raise ValueError('Captured Combo recipient differs from its registered physical kind')
    if type(value) is model.DeathrattleRecipient:
        if codec.registry.card(value.card_id).kind != value.kind:
            raise ValueError('Captured Deathrattle recipient differs from its registered physical kind')
    if type(value) is model.DeathrattleRepeatContributor:
        if codec.registry.card(value.card_id).kind != CardType.MINION:
            raise ValueError('Captured Deathrattle repeat source requires a minion carrier')
    if type(value) is model.RepeatSourceEligibility:
        codec.registry.repeat_witness_profile(value.profile_id)
    if type(value) is model.RepeatWitnessProfile:
        if codec.registry.repeat_witness_profile(value.id) != value:
            raise ValueError('Captured repeat witness profile differs from its registry')


def _end_turn(codec, value):
    if type(value) is model.EndTurnRequest:
        codec.registry.end_turn_profile(value.profile_id)
    if type(value) is getattr(model, 'EndTurnProducerRequest', None):
        codec.registry.end_turn_candidate_profile(value.candidate_profile_id)
        codec.registry.end_turn_profile(value.activation_profile_id)
    if type(value) is getattr(model, 'EndTurnCarrier', None):
        if value.kind == 'player_effect':
            codec.registry.player_effect(value.player_effect.spec_id)
        else:
            kinds = {CardType.MINION: 'minion', CardType.WEAPON: 'weapon',
                     CardType.HERO_POWER: 'hero_power', CardType.LOCATION: 'location'}
            if kinds.get(codec.registry.card(value.card_id).kind) != value.kind:
                raise ValueError('End-turn carrier differs from its registered physical card kind')
    if type(value) is getattr(model, 'EndTurnSelection', None):
        codec.registry.end_turn_candidate_profile(value.request.candidate_profile_id)
        codec.registry.end_turn_profile(value.request.activation_profile_id)
        # The selection receipt is independently checkable, even when
        # later bodies have already advanced the game's shared RNG.
        import random
        probe = random.Random()
        probe.setstate(value.rng_before)
        selected = probe.choice(value.candidates) if value.candidates else None
        if selected != value.selected or probe.getstate() != value.rng_after:
            raise ValueError('End-turn selection differs from its one recorded random draw')
    if type(value) is model.EndTurnActivation:
        codec.registry.card(value.issuer_card_id)
        if value.request is not None:
            profile = codec.registry.end_turn_profile(value.request.profile_id)
            if profile.kind != value.kind:
                raise ValueError('End-turn activation differs from its registered profile kind')
        if value.selection is not None:
            request = value.selection.request
            codec.registry.end_turn_candidate_profile(request.candidate_profile_id)
            profile = codec.registry.end_turn_profile(request.activation_profile_id)
            if value.request is None or value.request.profile_id != request.activation_profile_id or profile.kind != value.kind:
                raise ValueError('End-turn selection differs from its registered activation profile')


def _acceptance(codec, value):
    if type(value) is deathrattles.FinishDeathrattleBatch:
        deathrattles.validate_acceptance(value, codec.registry)
    if type(value) is battlecry_repeats.FinishBattlecryAcceptance:
        battlecry_repeats.validate_acceptance(value, codec.registry)
    if type(value) is combo_acceptance.FinishComboAcceptance:
        combo_acceptance.validate_acceptance(value, codec.registry)
    if type(value) is spell_acceptance.FinishSpellAcceptance:
        spell_acceptance.validate_acceptance(value, codec.registry)
    if type(value) is paid_hand_acceptance.PaidHandCostProof:
        from .spell_cost_proof import _validate_hand_cost_proof
        _validate_hand_cost_proof(value, codec.registry, proof_type=paid_hand_acceptance.PaidHandCostProof)
    if type(value) is paid_hand_acceptance.FinishPaidHandAcceptance:
        paid_hand_acceptance.validate_tail(value, codec.registry)
    if type(value) is paid_hand_acceptance.PaidHandChoiceBoundaryProof:
        paid_hand_acceptance.validate_choice_boundary_proof(value, codec.registry)
    if type(value) is resolver.ResolutionFrame:
        paid_hand_acceptance.validate_choice_boundary_proof(value.paid_hand_choice_boundary, codec.registry)
        if value.paid_hand_choice_boundary.state.pending_choice.id != value.choice_id:
            raise ValueError('Frame differs from its complete original choice boundary')
    if type(value) is spell_cost_proof.HandPlayCostProof:
        spell_cost_proof.validate_hand_cost_proof(value, codec.registry)
    if type(value) is hero_powers.FinishHeroPower:
        hero_powers.validate_acceptance(value, codec.registry)
    if type(value) is end_turns.FinishEndTurnBatch:
        end_turn_acceptance.validate_acceptance(value, codec.registry)
    if type(value) is paid_hand_acceptance.PaidHandChoiceBoundaryProof:
        from . import (pool_summons, ordered_group_batches, discovery_summons,
                       recruit_summons, resurrection_summons)
        summon_quantities.validate_frame_references(value.state, codec.registry, value.work)
        for module in (pool_summons, ordered_group_batches, discovery_summons,
                       recruit_summons, resurrection_summons):
            module.validate_frame_references(value.state, codec.registry, value)
        validate_work_references(value.state, codec.registry, value.work)


def validate_work_references(state, registry, work):
    from . import stat_relations, tribes, health_floors, health_loss_floors
    for module in (stat_relations, tribes, health_floors, health_loss_floors):
        module.validate_frame_references(state, registry, work)


def _callback(codec, value):
    hand_history.validate_context(value, codec.origin_state, codec.origin_events)
    if value.event is not None and value.event.kind == composed_locations.STEP:
        composed_locations.component_context(value, codec.registry)
        if codec.origin_events is not None and (value.event.sequence > len(codec.origin_events) or
                codec.origin_events[value.event.sequence - 1] != value.event):
            raise ValueError('Location component frame lost its actual original cursor event')
    discard_history.validate_context(value, codec.registry)
    zones.validate_destroyed_context(value, codec.registry)
    if (value.trigger is not None and value.trigger.kind == 'on_destroyed' and codec.origin_events is not None and
            (value.event.sequence > len(codec.origin_events) or
             codec.origin_events[value.event.sequence-1] != value.event)):
        raise ValueError('Native destroyed frame lost its actual original event')
    deathrattles.validate_context(value, codec.registry)
    if value.paid_battlecry_followup is not None:
        from .assemble_corpse_prefixes import validate_context as validate_paid_context
        validate_paid_context(value, codec.registry)
    power_payloads.validate_context(value, codec.registry)
    end_turns.validate_context(value, codec.registry)
    invoke.validate_context(value, codec.registry)
    if codec.deck_origin is not None and deck_origin(value.state) != codec.deck_origin:
        raise ValueError('Captured starting deck facts differ from the match origin')
    if type(value.rewind_attempt) is not int or value.rewind_attempt < 0:
        raise ValueError('Invalid captured Rewind attempt')
    if (value.source_id not in value.state.entities or
            (value.target_id is not None and value.target_id not in value.state.entities)):
        raise ValueError('Captured context references a missing entity')
    if value.event is not None and value.event.action > value.state.action_number:
        raise ValueError('Captured event is newer than its context')
    if value.death is not None and value.death not in value.state.death_history:
        raise ValueError('Captured death record is absent from its context')
    if value.choice is not None and value.choice.choice.id >= value.state.next_choice_id:
        raise ValueError('Captured choice result is newer than its context')
    if value.window is not None and value.window not in value.state.action_windows:
        raise ValueError('Captured action window is absent from its context')
    if value.play is not None and value.play not in value.state.play_history:
        raise ValueError('Captured play record is absent from its context')
    if value.cast is not None and value.cast not in value.state.cast_history:
        raise ValueError('Captured spell cast is absent from its context')
    if value.combo is not None and value.combo not in value.state.combo_history:
        raise ValueError('Captured Combo is absent from its context')
    if value.battlecry is not None and value.battlecry not in value.state.battlecry_history:
        raise ValueError('Captured Battlecry is absent from its context')
    if value.power is not None and value.power not in value.state.hero_power_history:
        raise ValueError('Captured hero power is absent from its context')
    if value.draw is not None and value.draw not in value.state.draw_history:
        raise ValueError('Captured draw is absent from its context')
    physical_draw_groups.validate_qualified_context(value, codec.registry)
    if value.trigger is not None and value.trigger not in value.source.abilities and not end_turns.started_extra_context(value):
        raise ValueError('Captured trigger instance is absent from its source')
    if value.player_effect is not None:
        effect = value.player_effect
        effect.__post_init__()
        if effect.source_allocation is not None:
            from .allocation_facts import allocation_from_payload,validate_allocation
            validate_allocation(value.state,codec.registry,allocation_from_payload(effect.source_allocation))
            if effect.source_player_id!=value.player_id:
                raise ValueError('Captured player health source changed beneficiary')
        spec = codec.registry.player_effect(effect.spec_id)
        if spec.capture_health_source and effect.source_allocation is None:
            raise ValueError('Captured Sigil context lost its declared original health source')
        codec.registry.card(effect.source_card_id)
        from .aura_duration import maximum_duration
        maximum = maximum_duration(codec.registry, effect, value.state, value.player_id)
        if (effect.source_id != value.source_id or effect.id >= value.state.next_attachment_id or
                effect.created_turn > value.state.turn or effect.entered_order >= value.state.next_order or
                (effect.remaining_turns is None) != (spec.duration is None) or
                (spec.duration is not None and effect.remaining_turns > maximum)):
            raise ValueError('Invalid captured player effect provenance')
