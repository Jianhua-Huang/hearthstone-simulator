"""Incremental constructed content; this package does not certify a formal pool."""

from dataclasses import replace
import json
from pathlib import Path

from hs_sim.engine.model import CardDefinition, CardType, Keyword
from hs_sim.engine.pools import PoolCard
from hs_sim.engine.representative import build_registry as build_representative_registry
from .metadata import metadata_from_record, validate_race_pin
from hs_sim.targets import TargetValidationError, canonical_digest
from hs_sim.engine.build_templates import templated


CONTENT_VERSION = "constructed-cn37-preview-v796"
BATCH_PATH = Path(__file__).resolve().parents[2] / "data/cards/keyword-minions-v1.json"
# Assigned from the reviewed, complete records; runtime never interprets text.
BATCH_HASH = "bbc6595dd309cb5017576d675e597181c8fcd0d55eec386a648c85fedc79262e"
SUPPORTED_KEYWORDS = frozenset((
    Keyword.TAUNT, Keyword.DIVINE_SHIELD, Keyword.CHARGE, Keyword.RUSH,
    Keyword.WINDFURY, Keyword.POISONOUS, Keyword.LIFESTEAL, Keyword.STEALTH,
    Keyword.REBORN, Keyword.ELUSIVE,
))


def load_batch():
    data = json.loads(BATCH_PATH.read_text(encoding="utf-8"))
    if canonical_digest(data) != BATCH_HASH:
        raise TargetValidationError("Constructed card batch differs from its pinned reviewed records")
    return data


def register_keyword_minions(registry):
    """Install only finite reviewed recipes, preserving explicit core identities."""
    for row in load_batch()["cards"]:
        raw, recipe = row["record"], row["recipe"]
        if raw["type"] != "MINION" or raw["collectible"] is not True:
            raise TargetValidationError("Keyword batch requires collectible minion records")
        if canonical_digest(raw) != row["record_sha256"]:
            raise TargetValidationError("Reviewed card record differs from its pinned identity")
        keywords = tuple(Keyword(value) for value in recipe["keywords"])
        if set(keywords) - SUPPORTED_KEYWORDS or len(set(keywords)) != len(keywords):
            raise TargetValidationError("Unsupported or duplicate ordinary keyword recipe")
        for field in ("cost", "attack", "health"):
            if type(recipe[field]) is not int or recipe[field] < (1 if field == "health" else 0):
                raise TargetValidationError("Reviewed printed stats must be explicit integers")
            if raw[field] != recipe[field] and not (
                field == "cost" and raw[field] is None and recipe[field] == 0
                and raw["id"] in ("CORE_CS2_231", "CORE_ICC_023")
            ):
                raise TargetValidationError("Recipe stats differ from reviewed printed values")
        metadata = replace(metadata_from_record(raw), deck_identity=recipe["deck_identity"])
        definition = CardDefinition(
            raw["id"], raw["name"], CardType.MINION,
            cost=recipe["cost"], attack=recipe["attack"], health=recipe["health"],
            keywords=keywords, metadata=metadata,
        )
        registry.register_card(definition)
        # Eligibility metadata is available, but no partial formal pool is built.
        registry.register_pool_card(PoolCard.from_definition(definition))


@templated
def build_registry():
    validate_race_pin()
    from .conditional_health_cards import load_batch as load_conditional_health_batch
    known_unrarified = tuple(row['record']['id'] for row in load_conditional_health_batch()['known_unrarified_legacy'])
    from .basic_hero_roles import representative_initial_bindings
    from .constructed_metadata_catalog import metadata_overrides,register_reviewed_pool_metadata
    registry = build_representative_registry(version=CONTENT_VERSION, known_unrarified_ids=known_unrarified,
        initial_hero_power_bindings=representative_initial_bindings(),defer_validation=True,
        metadata_overrides=metadata_overrides(),constructed_card_spell_sources=True)
    from .demon_zone_cards import register_demon_zone_cards
    register_demon_zone_cards(registry)
    from .hand_mirror_cards import register_hand_mirror_cards
    register_hand_mirror_cards(registry)
    register_keyword_minions(registry)
    from .health_cards import register_health_cards
    register_health_cards(registry)
    from .economy_cards import register_economy_cards
    register_economy_cards(registry)
    from .utility_cards import register_utility_cards
    register_utility_cards(registry)
    from .conditional_cards import register_conditional_cards
    register_conditional_cards(registry)
    from .zone_cards import register_zone_cards
    register_zone_cards(registry)
    from .recruit_cards import register_recruit_cards
    register_recruit_cards(registry)
    from .recruit_followup_cards import register_recruit_followup_cards
    register_recruit_followup_cards(registry)
    from .presence_cost_cards import register_presence_cost_cards
    register_presence_cost_cards(registry)
    from .next_cost_cards import register_next_cost_cards
    register_next_cost_cards(registry)
    from .quantity_cost_cards import register_quantity_cost_cards
    register_quantity_cost_cards(registry)
    from .return_hand_cards import register_return_hand_cards
    register_return_hand_cards(registry)
    from .core_secret_cards import register_core_secret_cards
    register_core_secret_cards(registry)
    from .excess_secret_cards import register_excess_secret_cards
    register_excess_secret_cards(registry)
    from .reactive_secret_cards import register_reactive_secret_cards
    register_reactive_secret_cards(registry)
    from .infinite_secret_cards import register_infinite_secret_cards
    register_infinite_secret_cards(registry)
    from .health_followup_cards import register_health_followup_cards
    register_health_followup_cards(registry)
    from .native_followup_cards import register_native_followup_cards
    register_native_followup_cards(registry)
    from .health_sequence_cards import register_health_sequence_cards
    register_health_sequence_cards(registry)
    from .spell_target_cards import register_spell_target_cards
    register_spell_target_cards(registry)
    from .health_resource_cards import register_health_resource_cards
    register_health_resource_cards(registry)
    from .health_beneficiary_cards import register_health_beneficiary_cards
    register_health_beneficiary_cards(registry)
    from .original_material_cards import register_original_material_cards
    register_original_material_cards(registry)
    from .conditional_health_cards import register_conditional_health_cards
    register_conditional_health_cards(registry)
    from .spell_sequence_cards import register_spell_sequence_cards
    register_spell_sequence_cards(registry)
    from .stat_draw_cards import register_stat_draw_cards
    register_stat_draw_cards(registry)
    from .native_end_cards import register_native_end_cards
    register_native_end_cards(registry)
    from .basic_trigger_cards import register_basic_trigger_cards
    register_basic_trigger_cards(registry)
    from .death_followup_cards import register_death_followup_cards
    register_death_followup_cards(registry)
    from .simple_battlecry_cards import register_simple_battlecry_cards
    register_simple_battlecry_cards(registry)
    from .conditional_battlecry_cards import register_conditional_battlecry_cards
    register_conditional_battlecry_cards(registry)
    from .targeted_battlecry_cards import register_targeted_battlecry_cards
    register_targeted_battlecry_cards(registry)
    from .persistent_economy_cards import register_persistent_economy_cards
    register_persistent_economy_cards(registry)
    from .player_period_cards import register_player_period_cards
    register_player_period_cards(registry)
    from .qualified_next_cards import register_qualified_next_cards
    register_qualified_next_cards(registry)
    from .static_provider_cards import register_static_provider_cards
    register_static_provider_cards(registry)
    from .reactive_growth_cards import register_reactive_growth_cards
    register_reactive_growth_cards(registry)
    from .trigger_source_cards import register_trigger_source_cards
    register_trigger_source_cards(registry)
    from .attack_followup_cards import register_attack_followup_cards
    register_attack_followup_cards(registry)
    from .physical_zone_cards import register_physical_zone_cards
    register_physical_zone_cards(registry)
    from .history_recovery_cards import register_history_recovery_cards
    register_history_recovery_cards(registry)
    from .native_random_damage_cards import register_native_random_damage_cards
    register_native_random_damage_cards(registry)
    from .native_weapon_turn_draw_cards import register_native_weapon_turn_draw_cards
    register_native_weapon_turn_draw_cards(registry)
    from .fixed_companion_cards import register_fixed_companion_cards
    register_fixed_companion_cards(registry)
    from .granted_deathrattle_cards import register_granted_deathrattle_cards
    register_granted_deathrattle_cards(registry)
    from .physical_draw_cards import register_physical_draw_cards
    register_physical_draw_cards(registry)
    from .draw_retention_cards import register_draw_retention_cards
    register_draw_retention_cards(registry)
    from .held_draw_cards import register_held_draw_cards
    register_held_draw_cards(registry)
    from .six_cost_native_cards import register_six_cost_native_cards
    register_six_cost_native_cards(registry)
    from .deck_history_native_cards import register_deck_history_native_cards
    register_deck_history_native_cards(registry)
    from .shuffle_native_cards import register_shuffle_native_cards
    register_shuffle_native_cards(registry)
    from .summon_beneficiary_cards import register_summon_beneficiary_cards
    register_summon_beneficiary_cards(registry)
    from .entry_native_cards import register_entry_native_cards
    register_entry_native_cards(registry)
    from .beast_trigger_native_cards import register_beast_trigger_native_cards
    register_beast_trigger_native_cards(registry)
    from .stored_growth_native_cards import register_stored_growth_native_cards
    register_stored_growth_native_cards(registry)
    from .native_reborn_fire_draw_cards import register_native_reborn_fire_draw_cards
    register_native_reborn_fire_draw_cards(registry)
    from .renferal_native_cards import register_renferal_native_cards
    register_renferal_native_cards(registry)
    from .mirrex_native_cards import register_mirrex_native_cards
    register_mirrex_native_cards(registry)
    from .one_cost_basic_cards import register_one_cost_basic_cards
    register_one_cost_basic_cards(registry)
    from .native_conditional_cards import register_native_conditional_cards
    register_native_conditional_cards(registry)
    from .basic_hero_roles import register_basic_hero_roles
    register_basic_hero_roles(registry)
    from .played_minion_keyword_cards import register_played_minion_keyword_cards
    register_played_minion_keyword_cards(registry)
    from .full_board_dormancy_cards import register_full_board_dormancy_cards
    register_full_board_dormancy_cards(registry)
    from .native_deathrattle_memory_cards import register_native_deathrattle_memory_cards
    register_native_deathrattle_memory_cards(registry)
    from .kindred_murloc_cards import register_kindred_murloc_cards
    register_kindred_murloc_cards(registry)
    from .self_target_spell_cards import register_self_target_spell_cards
    register_self_target_spell_cards(registry)
    from .next_play_price_cards import register_next_play_price_cards
    register_next_play_price_cards(registry)
    from .fixed_shuffle_followup_cards import register_fixed_shuffle_followup_cards
    register_fixed_shuffle_followup_cards(registry)
    from .imp_entry_followup_cards import register_imp_entry_followup_cards
    register_imp_entry_followup_cards(registry)
    from .kindred_component_cards import register_kindred_component_cards
    register_kindred_component_cards(registry)
    from .numeric_resource_cards import register_numeric_resource_cards
    register_numeric_resource_cards(registry)
    from .temporal_effect_cards import register_temporal_effect_cards
    register_temporal_effect_cards(registry)
    from .corpse_summon_cards import register_corpse_summon_cards
    register_corpse_summon_cards(registry)
    from .corpse_trigger_choice_cards import register_corpse_trigger_choice_cards
    register_corpse_trigger_choice_cards(registry)
    from .corpse_consumer_native_cards import register_corpse_consumer_native_cards
    register_corpse_consumer_native_cards(registry)
    from .hero_corpse_rescue_cards import register_hero_corpse_rescue_cards
    register_hero_corpse_rescue_cards(registry)
    from .blood_rune_native_cards import register_blood_rune_native_cards
    register_blood_rune_native_cards(registry)
    from .undead_native_cards import register_undead_native_cards
    register_undead_native_cards(registry)
    from .undead_resource_native_cards import register_undead_resource_native_cards
    register_undead_resource_native_cards(registry)
    from .five_cost_native_cards import register_five_cost_native_cards
    register_five_cost_native_cards(registry)
    from .kindred_hand_bonus_cards import register_kindred_hand_bonus_cards
    register_kindred_hand_bonus_cards(registry)
    from .public_effect_consumer_cards import register_public_effect_consumer_cards
    register_public_effect_consumer_cards(registry)
    from .conditional_consumer_cards import register_conditional_consumer_cards
    register_conditional_consumer_cards(registry)
    from .native_health_attack_provider_cards import register_native_health_attack_provider_cards
    register_native_health_attack_provider_cards(registry)
    from .fixed_named_followup_cards import register_fixed_named_followup_cards
    register_fixed_named_followup_cards(registry)
    from .stored_dark_gift_source import register_stored_dark_gift_source
    register_stored_dark_gift_source(registry)
    from .dragon_native_effect_cards import register_dragon_native_effect_cards
    register_dragon_native_effect_cards(registry)
    from .parallel_trial_p01_cards import register_parallel_trial_p01_cards
    register_parallel_trial_p01_cards(registry)
    from .native_draw_followup_cards import register_native_draw_followup_cards
    register_native_draw_followup_cards(registry)
    from .simple_followup_p02_cards import register_simple_followup_p02_cards
    register_simple_followup_p02_cards(registry)
    from .native_discard_rewind_cards import register_native_discard_rewind_cards
    register_native_discard_rewind_cards(registry)
    from .simple_choice_p03_cards import register_simple_choice_p03_cards
    register_simple_choice_p03_cards(registry)
    from .native_weapon_choice_cards import register_native_weapon_choice_cards
    register_native_weapon_choice_cards(registry)
    from .simple_fixed_p04_cards import register_simple_fixed_p04_cards
    register_simple_fixed_p04_cards(registry)
    from .random_minion_keyword_cards import register_random_minion_keyword_cards
    register_random_minion_keyword_cards(registry)
    from .current_stored_tribe_cards import register_current_stored_tribe_cards
    register_current_stored_tribe_cards(registry)
    from .simple_native_p05_cards import register_simple_native_p05_cards
    register_simple_native_p05_cards(registry)
    from .discard_derived_stat_cards import register_discard_derived_stat_cards
    register_discard_derived_stat_cards(registry)
    from .simple_timing_p06_cards import register_simple_timing_p06_cards
    register_simple_timing_p06_cards(registry)
    from .native_timed_grant_cards import register_native_timed_grant_cards
    register_native_timed_grant_cards(registry)
    from .simple_temporal_p07_cards import register_simple_temporal_p07_cards
    register_simple_temporal_p07_cards(registry)
    from .stored_spell_bonus_cards import register_stored_spell_bonus_cards
    register_stored_spell_bonus_cards(registry)
    from .created_spell_bonus_cards import register_created_spell_bonus_cards
    register_created_spell_bonus_cards(registry)
    from .simple_herald_p08_cards import register_simple_herald_p08_cards
    register_simple_herald_p08_cards(registry)
    from .non_spell_split_cards import register_non_spell_split_cards
    register_non_spell_split_cards(registry)
    from .simple_reactive_p09_cards import register_simple_reactive_p09_cards
    register_simple_reactive_p09_cards(registry)
    from .captured_attack_grant_cards import register_captured_attack_grant_cards
    register_captured_attack_grant_cards(registry)
    from .simple_conditional_p10_cards import register_simple_conditional_p10_cards
    register_simple_conditional_p10_cards(registry)
    from .played_school_target_cards import register_played_school_target_cards
    register_played_school_target_cards(registry)
    from .simple_native_p11_cards import register_simple_native_p11_cards
    register_simple_native_p11_cards(registry)
    from .native_discard_memory_cards import register_native_discard_memory_cards
    register_native_discard_memory_cards(registry)
    from .simple_followup_p12_cards import register_simple_followup_p12_cards
    register_simple_followup_p12_cards(registry)
    from .native_shred_treant_cards import register_native_shred_treant_cards
    register_native_shred_treant_cards(registry)
    from .simple_followup_p13_cards import register_simple_followup_p13_cards
    register_simple_followup_p13_cards(registry)
    from .native_combat_copy_cards import register_native_combat_copy_cards
    register_native_combat_copy_cards(registry)
    from .simple_followup_p14_cards import register_simple_followup_p14_cards
    register_simple_followup_p14_cards(registry)
    from .native_cast_target_cards import register_native_cast_target_cards
    register_native_cast_target_cards(registry)
    from .simple_followup_p15_cards import register_simple_followup_p15_cards
    register_simple_followup_p15_cards(registry)
    from .simple_followup_p16_cards import register_simple_followup_p16_cards
    register_simple_followup_p16_cards(registry)
    from .complex_dream_cards import register_complex_dream_cards
    register_complex_dream_cards(registry)
    from .simple_followup_p17_cards import register_simple_followup_p17_cards
    register_simple_followup_p17_cards(registry)
    from .fixed_dream_source import register_fixed_dream_source
    register_fixed_dream_source(registry)
    from .simple_followup_p18_cards import register_simple_followup_p18_cards
    register_simple_followup_p18_cards(registry)
    from .native_kindred_target_cards import register_native_kindred_target_cards
    register_native_kindred_target_cards(registry)
    from .simple_followup_p19_cards import register_simple_followup_p19_cards
    register_simple_followup_p19_cards(registry)
    from .native_kindred_destruction_cards import register_native_kindred_destruction_cards
    register_native_kindred_destruction_cards(registry)
    from .simple_followup_p20_cards import register_simple_followup_p20_cards
    register_simple_followup_p20_cards(registry)
    from .simple_followup_p21_cards import register_simple_followup_p21_cards
    register_simple_followup_p21_cards(registry)
    from .deathrattle_inheritance_cards import register_deathrattle_inheritance_cards
    register_deathrattle_inheritance_cards(registry)
    from .simple_followup_p22_cards import register_simple_followup_p22_cards
    register_simple_followup_p22_cards(registry)
    from .native_killer_transform_cards import register_native_killer_transform_cards
    register_native_killer_transform_cards(registry)
    from .simple_followup_p23_cards import register_simple_followup_p23_cards
    register_simple_followup_p23_cards(registry)
    from .combined_shatter_generation_cards import register_combined_shatter_generation_cards
    register_combined_shatter_generation_cards(registry)
    from .simple_followup_p24_cards import register_simple_followup_p24_cards
    register_simple_followup_p24_cards(registry)
    from .simple_followup_p25_cards import register_simple_followup_p25_cards
    register_simple_followup_p25_cards(registry)
    from .simple_followup_p26_cards import register_simple_followup_p26_cards
    register_simple_followup_p26_cards(registry)
    from .simple_followup_p27_cards import register_simple_followup_p27_cards
    register_simple_followup_p27_cards(registry)
    from .discovery_cost_heal_cards import register_discovery_cost_heal_cards
    register_discovery_cost_heal_cards(registry)
    from .simple_followup_p28_cards import register_simple_followup_p28_cards
    register_simple_followup_p28_cards(registry)
    from .conditional_pool_consumer_cards import register_conditional_pool_consumer_cards
    register_conditional_pool_consumer_cards(registry)
    from .simple_followup_p29_cards import register_simple_followup_p29_cards
    register_simple_followup_p29_cards(registry)
    from .discovery_summon_freeze_cards import register_discovery_summon_freeze_cards
    register_discovery_summon_freeze_cards(registry)
    from .simple_followup_p30_cards import register_simple_followup_p30_cards
    register_simple_followup_p30_cards(registry)
    from .discovered_minion_copy_cards import register_discovered_minion_copy_cards
    register_discovered_minion_copy_cards(registry)
    from .simple_followup_p31_cards import register_simple_followup_p31_cards
    register_simple_followup_p31_cards(registry)
    from .discovered_minion_grant_cards import register_discovered_minion_grant_cards
    register_discovered_minion_grant_cards(registry)
    from .simple_followup_p32_cards import register_simple_followup_p32_cards
    register_simple_followup_p32_cards(registry)
    from .temporary_pool_minion_cards import register_temporary_pool_minion_cards
    register_temporary_pool_minion_cards(registry)
    from .pool_entry_keyword_cards import register_pool_entry_keyword_cards
    register_pool_entry_keyword_cards(registry)
    from .simple_followup_p33_cards import register_simple_followup_p33_cards
    register_simple_followup_p33_cards(registry)
    from .random_silence_destruction_cards import register_random_silence_destruction_cards
    register_random_silence_destruction_cards(registry)
    from .simple_followup_p34_cards import register_simple_followup_p34_cards
    register_simple_followup_p34_cards(registry)
    from .generated_minion_stat_cards import register_generated_minion_stat_cards
    register_generated_minion_stat_cards(registry)
    from .simple_followup_p35_cards import register_simple_followup_p35_cards
    register_simple_followup_p35_cards(registry)
    from .native_dark_gift_generation_cards import register_native_dark_gift_generation_cards
    register_native_dark_gift_generation_cards(registry)
    from .simple_followup_p36_cards import register_simple_followup_p36_cards
    register_simple_followup_p36_cards(registry)
    from .kindred_dark_gift_cards import register_kindred_dark_gift_cards
    register_kindred_dark_gift_cards(registry)
    from .simple_followup_p37_cards import register_simple_followup_p37_cards
    register_simple_followup_p37_cards(registry)
    from .native_ability_discovery_cards import register_native_ability_discovery_cards
    register_native_ability_discovery_cards(registry)
    from .simple_followup_p38_cards import register_simple_followup_p38_cards
    register_simple_followup_p38_cards(registry)
    from .native_dreadseed_cards import register_native_dreadseed_cards
    register_native_dreadseed_cards(registry)
    from .simple_followup_p39_cards import register_simple_followup_p39_cards
    register_simple_followup_p39_cards(registry)
    from .native_smoke_discovery_cards import register_native_smoke_discovery_cards
    register_native_smoke_discovery_cards(registry)
    from .simple_followup_p40_cards import register_simple_followup_p40_cards
    register_simple_followup_p40_cards(registry)
    from .native_gift_copy_cards import register_native_gift_copy_cards
    register_native_gift_copy_cards(registry)
    from .simple_followup_p41_cards import register_simple_followup_p41_cards
    register_simple_followup_p41_cards(registry)
    from .pool_entry_dormancy_cards import register_pool_entry_dormancy_cards
    register_pool_entry_dormancy_cards(registry)
    from .simple_followup_p42_cards import register_simple_followup_p42_cards
    register_simple_followup_p42_cards(registry)
    from .printed_outcast_study_cards import register_printed_outcast_study_cards
    register_printed_outcast_study_cards(registry)
    from .simple_followup_p43_cards import register_simple_followup_p43_cards
    register_simple_followup_p43_cards(registry)
    from .cosmic_manifestation_cards import register_cosmic_manifestation_cards
    register_cosmic_manifestation_cards(registry)
    from .hero_outcast_immunity_cards import register_hero_outcast_immunity_cards
    register_hero_outcast_immunity_cards(registry)
    from .simple_followup_p45_cards import register_simple_followup_p45_cards
    register_simple_followup_p45_cards(registry)
    from .native_outcast_summon_cards import register_native_outcast_summon_cards
    register_native_outcast_summon_cards(registry)
    from .simple_followup_p46_cards import register_simple_followup_p46_cards
    register_simple_followup_p46_cards(registry)
    from .native_corpse_spell_summon_cards import register_native_corpse_spell_summon_cards
    register_native_corpse_spell_summon_cards(registry)
    from .simple_followup_p47_cards import register_simple_followup_p47_cards
    register_simple_followup_p47_cards(registry)
    from .native_paladin_aura_cards import register_native_paladin_aura_cards
    register_native_paladin_aura_cards(registry)
    from .simple_followup_p48_cards import register_simple_followup_p48_cards
    register_simple_followup_p48_cards(registry)
    from .played_quest_target_cards import register_played_quest_target_cards
    register_played_quest_target_cards(registry)
    from .simple_followup_p49_cards import register_simple_followup_p49_cards
    register_simple_followup_p49_cards(registry)
    from .native_forced_attack_cards import register_native_forced_attack_cards
    register_native_forced_attack_cards(registry)
    from .simple_followup_p50_cards import register_simple_followup_p50_cards
    register_simple_followup_p50_cards(registry)
    from .native_shuffle_damage_cards import register_native_shuffle_damage_cards
    register_native_shuffle_damage_cards(registry)
    from .simple_followup_p51_cards import register_simple_followup_p51_cards
    register_simple_followup_p51_cards(registry)
    from .native_ceremony_cards import register_native_ceremony_cards
    register_native_ceremony_cards(registry)
    from .native_immune_split_cards import register_native_immune_split_cards
    register_native_immune_split_cards(registry)
    from .simple_followup_p52_cards import register_simple_followup_p52_cards
    register_simple_followup_p52_cards(registry)
    from .native_pool_fill_cards import register_native_pool_fill_cards
    register_native_pool_fill_cards(registry)
    from .simple_followup_p53_cards import register_simple_followup_p53_cards
    register_simple_followup_p53_cards(registry)
    from .native_kindred_group_cards import register_native_kindred_group_cards
    register_native_kindred_group_cards(registry)
    from .simple_followup_p54_cards import register_simple_followup_p54_cards
    register_simple_followup_p54_cards(registry)
    from .native_pool_lifesteal_cards import register_native_pool_lifesteal_cards
    register_native_pool_lifesteal_cards(registry)
    from .simple_followup_p55_cards import register_simple_followup_p55_cards
    register_simple_followup_p55_cards(registry)
    from .native_named_summon_attack_cards import register_native_named_summon_attack_cards
    register_native_named_summon_attack_cards(registry)
    from .simple_followup_p56_cards import register_simple_followup_p56_cards
    register_simple_followup_p56_cards(registry)
    from .native_pool_hand_fill_cards import register_native_pool_hand_fill_cards
    register_native_pool_hand_fill_cards(registry)
    from .simple_followup_p57_cards import register_simple_followup_p57_cards
    register_simple_followup_p57_cards(registry)
    from .native_generated_cost_heal_cards import register_native_generated_cost_heal_cards
    register_native_generated_cost_heal_cards(registry)
    from .simple_followup_p58_cards import register_simple_followup_p58_cards
    register_simple_followup_p58_cards(registry)
    from .native_deck_pool_transform_cards import register_native_deck_pool_transform_cards
    register_native_deck_pool_transform_cards(registry)
    from .simple_followup_p59_cards import register_simple_followup_p59_cards
    register_simple_followup_p59_cards(registry)
    from .native_playable_spell_cards import register_native_playable_spell_cards
    register_native_playable_spell_cards(registry)
    from .simple_followup_p60_cards import register_simple_followup_p60_cards
    register_simple_followup_p60_cards(registry)
    from .native_amara_reward_cards import register_native_amara_reward_cards
    register_native_amara_reward_cards(registry)
    from .native_hand_size_summon_attack_cards import register_native_hand_size_summon_attack_cards
    register_native_hand_size_summon_attack_cards(registry)
    from .simple_followup_p61_cards import register_simple_followup_p61_cards
    register_simple_followup_p61_cards(registry)
    from .native_alexstrasza_full_health_cards import register_native_alexstrasza_full_health_cards
    register_native_alexstrasza_full_health_cards(registry)
    from .simple_followup_p62_cards import register_simple_followup_p62_cards
    register_simple_followup_p62_cards(registry)
    from .native_first_dragon_cost_cards import register_native_first_dragon_cost_cards
    register_native_first_dragon_cost_cards(registry)
    from .simple_followup_p63_cards import register_simple_followup_p63_cards
    register_simple_followup_p63_cards(registry)
    from .native_ashalon_adaptation_cards import register_native_ashalon_adaptation_cards
    register_native_ashalon_adaptation_cards(registry)
    from .simple_followup_p64_cards import register_simple_followup_p64_cards
    register_simple_followup_p64_cards(registry)
    from .native_generated_weapon_combo_cards import register_native_generated_weapon_combo_cards
    register_native_generated_weapon_combo_cards(registry)
    from .native_discovered_set_stats_cards import register_native_discovered_set_stats_cards
    register_native_discovered_set_stats_cards(registry)
    from .simple_followup_p65_cards import register_simple_followup_p65_cards
    register_simple_followup_p65_cards(registry)
    from .native_revealed_deck_spell_cards import register_native_revealed_deck_spell_cards
    register_native_revealed_deck_spell_cards(registry)
    from .native_silvermoon_location_cards import register_native_silvermoon_location_cards
    register_native_silvermoon_location_cards(registry)
    from .simple_followup_p66_cards import register_simple_followup_p66_cards
    register_simple_followup_p66_cards(registry)
    from .native_timeway_location_cards import register_native_timeway_location_cards
    register_native_timeway_location_cards(registry)
    from .native_lakkari_story_cards import register_native_lakkari_story_cards
    register_native_lakkari_story_cards(registry)
    from .simple_followup_p67_cards import register_simple_followup_p67_cards
    register_simple_followup_p67_cards(registry)
    from .native_discovery_remainder_cards import register_native_discovery_remainder_cards
    register_native_discovery_remainder_cards(registry)
    from .simple_followup_p68_cards import register_simple_followup_p68_cards
    register_simple_followup_p68_cards(registry)
    from .native_minion_health_theft_cards import register_native_minion_health_theft_cards
    register_native_minion_health_theft_cards(registry)
    from .simple_followup_p69_cards import register_simple_followup_p69_cards
    register_simple_followup_p69_cards(registry)
    from .native_coin_hand_cost_cards import register_native_coin_hand_cost_cards
    register_native_coin_hand_cost_cards(registry)
    from .simple_followup_p70_cards import register_simple_followup_p70_cards
    register_simple_followup_p70_cards(registry)
    from .native_mana_worth_cards import register_native_mana_worth_cards
    register_native_mana_worth_cards(registry)
    from .native_pterrordax_egg_cards import register_native_pterrordax_egg_cards
    register_native_pterrordax_egg_cards(registry)
    from .simple_followup_p71_cards import register_simple_followup_p71_cards
    register_simple_followup_p71_cards(registry)
    from .native_master_dusk_cards import register_native_master_dusk_cards
    register_native_master_dusk_cards(registry)
    from .simple_followup_p72_cards import register_simple_followup_p72_cards
    register_simple_followup_p72_cards(registry)
    from .native_actual_reborn_cards import register_native_actual_reborn_cards
    register_native_actual_reborn_cards(registry)
    from .native_menagerie_quest_cards import register_native_menagerie_quest_cards
    register_native_menagerie_quest_cards(registry)
    from .simple_followup_p73_cards import register_simple_followup_p73_cards
    register_simple_followup_p73_cards(registry)
    from .native_hiking_trail_cards import register_native_hiking_trail_cards
    register_native_hiking_trail_cards(registry)
    from .simple_followup_p74_cards import register_simple_followup_p74_cards
    register_simple_followup_p74_cards(registry)
    from .native_cavern_map_cards import register_native_cavern_map_cards
    register_native_cavern_map_cards(registry)
    from .native_odd_map_cards import register_native_odd_map_cards
    register_native_odd_map_cards(registry)
    from .simple_followup_p75_cards import register_simple_followup_p75_cards
    register_simple_followup_p75_cards(registry)
    from .native_discovered_turn_cards import register_native_discovered_turn_cards
    register_native_discovered_turn_cards(registry)
    from .simple_followup_p76_cards import register_simple_followup_p76_cards
    register_simple_followup_p76_cards(registry)
    from .native_discovery_cost_cards import register_native_discovery_cost_cards
    register_native_discovery_cost_cards(registry)
    from .simple_followup_p77_cards import register_simple_followup_p77_cards
    register_simple_followup_p77_cards(registry)
    from .simple_followup_p78_cards import register_simple_followup_p78_cards
    register_simple_followup_p78_cards(registry)
    from .simple_followup_p79_cards import register_simple_followup_p79_cards
    register_simple_followup_p79_cards(registry)
    from .native_discovery_delivery_cards import register_native_discovery_delivery_cards
    register_native_discovery_delivery_cards(registry)
    from .simple_followup_p80_cards import register_simple_followup_p80_cards
    register_simple_followup_p80_cards(registry)
    from .simple_followup_p81_cards import register_simple_followup_p81_cards
    register_simple_followup_p81_cards(registry)
    from .simple_followup_p82_cards import register_simple_followup_p82_cards
    register_simple_followup_p82_cards(registry)
    from .simple_followup_p83_cards import register_simple_followup_p83_cards
    register_simple_followup_p83_cards(registry)
    from .native_origin_stone_cards import register_native_origin_stone_cards
    register_native_origin_stone_cards(registry)
    from .simple_followup_p84_cards import register_simple_followup_p84_cards
    register_simple_followup_p84_cards(registry)
    from .native_gift_remainder_cards import register_native_gift_remainder_cards
    register_native_gift_remainder_cards(registry)
    from .simple_followup_p85_cards import register_simple_followup_p85_cards
    register_simple_followup_p85_cards(registry)
    from .native_dormant_growth_cards import register_native_dormant_growth_cards
    register_native_dormant_growth_cards(registry)
    from .simple_followup_p86_cards import register_simple_followup_p86_cards
    register_simple_followup_p86_cards(registry)
    from .native_hero_attack_target_cards import register_native_hero_attack_target_cards
    register_native_hero_attack_target_cards(registry)
    from .simple_followup_p87_cards import register_simple_followup_p87_cards
    register_simple_followup_p87_cards(registry)
    from .native_healing_conversion_cards import register_native_healing_conversion_cards
    register_native_healing_conversion_cards(registry)
    from .simple_followup_p88_cards import register_simple_followup_p88_cards
    register_simple_followup_p88_cards(registry)
    from .native_discard_summon_cards import register_native_discard_summon_cards
    register_native_discard_summon_cards(registry)
    from .simple_followup_p89_cards import register_simple_followup_p89_cards
    register_simple_followup_p89_cards(registry)
    from .native_held_mana_cards import register_native_held_mana_cards
    register_native_held_mana_cards(registry)
    from .simple_followup_p90_cards import register_simple_followup_p90_cards
    register_simple_followup_p90_cards(registry)
    from .native_past_entry_grant_cards import register_native_past_entry_grant_cards
    register_native_past_entry_grant_cards(registry)
    from .simple_followup_p91_cards import register_simple_followup_p91_cards
    register_simple_followup_p91_cards(registry)
    from .native_corpse_keep_discovery_cards import register_native_corpse_keep_discovery_cards
    register_native_corpse_keep_discovery_cards(registry)
    from .native_prepare_discovery_cards import register_native_prepare_discovery_cards
    register_native_prepare_discovery_cards(registry)
    from .simple_followup_p92_cards import register_simple_followup_p92_cards
    register_simple_followup_p92_cards(registry)
    from .simple_followup_p93_cards import register_simple_followup_p93_cards
    register_simple_followup_p93_cards(registry)
    from .native_retained_demon_transform_cards import register_native_retained_demon_transform_cards
    register_native_retained_demon_transform_cards(registry)
    from .simple_followup_p94_cards import register_simple_followup_p94_cards
    register_simple_followup_p94_cards(registry)
    from .native_split_healing_cards import register_native_split_healing_cards
    register_native_split_healing_cards(registry)
    from .simple_followup_p95_cards import register_simple_followup_p95_cards
    register_simple_followup_p95_cards(registry)
    from .native_recruit_program_cards import register_native_recruit_program_cards
    register_native_recruit_program_cards(registry)
    from .native_leyline_cards import register_native_leyline_cards
    register_native_leyline_cards(registry)
    from .native_companion_quantity_cards import register_native_companion_quantity_cards
    register_native_companion_quantity_cards(registry)
    from .native_companion_replacement_cards import register_native_companion_replacement_cards
    register_native_companion_replacement_cards(registry)
    from .native_owner_end_sleep_cards import register_native_owner_end_sleep_cards
    register_native_owner_end_sleep_cards(registry)
    from .native_opponent_deck_fill_cards import register_native_opponent_deck_fill_cards
    register_native_opponent_deck_fill_cards(registry)
    from .native_held_opponent_copy_cards import register_native_held_opponent_copy_cards
    register_native_held_opponent_copy_cards(registry)
    from .periodic_hand_cost_cards import register_periodic_hand_cost_cards
    register_periodic_hand_cost_cards(registry)
    from .historical_deathrattle_cards import register_historical_deathrattle_cards
    register_historical_deathrattle_cards(registry)
    from .killed_minion_recovery_cards import register_killed_minion_recovery_cards
    register_killed_minion_recovery_cards(registry)
    from .stored_native_source_cards import register_stored_native_source_cards
    register_stored_native_source_cards(registry)
    from .opponent_hand_consumption_card import register_opponent_hand_consumption_card
    register_opponent_hand_consumption_card(registry)
    from .hand_buff_deadline_card import register_hand_buff_deadline_card
    register_hand_buff_deadline_card(registry)
    from .burning_hand_spell_cards import register_burning_hand_spell_cards
    register_burning_hand_spell_cards(registry)
    from .corpse_discovery_copy_card import register_corpse_discovery_copy_card
    register_corpse_discovery_copy_card(registry)
    from .dead_treant_summon_card import register_dead_treant_summon_card
    register_dead_treant_summon_card(registry)
    from .cinder_sigil_card import register_cinder_sigil_card
    register_cinder_sigil_card(registry)
    from .hand_spell_transform_card import register_hand_spell_transform_card
    register_hand_spell_transform_card(registry)
    from .discovered_bottom_beast_card import register_discovered_bottom_beast_card
    register_discovered_bottom_beast_card(registry)
    from .destruction_bones_card import register_destruction_bones_card
    register_destruction_bones_card(registry)
    from .lowest_health_demons_card import register_lowest_health_demons_card
    register_lowest_health_demons_card(registry)
    from .owner_turn_pirate_damage_card import register_owner_turn_pirate_damage_card
    register_owner_turn_pirate_damage_card(registry)
    from .cannoneer_shot_quantity_card import register_cannoneer_shot_quantity_card
    register_cannoneer_shot_quantity_card(registry)
    from .temporary_hero_power_card import register_temporary_hero_power_card
    register_temporary_hero_power_card(registry)
    from .retained_banana_cards import register_retained_banana_cards
    register_retained_banana_cards(registry)
    from .adjacent_hand_cost_cards import register_adjacent_hand_cost_cards
    register_adjacent_hand_cost_cards(registry)
    from .upgraded_hero_power_cards import register_upgraded_hero_power_cards
    register_upgraded_hero_power_cards(registry)
    from .native_hand_parity_card import register_native_hand_parity_card
    register_native_hand_parity_card(registry)
    from .mask_battlecry_combo_card import register_mask_battlecry_combo_card
    register_mask_battlecry_combo_card(registry)
    from .generated_aura_duration_card import register_generated_aura_duration_card
    register_generated_aura_duration_card(registry)
    from .deck_stat_distribution_card import register_deck_stat_distribution_card
    register_deck_stat_distribution_card(registry)
    from .colossal_keyword_loss_cards import register_colossal_keyword_loss_cards
    register_colossal_keyword_loss_cards(registry)
    from .weapon_damage_replacement_card import register_weapon_damage_replacement_card
    register_weapon_damage_replacement_card(registry)
    from .infinite_weapon_attack_card import register_infinite_weapon_attack_card
    register_infinite_weapon_attack_card(registry)
    from .elemental_ammunition_card import register_elemental_ammunition_card
    register_elemental_ammunition_card(registry)
    from .random_weapon_battlecry_card import register_random_weapon_battlecry_card
    register_random_weapon_battlecry_card(registry)
    from .temporary_draw_discount_card import register_temporary_draw_discount_card
    register_temporary_draw_discount_card(registry)
    from .discovered_spell_destination_card import register_discovered_spell_destination_card
    register_discovered_spell_destination_card(registry)
    from .opponent_deck_gift_copy_card import register_opponent_deck_gift_copy_card
    register_opponent_deck_gift_copy_card(registry)
    from .one_cost_play_provider_card import register_one_cost_play_provider_card
    register_one_cost_play_provider_card(registry)
    from .nature_damage_replacement_cards import register_nature_damage_replacement_cards
    register_nature_damage_replacement_cards(registry)
    from .arcane_dragon_fabled_cards import register_arcane_dragon_fabled_cards
    register_arcane_dragon_fabled_cards(registry)
    from .divine_shield_hit_provider_card import register_divine_shield_hit_provider_card
    register_divine_shield_hit_provider_card(registry)
    from .temporal_hand_return_card import register_temporal_hand_return_card
    register_temporal_hand_return_card(registry)
    from .nature_opening_imbue_card import register_nature_opening_imbue_card
    register_nature_opening_imbue_card(registry)
    from .muradin_fabled_hammer_cards import register_muradin_fabled_hammer_cards
    register_muradin_fabled_hammer_cards(registry)
    from .azshara_fabled_location_cards import register_azshara_fabled_location_cards
    register_azshara_fabled_location_cards(registry)
    from .beatrix_deck_cards import register_beatrix_deck_cards
    register_beatrix_deck_cards(registry)
    from .soul_sacrifice_card import register_soul_sacrifice_card
    register_soul_sacrifice_card(registry)
    from .follow_hand_cards import register_follow_hand_cards
    register_follow_hand_cards(registry)
    from .choose_one_bribe_card import register_choose_one_bribe_card
    register_choose_one_bribe_card(registry)
    from .skeleton_key_card import register_skeleton_key_card
    register_skeleton_key_card(registry)
    from .location_reopen_card import register_location_reopen_card
    register_location_reopen_card(registry)
    from .timeway_warden_card import register_timeway_warden_card
    register_timeway_warden_card(registry)
    from .torch_card import register_torch_card
    register_torch_card(registry)
    from .shaladrassil_cards import register_shaladrassil_cards
    register_shaladrassil_cards(registry)
    from .jade_hellraiser_card import register_jade_hellraiser_card
    register_jade_hellraiser_card(registry)
    from .fill_board_hand_quest_cards import register_fill_board_hand_quest_cards
    register_fill_board_hand_quest_cards(registry)
    from .chef_nethrek_card import register_chef_nethrek_card
    register_chef_nethrek_card(registry)
    from .contraband_sideboard_card import register_contraband_sideboard_card
    register_contraband_sideboard_card(registry)
    from .seek_balance_cards import register_seek_balance_cards
    register_seek_balance_cards(registry)
    from .food_chain_quest_cards import register_food_chain_quest_cards
    register_food_chain_quest_cards(registry)
    from .legendary_beast_discovery_card import register_legendary_beast_discovery_card
    register_legendary_beast_discovery_card(registry)
    from .wild_god_discovery_card import register_wild_god_discovery_card
    register_wild_god_discovery_card(registry)
    from .aviana_lunar_cycle_card import register_aviana_lunar_cycle_card
    register_aviana_lunar_cycle_card(registry)
    from .omen_attack_growth_card import register_omen_attack_growth_card
    register_omen_attack_growth_card(registry)
    from .agamaggan_health_payment_card import register_agamaggan_health_payment_card
    register_agamaggan_health_payment_card(registry)
    from .ohnahra_top_deck_card import register_ohnahra_top_deck_card
    register_ohnahra_top_deck_card(registry)
    from .ursol_spell_aura_card import register_ursol_spell_aura_card
    register_ursol_spell_aura_card(registry)
    from .gelbin_deck_aura_card import register_gelbin_deck_aura_card
    register_gelbin_deck_aura_card(registry)
    from .opponent_hand_entry_theft_card import register_opponent_hand_entry_theft_card
    register_opponent_hand_entry_theft_card(registry)
    from .joint_hand_shuffle_card import register_joint_hand_shuffle_card
    register_joint_hand_shuffle_card(registry)
    from .private_hand_inspection_cards import register_private_hand_inspection_cards
    register_private_hand_inspection_cards(registry)
    from .alarm_hand_swap_card import register_alarm_hand_swap_card
    register_alarm_hand_swap_card(registry)
    from .murozond_owner_start_card import register_murozond_owner_start_card
    register_murozond_owner_start_card(registry)
    from .corrupted_roost_card import register_corrupted_roost_card
    register_corrupted_roost_card(registry)
    from .ascendance_card import register_ascendance_card
    register_ascendance_card(registry)
    from .plucky_podling_card import register_plucky_podling_card
    register_plucky_podling_card(registry)
    from .briarspawn_drake_card import register_briarspawn_drake_card
    register_briarspawn_drake_card(registry)
    from .underfel_rift_cards import register_underfel_rift_cards
    register_underfel_rift_cards(registry)
    from .futuristic_forefather_card import register_futuristic_forefather_card
    register_futuristic_forefather_card(registry)
    from .ectoplasmic_execution_cards import register_ectoplasmic_execution_cards
    register_ectoplasmic_execution_cards(registry)
    from .security_blind_spot_card import register_security_blind_spot_card
    register_security_blind_spot_card(registry)
    from .slice_and_dice_card import register_slice_and_dice_card
    register_slice_and_dice_card(registry)
    from .violet_tormentor_card import register_violet_tormentor_card
    register_violet_tormentor_card(registry)
    from .warptooth_card import register_warptooth_card
    register_warptooth_card(registry)
    from .damage_quest_reward_cards import register_damage_quest_reward_cards
    register_damage_quest_reward_cards(registry)
    from .secret_pair_card import register_secret_pair_card
    register_secret_pair_card(registry)
    from .mana_budget_cards import register_mana_budget_cards
    register_mana_budget_cards(registry)
    from .carved_treant_cards import register_carved_treant_cards
    register_carved_treant_cards(registry)
    from .wallow_card import register_wallow_card
    register_wallow_card(registry)
    from .time_lord_nozdormu_card import register_time_lord_nozdormu_card, POSTLAUNCH_POLICY
    register_time_lord_nozdormu_card(registry, policy_id=POSTLAUNCH_POLICY)
    from .shadow_of_demise_card import register_shadow_of_demise_card
    register_shadow_of_demise_card(registry)
    from .fission_card import register_fission_card
    register_fission_card(registry)
    from .infinite_cost_card import register_infinite_cost_card
    register_infinite_cost_card(registry)
    from .commander_geddon_card import register_commander_geddon_card
    register_commander_geddon_card(registry)
    from .hand_jar_cards import register_hand_jar_cards
    register_hand_jar_cards(registry)
    from .live_source_hand_spell_card import register_live_source_hand_spell_card
    register_live_source_hand_spell_card(registry)
    from .native_stat_gain_card import register_native_stat_gain_card
    register_native_stat_gain_card(registry)
    from .remaining_mana_numbers_card import register_remaining_mana_numbers_card
    register_remaining_mana_numbers_card(registry)
    from .native_blight_replacement_cards import register_native_blight_replacement_cards
    register_native_blight_replacement_cards(registry)
    from .azalina_original_deck_card import register_azalina_original_deck_card
    register_azalina_original_deck_card(registry)
    from .nythendra_beetle_cards import register_nythendra_beetle_cards
    register_nythendra_beetle_cards(registry)
    from .overdraw_return_card import register_overdraw_return_card
    register_overdraw_return_card(registry)
    from .lost_city_quest_cards import register_lost_city_quest_cards
    register_lost_city_quest_cards(registry)
    from .mugzee_card import register_mugzee_card
    register_mugzee_card(registry)
    from .destructive_phoenix_card import register_destructive_phoenix_card
    register_destructive_phoenix_card(registry)
    from .shadowed_informant_card import register_shadowed_informant_card
    register_shadowed_informant_card(registry)
    from .anomalize_card import register_anomalize_card
    register_anomalize_card(registry)
    from .magmaw_card import register_magmaw_card
    register_magmaw_card(registry)
    from .nefarian_crafted_faces import register_nefarian_crafted_faces
    register_nefarian_crafted_faces(registry)
    from .nefarian_crafting_card import register_nefarian_crafting_card
    register_nefarian_crafting_card(registry)
    from .highborne_student_cards import register_highborne_student_cards
    register_highborne_student_cards(registry)
    from .toki_issued_spell_card import register_toki_issued_spell_card
    register_toki_issued_spell_card(registry)
    from .storm_gates_card import register_storm_gates_card
    register_storm_gates_card(registry)
    from .titanographer_next_spell_card import register_titanographer_next_spell_card
    register_titanographer_next_spell_card(registry)
    from .titanographer_draw_copy_cards import register_titanographer_draw_copy_cards
    register_titanographer_draw_copy_cards(registry)
    from .titanographer_osk_card import register_titanographer_osk_card
    register_titanographer_osk_card(registry)
    from .talanji_bwonsamdi_cards import register_talanji_bwonsamdi_cards
    register_talanji_bwonsamdi_cards(registry)
    from .medivh_fabled_cards import register_medivh_fabled_cards
    register_medivh_fabled_cards(registry)
    from .dragon_soul_essences_cards import register_dragon_soul_essences_cards
    register_dragon_soul_essences_cards(registry)
    from .kazakus_potion_cards import register_kazakus_potion_cards
    register_kazakus_potion_cards(registry)
    from .aya_counterfeit_cards import register_aya_counterfeit_cards
    register_aya_counterfeit_cards(registry)
    from .zuramat_prison_cards import register_zuramat_prison_cards
    register_zuramat_prison_cards(registry)
    from .noggenfogger_card import register_noggenfogger_card
    register_noggenfogger_card(registry)
    from .elise_location_cards import register_elise_location_cards
    register_elise_location_cards(registry)
    from .watfin_card import register_watfin_card
    register_watfin_card(registry)
    from .kazakus_sham_trial_card import register_kazakus_sham_trial_card
    register_kazakus_sham_trial_card(registry)
    from .avatar_standard_pack_card import register_avatar_standard_pack_card
    register_avatar_standard_pack_card(registry)
    from .nozdormu_turn_clock_card import register_nozdormu_turn_clock_card
    register_nozdormu_turn_clock_card(registry)
    from .timethief_rafaam_cards import register_timethief_rafaam_cards
    register_timethief_rafaam_cards(registry)
    from .broxigar_cards import register_broxigar_cards
    register_broxigar_cards(registry)
    from .past_one_cost_leaf_cards import register_past_one_cost_leaf_cards
    register_past_one_cost_leaf_cards(registry)
    from .past_hand_weapon_leaf_cards import register_past_hand_weapon_leaf_cards
    register_past_hand_weapon_leaf_cards(registry)
    from .black_empire_primitive_cards import register_black_empire_primitive_cards
    register_black_empire_primitive_cards(registry)
    from .black_empire_stat_cards import register_black_empire_stat_cards
    register_black_empire_stat_cards(registry)
    from .black_empire_followup_cards import register_black_empire_followup_cards
    register_black_empire_followup_cards(registry)
    from .black_empire_death_condition_cards import register_black_empire_death_condition_cards
    register_black_empire_death_condition_cards(registry)
    from .native_assemble_entry_cards import register_native_assemble_entry_cards
    register_native_assemble_entry_cards(registry)
    from .native_assemble_followup_cards import register_native_assemble_followup_cards
    register_native_assemble_followup_cards(registry)
    from .assemble_source_exception_cards import register_assemble_source_exception_cards
    register_assemble_source_exception_cards(registry)
    from .native_consumer_followup_cards import register_native_consumer_followup_cards
    register_native_consumer_followup_cards(registry)
    from .native_combat_consumer_cards import register_native_combat_consumer_cards
    register_native_combat_consumer_cards(registry)
    from .hand_rank_death_neighbor_cards import register_hand_rank_death_neighbor_cards
    register_hand_rank_death_neighbor_cards(registry)
    from .neptulon_entry_stat_card import register_neptulon_entry_stat_card
    register_neptulon_entry_stat_card(registry)
    from .native_pool_hand_copy_cards import register_native_pool_hand_copy_cards
    register_native_pool_hand_copy_cards(registry)
    from .draw_type_native_cards import register_draw_type_native_cards
    register_draw_type_native_cards(registry)
    from .held_spell_school_cards import register_held_spell_school_cards
    register_held_spell_school_cards(registry)
    from .ancient_word_cards import register_ancient_word_cards
    register_ancient_word_cards(registry)
    from .corpse_damage_wave_card import register_corpse_damage_wave_card
    register_corpse_damage_wave_card(registry)
    from .hand_shuffle_turn_copy_cards import register_hand_shuffle_turn_copy_cards
    register_hand_shuffle_turn_copy_cards(registry)
    from .armor_gain_history_card import register_armor_gain_history_card
    register_armor_gain_history_card(registry)
    from .armor_summon_reward_card import register_armor_summon_reward_card
    register_armor_summon_reward_card(registry)
    from .health_armor_conversion_card import register_health_armor_conversion_card
    register_health_armor_conversion_card(registry)
    from .end_turn_fatigue_card import register_end_turn_fatigue_card
    register_end_turn_fatigue_card(registry)
    from .adjacent_deathrattle_copy_card import register_adjacent_deathrattle_copy_card
    register_adjacent_deathrattle_copy_card(registry)
    from .hatching_sigil_card import register_hatching_sigil_card
    register_hatching_sigil_card(registry)
    from .positional_keyword_aura_card import register_positional_keyword_aura_card
    register_positional_keyword_aura_card(registry)
    from .combo_play_turn_cost_card import register_combo_play_turn_cost_card
    register_combo_play_turn_cost_card(registry)
    from .source_cost_stat_spell_card import register_source_cost_stat_spell_card
    register_source_cost_stat_spell_card(registry)
    from .hand_entry_spell_provider_card import register_hand_entry_spell_provider_card
    register_hand_entry_spell_provider_card(registry)
    from .encircle_card import register_encircle_card
    register_encircle_card(registry)
    from .flame_shock_card import register_flame_shock_card
    register_flame_shock_card(registry)
    from .efflorescence_card import register_efflorescence_card
    register_efflorescence_card(registry)
    from .frontline_ironborn_card import register_frontline_ironborn_card
    register_frontline_ironborn_card(registry)
    from .kronn_impaler_card import register_kronn_impaler_card
    register_kronn_impaler_card(registry)
    from .broodqueen_shakar_card import register_broodqueen_shakar_card
    register_broodqueen_shakar_card(registry)
    from .ammunae_card import register_ammunae_card
    register_ammunae_card(registry)
    from .zerontu_card import register_zerontu_card
    register_zerontu_card(registry)
    from .dreadlynx_cards import register_dreadlynx_cards
    register_dreadlynx_cards(registry)
    from .ritual_cards import register_ritual_cards
    register_ritual_cards(registry)
    from .kithix_cards import register_kithix_cards
    register_kithix_cards(registry)
    from .mechacycle_card import register_mechacycle_card
    register_mechacycle_card(registry)
    from .amitut_card import register_amitut_card
    register_amitut_card(registry)
    from .holy_soldier_cards import register_holy_soldier_cards
    register_holy_soldier_cards(registry)
    from .therazane_card import register_therazane_card
    register_therazane_card(registry)
    from .lightcaller_card import register_lightcaller_card
    register_lightcaller_card(registry)
    from .reload_card import register_reload_card
    register_reload_card(registry)
    from .empire_cthun_cards import register_empire_cthun_cards
    register_empire_cthun_cards(registry)
    from .nzoth_card import register_nzoth_card
    register_nzoth_card(registry)
    from .yshaarj_card import register_yshaarj_card
    register_yshaarj_card(registry)
    from .uldir_quarantine_card import register_uldir_quarantine_card
    register_uldir_quarantine_card(registry)
    from .fetid_devourer_card import register_fetid_devourer_card
    register_fetid_devourer_card(registry)
    from .ghuun_card import register_ghuun_card
    register_ghuun_card(registry)
    from .scion_insight_card import register_scion_insight_card
    register_scion_insight_card(registry)
    from .discs_norgannon_card import register_discs_norgannon_card
    register_discs_norgannon_card(registry)
    from .setesh_card import register_setesh_card
    register_setesh_card(registry)
    from .isiset_card import register_isiset_card
    register_isiset_card(registry)
    from .drestagath_card import register_drestagath_card
    register_drestagath_card(registry)
    from .archaedas_card import register_archaedas_card
    register_archaedas_card(registry)
    from .shadowcrafter_card import register_shadowcrafter_card
    register_shadowcrafter_card(registry)
    from .rajh_card import register_rajh_card
    register_rajh_card(registry)
    from .assemble_sigil_fragments import register_assemble_sigil_fragments
    register_assemble_sigil_fragments(registry)
    from .assemble_periodic_spell_fragments import register_assemble_periodic_spell_fragments
    register_assemble_periodic_spell_fragments(registry)
    from .assemble_weapon_hero_fragments import register_assemble_weapon_hero_fragments
    register_assemble_weapon_hero_fragments(registry)
    from .assemble_native_weapon_fragments import register_assemble_native_weapon_fragments
    register_assemble_native_weapon_fragments(registry)
    from .assemble_draw_armor_heal_fragments import register_assemble_draw_armor_heal_fragments
    register_assemble_draw_armor_heal_fragments(registry)
    from .assemble_dual_prefix_fragments import register_assemble_dual_prefix_fragments
    register_assemble_dual_prefix_fragments(registry)
    from .assemble_conditional_spell_damage_fragments import register_assemble_conditional_spell_damage_fragments
    register_assemble_conditional_spell_damage_fragments(registry)
    from .assemble_native_damage_fragments import register_assemble_native_damage_fragments
    register_assemble_native_damage_fragments(registry)
    from .assemble_native_summon_fragments import register_assemble_native_summon_fragments
    register_assemble_native_summon_fragments(registry)
    from .assemble_native_buffs_removal_health_fragments import register_assemble_native_buffs_removal_health_fragments
    register_assemble_native_buffs_removal_health_fragments(registry)
    from .assemble_hand_action_prefix_fragments import register_assemble_hand_action_prefix_fragments
    register_assemble_hand_action_prefix_fragments(registry)
    from .assemble_owner_start_body_fragments import register_assemble_owner_start_body_fragments
    register_assemble_owner_start_body_fragments(registry)
    from .assemble_native_end_body_fragments import register_assemble_native_end_body_fragments
    register_assemble_native_end_body_fragments(registry)
    from .assemble_conditional_end_fragments import register_assemble_conditional_end_fragments
    register_assemble_conditional_end_fragments(registry)
    from .assemble_native_forced_attack_fragments import register_assemble_native_forced_attack_fragments
    register_assemble_native_forced_attack_fragments(registry)
    from .assemble_hand_generation_fragments import register_assemble_hand_generation_fragments
    register_assemble_hand_generation_fragments(registry)
    from .assemble_summon_companion_equipment_fragments import register_assemble_summon_companion_equipment_fragments
    register_assemble_summon_companion_equipment_fragments(registry)
    from .assemble_prefix_healing_fragments import register_assemble_prefix_healing_fragments
    register_assemble_prefix_healing_fragments(registry)
    from .assemble_stat_buff_fragments import register_assemble_stat_buff_fragments
    register_assemble_stat_buff_fragments(registry)
    from .assemble_player_modifier_fragments import register_assemble_player_modifier_fragments
    register_assemble_player_modifier_fragments(registry)
    from .assemble_hand_interaction_generation_fragments import register_assemble_hand_interaction_generation_fragments
    register_assemble_hand_interaction_generation_fragments(registry)
    from .assemble_discovery_copy_count_fragments import register_assemble_discovery_copy_count_fragments
    register_assemble_discovery_copy_count_fragments(registry)
    from .class_larva_cards import register_class_larva_cards
    register_class_larva_cards(registry)
    from .assemble_dual_native_followups import register_assemble_dual_native_followups
    register_assemble_dual_native_followups(registry)
    from .assemble_conditional_native_followups import register_assemble_conditional_native_followups
    register_assemble_conditional_native_followups(registry)
    from .assemble_discovery_prefix_followups import register_assemble_discovery_prefix_followups
    register_assemble_discovery_prefix_followups(registry)
    from .assemble_owner_end_followups import register_assemble_owner_end_followups
    register_assemble_owner_end_followups(registry)
    from .assemble_conditional_state_followups import register_assemble_conditional_state_followups
    register_assemble_conditional_state_followups(registry)
    from .assemble_play_reaction_prefix import register_assemble_play_reaction_prefix
    register_assemble_play_reaction_prefix(registry)
    from .assemble_card_play_followups import register_assemble_card_play_followups
    register_assemble_card_play_followups(registry)
    from .assemble_spell_play_followups import register_assemble_spell_play_followups
    register_assemble_spell_play_followups(registry)
    from .assemble_attack_finished_followups import register_assemble_attack_finished_followups
    register_assemble_attack_finished_followups(registry)
    from .assemble_attack_declared_followups import register_assemble_attack_declared_followups
    register_assemble_attack_declared_followups(registry)
    from .assemble_death_shield_inspire_followups import register_assemble_death_shield_inspire_followups
    register_assemble_death_shield_inspire_followups(registry)
    from .assemble_damage_health_followups import register_assemble_damage_health_followups
    register_assemble_damage_health_followups(registry)
    from .assemble_colossal_followups import register_assemble_colossal_followups
    register_assemble_colossal_followups(registry)
    from .assemble_turn_draw_spell_followups import register_assemble_turn_draw_spell_followups
    register_assemble_turn_draw_spell_followups(registry)
    from .assemble_entry_commit_target_followups import register_assemble_entry_commit_target_followups
    register_assemble_entry_commit_target_followups(registry)
    from .assemble_minion_on_play_followups import register_assemble_minion_on_play_followups
    register_assemble_minion_on_play_followups(registry)
    from .assemble_dual_minion_play_followups import register_assemble_dual_minion_play_followups
    register_assemble_dual_minion_play_followups(registry)
    from .assemble_combo_followups import register_assemble_combo_followups
    register_assemble_combo_followups(registry)
    from .assemble_static_prefix_materials import register_assemble_static_prefix_materials
    register_assemble_static_prefix_materials(registry)
    from .assemble_owner_hand_cost_followups import register_assemble_owner_hand_cost_followups
    register_assemble_owner_hand_cost_followups(registry)
    from .assemble_native_death_handovers import register_assemble_native_death_handovers
    register_assemble_native_death_handovers(registry)
    from .assemble_fixed_battlecry_prefixes import register_assemble_fixed_battlecry_prefixes
    register_assemble_fixed_battlecry_prefixes(registry)
    from .assemble_taunt_death_producers import register_assemble_taunt_death_producers
    register_assemble_taunt_death_producers(registry)
    from .assemble_source_stat_materials import register_assemble_source_stat_materials
    register_assemble_source_stat_materials(registry)
    from .assemble_native_summon_costs import register_assemble_native_summon_costs
    register_assemble_native_summon_costs(registry)
    from .assemble_native_resource_reactions import register_assemble_native_resource_reactions
    register_assemble_native_resource_reactions(registry)
    from .assemble_draw_group_conditions import register_assemble_draw_group_conditions
    register_assemble_draw_group_conditions(registry)
    from .assemble_live_minion_consumers import register_assemble_live_minion_consumers
    register_assemble_live_minion_consumers(registry)
    from .assemble_native_programs import register_assemble_native_programs
    register_assemble_native_programs(registry)
    from .assemble_native_corpse_prefixes import register_assemble_native_corpse_prefixes
    register_assemble_native_corpse_prefixes(registry)
    from .assemble_native_health_prefixes import register_assemble_native_health_prefixes
    register_assemble_native_health_prefixes(registry)
    from .assemble_native_conditional_prefixes import register_assemble_native_conditional_prefixes
    register_assemble_native_conditional_prefixes(registry)
    from .assemble_native_copy_reveal_programs import register_assemble_native_copy_reveal_programs
    register_assemble_native_copy_reveal_programs(registry)
    from .assemble_secondary_power_followups import register_assemble_secondary_power_followups
    register_assemble_secondary_power_followups(registry)
    from .tome_translator_cards import register_tome_translator_cards
    register_tome_translator_cards(registry)
    from .past_one_cost_followup_cards import register_past_one_cost_followup_cards
    register_past_one_cost_followup_cards(registry)
    from .past_one_cost_tribal_cards import register_past_one_cost_tribal_cards
    register_past_one_cost_tribal_cards(registry)
    from .past_one_cost_reactive_cards import register_past_one_cost_reactive_cards
    register_past_one_cost_reactive_cards(registry)
    from .past_one_cost_grant_cards import register_past_one_cost_grant_cards
    register_past_one_cost_grant_cards(registry)
    from .past_one_cost_awakening_cards import register_past_one_cost_awakening_cards
    register_past_one_cost_awakening_cards(registry)
    from .past_one_cost_passive_cards import register_past_one_cost_passive_cards
    register_past_one_cost_passive_cards(registry)
    from .past_one_cost_spell_consumer_cards import register_past_one_cost_spell_consumer_cards
    register_past_one_cost_spell_consumer_cards(registry)
    from .past_one_cost_fixed_reward_cards import register_past_one_cost_fixed_reward_cards
    register_past_one_cost_fixed_reward_cards(registry)
    from .past_one_cost_event_condition_cards import register_past_one_cost_event_condition_cards
    register_past_one_cost_event_condition_cards(registry)
    from .past_one_cost_summon_spell_cards import register_past_one_cost_summon_spell_cards
    register_past_one_cost_summon_spell_cards(registry)
    from .past_one_cost_qualified_price_cards import register_past_one_cost_qualified_price_cards
    register_past_one_cost_qualified_price_cards(registry)
    from .past_one_cost_named_shuffle_cards import register_past_one_cost_named_shuffle_cards
    register_past_one_cost_named_shuffle_cards(registry)
    from .past_one_cost_mana_overload_cards import register_past_one_cost_mana_overload_cards
    register_past_one_cost_mana_overload_cards(registry)
    from .past_choice_dredge_healing_cards import register_past_choice_dredge_healing_cards
    register_past_choice_dredge_healing_cards(registry)
    from .past_hand_shuffle_card import register_past_hand_shuffle_card
    register_past_hand_shuffle_card(registry)
    from .past_continuous_attack_cards import register_past_continuous_attack_cards
    register_past_continuous_attack_cards(registry)
    from .past_murloc_hero_power_card import register_past_murloc_hero_power_card
    register_past_murloc_hero_power_card(registry)
    from .past_basic_hero_power_discovery_card import register_past_basic_hero_power_discovery_card
    register_past_basic_hero_power_discovery_card(registry)
    from .past_personal_hero_power_value_cards import register_past_personal_hero_power_value_cards
    register_past_personal_hero_power_value_cards(registry)
    from .past_hero_power_target_card import register_past_hero_power_target_card
    register_past_hero_power_target_card(registry)
    from .past_hand_deck_movement_cards import register_past_hand_deck_movement_cards
    register_past_hand_deck_movement_cards(registry)
    from .past_played_draenei_copy_card import register_past_played_draenei_copy_card
    register_past_played_draenei_copy_card(registry)
    from .past_discovery_copy_card import register_past_discovery_copy_card
    register_past_discovery_copy_card(registry)
    from .past_conditional_battlecry_cards import register_past_conditional_battlecry_cards
    register_past_conditional_battlecry_cards(registry)
    from .past_fixed_keyword_token_cards import register_past_fixed_keyword_token_cards
    register_past_fixed_keyword_token_cards(registry)
    from .past_lackey_prime_cards import register_past_lackey_prime_cards
    register_past_lackey_prime_cards(registry)
    from .past_persistent_minion_reward_cards import register_past_persistent_minion_reward_cards
    register_past_persistent_minion_reward_cards(registry)
    from .past_original_minion_zone_transform_cards import register_past_original_minion_zone_transform_cards
    register_past_original_minion_zone_transform_cards(registry)
    from .past_dormant_mana_hero_kill_cards import register_past_dormant_mana_hero_kill_cards
    register_past_dormant_mana_hero_kill_cards(registry)
    from .past_next_tribal_entry_buff_cards import register_past_next_tribal_entry_buff_cards
    register_past_next_tribal_entry_buff_cards(registry)
    from .past_summon_death_history_cards import register_past_summon_death_history_cards
    register_past_summon_death_history_cards(registry)
    from .past_passive_armor_spirit_cards import register_past_passive_armor_spirit_cards
    register_past_passive_armor_spirit_cards(registry)
    from .past_physical_source_passive_cards import register_past_physical_source_passive_cards
    register_past_physical_source_passive_cards(registry)
    from .past_suspicious_guess_cards import register_past_suspicious_guess_cards
    register_past_suspicious_guess_cards(registry)
    from .past_deathrattle_acquisition_cards import register_past_deathrattle_acquisition_cards
    register_past_deathrattle_acquisition_cards(registry)
    from .past_source_bound_battlecries import register_past_source_bound_battlecries
    register_past_source_bound_battlecries(registry)
    from .past_death_count_sacrifice_cards import register_past_death_count_sacrifice_cards
    register_past_death_count_sacrifice_cards(registry)
    from .past_stored_carrier_materials_cards import register_past_stored_carrier_materials_cards
    register_past_stored_carrier_materials_cards(registry)
    from .past_equipped_weapon_custody_cards import register_past_equipped_weapon_custody_cards
    register_past_equipped_weapon_custody_cards(registry)
    from .past_next_deathrattle_play_cards import register_past_next_deathrattle_play_cards
    register_past_next_deathrattle_play_cards(registry)
    from .past_remaining_mana_rewards_cards import register_past_remaining_mana_rewards_cards
    register_past_remaining_mana_rewards_cards(registry)
    from .past_targeted_spell_memory_cards import register_past_targeted_spell_memory_cards
    register_past_targeted_spell_memory_cards(registry)
    from .past_parachute_draws_cards import register_past_parachute_draws_cards
    register_past_parachute_draws_cards(registry)
    from .past_real_concoctions_cards import register_past_real_concoctions_cards
    register_past_real_concoctions_cards(registry)
    from .past_scourge_tamer_card import register_past_scourge_tamer_card
    register_past_scourge_tamer_card(registry)
    from .tome_translator_root_card import register_tome_translator_root_card
    register_tome_translator_root_card(registry)
    from .yogg_skills import register_yogg_skills
    register_yogg_skills(registry)
    from .yogg_root_card import register_yogg_root_card
    register_yogg_root_card(registry)
    from .mimiron_reported_tech_cards import register_mimiron_reported_tech_cards
    register_mimiron_reported_tech_cards(registry)
    from .forensic_duster_card import register_forensic_duster_card
    register_forensic_duster_card(registry)
    from .stormpike_marshal_card import register_stormpike_marshal_card
    register_stormpike_marshal_card(registry)
    from .zombeast_native_keyword_parts import register_zombeast_native_keyword_parts
    register_zombeast_native_keyword_parts(registry)
    from .zombeast_native_cleave_parts import register_zombeast_native_cleave_parts
    register_zombeast_native_cleave_parts(registry)
    from .zombeast_native_text_parts import register_zombeast_native_text_parts
    register_zombeast_native_text_parts(registry)
    from .zombeast_native_dormant_parts import register_zombeast_native_dormant_parts
    register_zombeast_native_dormant_parts(registry)
    from .zombeast_plain_legacy_parts import register_zombeast_plain_legacy_parts
    register_zombeast_plain_legacy_parts(registry)
    from .zombeast_zero_penguin import register_zombeast_zero_penguin
    register_zombeast_zero_penguin(registry)
    from .zombeast_native_kindred_part import register_zombeast_native_kindred_part
    register_zombeast_native_kindred_part(registry)
    from .dispatch_kodo_card import register_dispatch_kodo_card
    register_dispatch_kodo_card(registry)
    from .assemble_hero_attack_weapon_fragments import register_assemble_hero_attack_weapon_fragments
    register_assemble_hero_attack_weapon_fragments(registry)
    from .assemble_remaining_split_minions import register_assemble_remaining_split_minions
    register_assemble_remaining_split_minions(registry)
    from .assemble_registered_split_identities import register_assemble_registered_split_identities
    register_assemble_registered_split_identities(registry)
    register_reviewed_pool_metadata(registry)
    from .candidate_generation_catalog import register_candidate_pool_metadata
    register_candidate_pool_metadata(registry)
    from .generation_source_families import register_generation_source_families
    register_generation_source_families(registry)
    from .assemble_local_restrictions import register_assemble_local_restrictions
    register_assemble_local_restrictions(registry)
    from .mimiron_community_card import register_mimiron_community_card
    register_mimiron_community_card(registry)
    from .nefarian_native_dependencies import register_nefarian_native_dependencies
    register_nefarian_native_dependencies(registry)
    from .nefarian_community_pools import register_nefarian_community_pools
    register_nefarian_community_pools(registry)
    from .assemble_shared_class_pool import register_assemble_shared_class_pool
    register_assemble_shared_class_pool(registry)
    from .assemble_shared_body_contexts import register_assemble_shared_body_contexts
    register_assemble_shared_body_contexts(registry)
    from .assemble_huckster_reprint import register_assemble_huckster_reprint
    register_assemble_huckster_reprint(registry)
    from .assemble_extended_reference_pool import register_assemble_extended_reference_pool
    register_assemble_extended_reference_pool(registry)
    from .past_mentor_common_bodies import register_past_mentor_common_bodies
    register_past_mentor_common_bodies(registry)
    from .past_choice_and_mana import register_past_choice_and_mana
    register_past_choice_and_mana(registry)
    from .past_summon_prices import register_past_summon_prices
    register_past_summon_prices(registry)
    from .past_recruit_resurrection import register_past_recruit_resurrection
    register_past_recruit_resurrection(registry)
    from .nightshade_deck_actions import register_nightshade_deck_actions
    register_nightshade_deck_actions(registry)
    from .frontier_common_natives import register_frontier_common_natives
    register_frontier_common_natives(registry)
    from .frontier_zone_and_end import register_frontier_zone_and_end
    register_frontier_zone_and_end(registry)
    from .frontier_combat_and_mini import register_frontier_combat_and_mini
    register_frontier_combat_and_mini(registry)
    from .frontier_old_god_conditions import register_frontier_old_god_conditions
    register_frontier_old_god_conditions(registry)
    from .native_lokholar import register_native_lokholar
    register_native_lokholar(registry)
    from .native_onyxia_whelp import register_native_onyxia_whelp
    register_native_onyxia_whelp(registry)
    from .deathwing_destroyed_discard import register_deathwing_destroyed_discard
    register_deathwing_destroyed_discard(registry)
    from .endless_infuse_card import register_endless_infuse_card
    register_endless_infuse_card(registry)
    from .seaside_location_card import register_seaside_location_card
    register_seaside_location_card(registry)
    from .thaddius_polarity_card import register_thaddius_polarity_card
    register_thaddius_polarity_card(registry)
    from .dungar_expansion_recruit import register_dungar_expansion_recruit
    register_dungar_expansion_recruit(registry)
    from .original_yogg_native import register_original_yogg_native
    register_original_yogg_native(registry)
    from .yogg_wheel_card import register_yogg_wheel_card
    register_yogg_wheel_card(registry)
    from .neptulon_substitution import register_neptulon_substitution
    register_neptulon_substitution(registry)
    from .one_cost_past_pool import register_one_cost_past_card
    register_one_cost_past_card(registry)
    from .zombeast_native_followup_parts import register_zombeast_native_followup_parts
    register_zombeast_native_followup_parts(registry)
    from .zombeast_native_draw_memory import register_zombeast_native_draw_memory
    register_zombeast_native_draw_memory(registry)
    from .zombeast_secondary_reference_cards import register_zombeast_secondary_reference_cards
    register_zombeast_secondary_reference_cards(registry)
    from .zombeast_native_first_consumers import register_zombeast_native_first_consumers
    register_zombeast_native_first_consumers(registry)
    from .zombeast_native_kindred_growth import register_zombeast_native_kindred_growth
    register_zombeast_native_kindred_growth(registry)
    from .frozen_mammoth_card import register_frozen_mammoth_card
    register_frozen_mammoth_card(registry)
    from .past_colossal_controls import register_past_colossal_controls
    register_past_colossal_controls(registry)
    from .past_colaque_gaia import register_past_colaque_gaia
    register_past_colaque_gaia(registry)
    from .xhilag_trigger_upgrades import register_xhilag_trigger_upgrades
    register_xhilag_trigger_upgrades(registry)
    from .nellie_ship_crew import register_nellie_ship_crew
    register_nellie_ship_crew(registry)
    from .gigafin_devour import register_gigafin_devour
    register_gigafin_devour(registry)
    from .past_paladin_mech_values import register_past_paladin_mech_values
    register_past_paladin_mech_values(registry)
    from .paladin_mech_source_continuations import register_paladin_mech_source_continuations
    register_paladin_mech_source_continuations(registry)
    from .past_arcane_simple_spells import register_past_arcane_simple_spells
    register_past_arcane_simple_spells(registry)
    from .past_arcane_draw_capacity import register_past_arcane_draw_capacity
    register_past_arcane_draw_capacity(registry)
    from .past_arcane_secrets_copy_damage import register_past_arcane_secrets_copy_damage
    register_past_arcane_secrets_copy_damage(registry)
    from .past_arcane_next_values import register_past_arcane_next_values
    register_past_arcane_next_values(registry)
    from .past_arcane_physical_values import register_past_arcane_physical_values
    register_past_arcane_physical_values(registry)
    from .past_arcane_discovery_profiles import register_past_arcane_discovery_profiles
    register_past_arcane_discovery_profiles(registry)
    from .past_arcane_deck_rewards import register_past_arcane_deck_rewards
    register_past_arcane_deck_rewards(registry)
    from .past_arcane_board_replacements import register_past_arcane_board_replacements
    register_past_arcane_board_replacements(registry)
    from .past_arcane_physical_discovery import register_past_arcane_physical_discovery
    register_past_arcane_physical_discovery(registry)
    from .past_arcane_seen_offers import register_past_arcane_seen_offers
    register_past_arcane_seen_offers(registry)
    from .past_arcane_studies_scrolls import register_past_arcane_studies_scrolls
    register_past_arcane_studies_scrolls(registry)
    from .past_arcane_cost_history import register_past_arcane_cost_history
    register_past_arcane_cost_history(registry)
    from .past_mage_primitive_spells import register_past_mage_primitive_spells
    register_past_mage_primitive_spells(registry)
    from .past_mage_freeze_summons import register_past_mage_freeze_summons
    register_past_mage_freeze_summons(registry)
    from .past_mage_pool_rewards import register_past_mage_pool_rewards
    register_past_mage_pool_rewards(registry)
    from .protoss_spell_domain import register_protoss_spell_domain
    register_protoss_spell_domain(registry)
    from .past_mage_summon_draw_chains import register_past_mage_summon_draw_chains
    register_past_mage_summon_draw_chains(registry)
    from .heatwave_card import register_heatwave_card
    register_heatwave_card(registry)
    from .solar_flare_card import register_solar_flare_card
    register_solar_flare_card(registry)
    from .excavate_shared_treasures import register_excavate_shared_treasures
    register_excavate_shared_treasures(registry)
    from .shard_original_remainders import register_shard_original_remainders
    register_shard_original_remainders(registry)
    from .titan_khaz_argus import register_titan_khaz_argus
    register_titan_khaz_argus(registry)
    from .primus_titan import register_primus_titan
    register_primus_titan(registry)
    from .titan_values import register_titan_values
    register_titan_values(registry)
    from .titan_copy_echo import register_titan_copy_echo
    register_titan_copy_echo(registry)
    from .aggramar_weapon_skills import register_aggramar_weapon_skills
    register_aggramar_weapon_skills(registry)
    from .norgannon_native_power import register_norgannon_native_power
    register_norgannon_native_power(registry)
    from .sargeras_portal import register_sargeras_portal
    register_sargeras_portal(registry)
    from .yogg_unleashed import register_yogg_unleashed
    register_yogg_unleashed(registry)
    from .excavate_local_host import register_cryopreservation
    register_cryopreservation(registry)
    from .past_mage_effect_consumers import register_past_mage_effect_consumers
    register_past_mage_effect_consumers(registry)
    from .past_mage_upgrade_forms import register_past_mage_upgrade_forms
    register_past_mage_upgrade_forms(registry)
    from .ring_toss_secret_casts import register_ring_toss_secret_casts
    register_ring_toss_secret_casts(registry)
    from .past_mage_draw_followups import register_past_mage_draw_followups
    register_past_mage_draw_followups(registry)
    from .past_mage_quests import register_past_mage_quests
    register_past_mage_quests(registry)
    from .mage_gambit_wildfire import register_mage_gambit_wildfire
    register_mage_gambit_wildfire(registry)
    from .mage_conditional_damage import register_mage_conditional_damage
    register_mage_conditional_damage(registry)
    from .mage_excess_overkill import register_mage_excess_overkill
    register_mage_excess_overkill(registry)
    from .ignite_card import register_ignite_card
    register_ignite_card(registry)
    from .past_mage_secret_consumers import register_past_mage_secret_consumers
    register_past_mage_secret_consumers(registry)
    from .secret_original_sources import register_secret_original_sources
    register_secret_original_sources(registry)
    from .visage_vortex_cards import register_visage_vortex_cards
    register_visage_vortex_cards(registry)
    from .damage_fragility_ice_block import register_damage_fragility_ice_block
    register_damage_fragility_ice_block(registry)
    from .past_secret_base_effects import register_past_secret_base_effects
    register_past_secret_base_effects(registry)
    from .past_secret_summon_copies import register_past_secret_summon_copies
    register_past_secret_summon_copies(registry)
    from .past_secret_event_effects import register_past_secret_event_effects
    register_past_secret_event_effects(registry)
    from .death_hand_return_secrets import register_death_hand_return_secrets
    register_death_hand_return_secrets(registry)
    from .death_summon_secrets import register_death_summon_secrets
    register_death_summon_secrets(registry)
    from .original_spell_secret_effects import register_original_spell_secret_effects
    register_original_spell_secret_effects(registry)
    from .attack_redirect_secrets import register_attack_redirect_secrets
    register_attack_redirect_secrets(registry)
    from .attack_defender_secrets import register_attack_defender_secrets
    register_attack_defender_secrets(registry)
    from .turn_play_secrets import register_turn_play_secrets
    register_turn_play_secrets(registry)
    from .mana_kidnap_secrets import register_mana_kidnap_secrets
    register_mana_kidnap_secrets(registry)
    from .perjury_plagiarize import register_perjury_plagiarize
    register_perjury_plagiarize(registry)
    from .zombees_secret import register_zombees_secret
    register_zombees_secret(registry)
    from .shenanigans_secret import register_shenanigans_secret
    register_shenanigans_secret(registry)
    from .disco_past_secrets import register_disco_past_secrets
    register_disco_past_secrets(registry)
    from .paired_discovery_finale_cards import register_paired_discovery_finale_cards
    register_paired_discovery_finale_cards(registry)
    from .burndown_card import register_burndown_card
    register_burndown_card(registry)
    from .archmage_tower_cards import register_archmage_tower_cards
    register_archmage_tower_cards(registry)
    from .lunacy_card import register_lunacy_card
    register_lunacy_card(registry)
    from .void_scripture_card import register_void_scripture_card
    register_void_scripture_card(registry)
    from .past_mage_arcane_source_cards import register_past_mage_arcane_sources
    register_past_mage_arcane_sources(registry)
    from .legacy_champion_dependencies import register_legacy_champion_dependencies
    register_legacy_champion_dependencies(registry)
    from .varian_voljin_dependencies import register_varian_voljin_dependencies
    register_varian_voljin_dependencies(registry)
    from .champions_of_azeroth import register_champions_of_azeroth
    register_champions_of_azeroth(registry)
    from .past_nature_basic_effects import register_past_nature_basic_effects
    register_past_nature_basic_effects(registry)
    from .past_nature_choose_one import register_past_nature_choose_one
    register_past_nature_choose_one(registry)
    from .past_nature_deck_resources import register_past_nature_deck_resources
    register_past_nature_deck_resources(registry)
    from .past_nature_copy_discovery import register_past_nature_copy_discovery
    register_past_nature_copy_discovery(registry)
    from .past_nature_draw_growth import register_past_nature_draw_growth
    register_past_nature_draw_growth(registry)
    from .past_nature_delays_resources import register_past_nature_delays_resources
    register_past_nature_delays_resources(registry)
    from .past_druid_nature_source import register_past_druid_nature_metadata
    register_past_druid_nature_metadata(registry)
    from .past_priest_nature_source import register_past_priest_nature_card
    register_past_priest_nature_card(registry)
    from .past_rogue_nature_source import register_past_rogue_nature_cards
    register_past_rogue_nature_cards(registry)
    from .past_warrior_nature_source import register_past_warrior_nature_cards
    register_past_warrior_nature_cards(registry)
    from .past_hunter_nature_leaves import register_past_hunter_nature_leaves
    register_past_hunter_nature_leaves(registry)
    from .past_hunter_nature_source import register_past_hunter_nature_cards
    register_past_hunter_nature_cards(registry)
    from .past_shaman_nature_common import register_past_shaman_nature_common
    register_past_shaman_nature_common(registry)
    from .past_shaman_nature_summons import register_past_shaman_nature_summons
    register_past_shaman_nature_summons(registry)
    from .past_shaman_nature_resources import register_past_shaman_nature_resources
    register_past_shaman_nature_resources(registry)
    from .past_shaman_transforms_joust import register_past_shaman_transforms_joust
    register_past_shaman_transforms_joust(registry)
    from .past_shaman_life_draw import register_past_shaman_life_draw
    register_past_shaman_life_draw(registry)
    from .past_shaman_ranks_overload import register_past_shaman_ranks_overload
    register_past_shaman_ranks_overload(registry)
    from .past_shaman_history_prices import register_past_shaman_history_prices
    register_past_shaman_history_prices(registry)
    from .past_lightning_reflexes import register_past_lightning_reflexes
    register_past_lightning_reflexes(registry)
    from .past_conductivity import register_past_conductivity
    register_past_conductivity(registry)
    from .past_legendary_keywords import register_past_legendary_keywords
    register_past_legendary_keywords(registry)
    from .past_legendary_static_providers import register_past_legendary_static_providers
    register_past_legendary_static_providers(registry)
    from .past_legendary_named_bodies import register_past_legendary_named_bodies
    register_past_legendary_named_bodies(registry)
    from .past_legendary_end_recipes import register_past_legendary_end_recipes
    register_past_legendary_end_recipes(registry)
    from .past_legendary_cast_listeners import register_past_legendary_cast_listeners
    register_past_legendary_cast_listeners(registry)
    from .past_dream_consumers import register_past_dream_consumers
    register_past_dream_consumers(registry)
    from .past_legendary_event_draws import register_past_legendary_event_draws
    register_past_legendary_event_draws(registry)
    from .past_fixed_parts_mines import register_past_fixed_parts_mines
    register_past_fixed_parts_mines(registry)
    from .classic_legendary_consumers import register_classic_legendary_consumers
    register_classic_legendary_consumers(registry)
    from .past_nozdormu_battlefield_clock import register_past_nozdormu_battlefield_clock
    register_past_nozdormu_battlefield_clock(registry)
    from .classic_death_stored_tax import register_classic_death_stored_tax
    register_classic_death_stored_tax(registry)
    from .classic_power_pirate_targets import register_classic_power_pirate_targets
    register_classic_power_pirate_targets(registry)
    from .past_legendary_editions import register_past_legendary_editions
    register_past_legendary_editions(registry)
    from .past_legendary_source_bindings import register_past_legendary_source_bindings
    register_past_legendary_source_bindings(registry)
    from .past_legendary_linked_printings import register_past_legendary_linked_printings
    register_past_legendary_linked_printings(registry)
    from .past_legendary_armor_deck import register_past_legendary_armor_deck
    register_past_legendary_armor_deck(registry)
    from .past_highlander_consumers import register_past_highlander_consumers
    register_past_highlander_consumers(registry)
    from .past_basic_legendary_consumers import register_past_basic_legendary_consumers
    register_past_basic_legendary_consumers(registry)
    from .past_copy_consumers import register_past_copy_consumers
    register_past_copy_consumers(registry)
    from .past_trigger_resource_consumers import register_past_trigger_resource_consumers
    register_past_trigger_resource_consumers(registry)
    from .past_fixed_draw_recruit_consumers import register_past_fixed_draw_recruit_consumers
    register_past_fixed_draw_recruit_consumers(registry)
    from .past_copy_target_resource_consumers import register_past_copy_target_resource_consumers
    register_past_copy_target_resource_consumers(registry)
    from .past_stat_trigger_return_consumers import register_past_stat_trigger_return_consumers
    register_past_stat_trigger_return_consumers(registry)
    from .past_condition_tutor_aura_consumers import register_past_condition_tutor_aura_consumers
    register_past_condition_tutor_aura_consumers(registry)
    from .past_native_grants_transforms import register_past_native_grants_transforms
    register_past_native_grants_transforms(registry)
    from .past_cast_cost_history import register_past_cast_cost_history
    register_past_cast_cost_history(registry)
    from .past_draw_shuffle_copy import register_past_draw_shuffle_copy
    register_past_draw_shuffle_copy(registry)
    from .past_minion_death_waves import register_past_minion_death_waves
    register_past_minion_death_waves(registry)
    from .past_destroyed_group_memory import register_past_destroyed_group_memory
    register_past_destroyed_group_memory(registry)
    from .past_prime_leaves import register_past_prime_leaves
    register_past_prime_leaves(registry)
    from .msshifn_prime_cards import register_msshifn_prime_cards
    register_msshifn_prime_cards(registry)
    from .akama_prime_cards import register_akama_prime_cards
    register_akama_prime_cards(registry)
    from .prime_random_pool_cards import register_prime_random_pool_cards
    register_prime_random_pool_cards(registry)
    from .past_named_death_successors import register_past_named_death_successors
    register_past_named_death_successors(registry)
    from .past_physical_inventory import register_past_physical_inventory
    register_past_physical_inventory(registry)
    from .past_draw_target_history import register_past_draw_target_history
    register_past_draw_target_history(registry)
    from .past_stat_tribe_jade import register_past_stat_tribe_jade
    register_past_stat_tribe_jade(registry)
    from .past_native_conditional_triggers import register_past_native_conditional_triggers
    register_past_native_conditional_triggers(registry)
    from .past_hand_edge_cost_healing import register_past_hand_edge_cost_healing
    register_past_hand_edge_cost_healing(registry)
    from .past_physical_copy_control import register_past_physical_copy_control
    register_past_physical_copy_control(registry)
    from .past_history_spell_cost_treants import register_past_history_spell_cost_treants
    register_past_history_spell_cost_treants(registry)
    from .past_native_copy_swap import register_past_native_copy_swap
    register_past_native_copy_swap(registry)
    from .past_event_fixed_copies import register_past_event_fixed_copies
    register_past_event_fixed_copies(registry)
    from .past_turn_lifecycle import register_past_turn_lifecycle
    register_past_turn_lifecycle(registry)
    from .past_stat_health_cost import register_past_stat_health_cost
    register_past_stat_health_cost(registry)
    from .past_passive_aura_programs import register_past_passive_aura_programs
    register_past_passive_aura_programs(registry)
    from .past_attack_spell_providers import register_past_attack_spell_providers
    register_past_attack_spell_providers(registry)
    from .past_physical_inventory_weapons import register_past_physical_inventory_weapons
    register_past_physical_inventory_weapons(registry)
    from .past_zone_token_draw import register_past_zone_token_draw
    register_past_zone_token_draw(registry)
    from .past_history_resource_providers import register_past_history_resource_providers
    register_past_history_resource_providers(registry)
    from .past_live_provider_pools import register_past_live_provider_pools
    register_past_live_provider_pools(registry)
    from .past_linked_discovery_summons import register_past_linked_discovery_summons
    register_past_linked_discovery_summons(registry)
    from .past_fixed_rewards_turns import register_past_fixed_rewards_turns
    register_past_fixed_rewards_turns(registry)
    from .past_stored_transform_recruit import register_past_stored_transform_recruit
    register_past_stored_transform_recruit(registry)
    from .past_cast_history_followups import register_past_cast_history_followups
    register_past_cast_history_followups(registry)
    from .rogue_teacher_spells import register_rogue_teacher_spells
    register_rogue_teacher_spells(registry)
    registry.validate()
    return registry
