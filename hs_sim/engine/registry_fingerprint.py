"""Canonical registry contents for snapshot and replay compatibility.

Optional inventories are explicit: new registry bookkeeping must not change
the wire identity. Sorting keys and omitting unused additions preserves the
fingerprints of earlier inventories.
"""
from dataclasses import asdict
import hashlib
import json

from .model import PaymentType
from . import record_memo


def _definition_data(card):
    data = asdict(card)
    for key in ('reborn_policy', 'hand_mirror', 'native_condition', 'native_deathrattle',
                'hero_power_use_aura', 'defining_hand_source'):
        if data[key] is None:
            data.pop(key)
    if data['dormant_board_full'] is False:
        data.pop('dormant_board_full')
    if data['cost_payment'] == PaymentType.MANA:
        data.pop('cost_payment')
    if not data['permanent_dormancy']:
        data.pop('permanent_dormancy')
    if data['manual_playable']:
        data.pop('manual_playable')
    if not data['requires_weapon']:
        data.pop('requires_weapon')
    if not data['pay_health_if_hero_healed']:
        data.pop('pay_health_if_hero_healed')
    for spec in data['limited_triggers']:
        if spec['reset'] == 'instance': spec.pop('reset')
    for spec in data['cost_auras']:
        if not spec['first_per_turn']: spec.pop('first_per_turn')
        if spec['every_nth_per_turn'] is None: spec.pop('every_nth_per_turn')
        if not spec['hand_adjacent']: spec.pop('hand_adjacent')
    return data


def _card_data(card):
    data = _definition_data(card)
    for key in ('interactable', 'on_discard', 'on_destroyed'):
        if data[key] is None:
            data.pop(key)
    if not data['stored_deathrattle']:
        data.pop('stored_deathrattle')
    data["keywords"] = sorted(data["keywords"])
    return data


def _encode_rows(rows, memo, label, encode):
    result = []
    for key in sorted(rows):
        row = rows[key]
        data = memo.get(label, row) if memo is not None else None
        if memo is None or record_memo.missing(data):
            data = encode(row)
            if memo is not None:
                memo.put(label, row, data)
        result.append(data)
    return result


def _records(rows):
    return [asdict(rows[key]) for key in sorted(rows)]


def _player_effect(row):
    data = asdict(row)
    if data.get('target_policy') is None:
        data.pop('target_policy', None)
    if data.get('tick_player') == 'controller':
        data.pop('tick_player')
    for name in ('allowed_card_types', 'next_turn_end', 'opponent_spell_cost', 'spell_effects',
                 'capture_health_source', 'stored_spell', 'next_spell_cost_reduction'):
        if not data.get(name):
            data.pop(name, None)
    return data


def _base_inventory(registry):
    memo = record_memo.scope(len(registry._cards))
    return {
        'version': registry.version,
        'cards': _encode_rows(registry._cards, memo, 'fingerprint_card', _card_data),
        'player_effects': [_player_effect(registry._player_effects[k]) for k in sorted(registry._player_effects)],
        'summon_producer_profiles': _records(registry._summon_producer_profiles),
        'end_turn_profiles': _records(registry._end_turn_profiles),
        'end_turn_candidate_profiles': _records(registry._end_turn_candidate_profiles),
        'repeat_witness_profiles': _records(registry._repeat_witness_profiles),
        'cost_query_profiles': _records(registry._cost_query_profiles),
        'pool_cards': _encode_rows(registry._pool_cards, memo, 'fingerprint_pool_card', asdict),
        'pools': _records(registry._pools),
        'excavation_profiles': _records(registry._excavation_profiles),
        'imbue_profiles': _records(registry._imbue_profiles),
        'behaviors': sorted(registry._behaviors),
        'target_rules': sorted(registry._target_rules),
        'secret_conditions': sorted(registry._secret_conditions),
        'trigger_conditions': sorted(registry._trigger_conditions),
        'use_rules': sorted(registry._use_rules),
        'target_visibility': registry._target_visibility,
        'use_visibility': registry._use_visibility,
    }


def _optional_records(registry, payload, *names):
    for name in names:
        rows = getattr(registry, '_' + name)
        if rows:
            payload[name] = _records(rows)


def _add_extensions(registry, payload):
    if registry._assembled_power_profiles:
        from .assembled_powers import profile_signature
        powers = registry._assembled_power_profiles
        payload['assembled_power_profiles'] = [profile_signature(powers[k]) for k in sorted(powers)]
    _optional_records(registry, payload, 'consumption_profiles')
    if registry._historical_deathrattle_spells:
        payload['historical_deathrattle_spells'] = sorted(registry._historical_deathrattle_spells)
    _optional_records(registry, payload,
        'kindred_profiles', 'spell_target_profiles', 'turn_draw_profiles',
        'turn_draw_replacement_profiles', 'spell_mana_freeze_profiles', 'school_freeze_profiles',
        'trigger_value_profiles', 'minion_ability_power_profiles', 'colossal_crew_profiles',
        'native_producer_quantity_profiles', 'temporary_hero_power_profiles',
        'hero_power_discovery_profiles', 'hero_power_value_profiles', 'hero_power_target_profiles',
        'discovery_trigger_profiles', 'hand_parity_profiles', 'spell_value_profiles',
        'source_attack_spell_profiles', 'spell_source_cost_profiles', 'spell_source_cost_observers',
        'dormant_spell_mana_profiles', 'armor_gain_bonus_profiles', 'discovery_guess_profiles',
        'spell_target_group_profiles', 'hand_cost_rank_profiles', 'summon_entry_stats_profiles',
        'next_spell_body_profiles')
    if registry._spell_mirror_ids:
        payload['spell_mirror_ids'] = sorted(registry._spell_mirror_ids)
    if registry._defining_hand_copy_ids:
        payload['defining_hand_copy_ids'] = sorted(registry._defining_hand_copy_ids)
    _optional_records(registry, payload,
        'carved_spell_profiles', 'live_hand_spell_profiles', 'native_stat_gain_profiles')
    if registry._fabled_generation_exclusions:
        payload['fabled_generation_exclusions'] = sorted(registry._fabled_generation_exclusions)
    _optional_records(registry, payload,
        'rotating_discovery_class_profiles', 'held_battlecry_forms_profiles',
        'stored_launch_form_profiles', 'named_minion_boon_profiles')
    if registry._adjoining_spell_profiles:
        groups = {p.spell_card_ids for p in registry._adjoining_spell_profiles.values()}
        payload['adjoining_spell_profiles'] = [{'spell_card_ids': ids} for ids in sorted(groups)]
    _optional_records(registry, payload, 'colossal_reserve_profiles')
    if registry._recruit_expansion_profiles:
        payload['recruit_expansion_profiles'] = [
            dict(id=p.id, inventory_sha256=p.inventory_sha256)
            for _, p in sorted(registry._recruit_expansion_profiles.items())]
    _optional_records(registry, payload,
        'attack_substitution_profiles', 'generation_scopes', 'cost_polarity_profiles',
        'infused_battlecry_profiles', 'remaining_mana_numbers_profiles', 'ability_family_profiles',
        'lifesteal_recipient_profiles', 'hero_health_target_profiles')
    if registry._generation_families:
        payload['generation_families'] = [registry._generation_families[k] for k in sorted(registry._generation_families)]
    _optional_records(registry, payload,
        'kindred_target_profiles', 'corpse_summon_profiles', 'corpse_gain_profiles',
        'secret_expiry_profiles', 'summon_attack_profiles', 'outcast_summon_profiles',
        'assemble_templates', 'assemble_local_restrictions')
    if registry._assemble_inner_conditions:
        payload['assemble_inner_conditions'] = sorted(registry._assemble_inner_conditions)
    if registry._assemble_reaction_continuations:
        payload['assemble_reaction_continuations'] = {
            key: asdict(value) for key, value in sorted(registry._assemble_reaction_continuations.items())}
    _optional_records(registry, payload,
        'assemble_reaction_sources', 'assemble_colossal_sources', 'assemble_on_play_sources',
        'assemble_on_play_death_sources', 'assemble_static_material_sources',
        'assemble_native_end_conditions', 'assemble_fixed_battlecry_sources',
        'assemble_draw_group_sources', 'assemble_deferred_death_sources',
        'assemble_corpse_gain_sources', 'assemble_paid_battlecry_sources',
        'assemble_health_prefix_sources', 'assemble_conditional_death_sources',
        'assemble_hand_progress_sources', 'assemble_reveal_sources', 'assemble_projections',
        'crafted_minion_blueprints')
    if registry._crafted_minion_parts:
        payload['crafted_minion_parts'] = sorted(registry._crafted_minion_parts)
    _optional_records(registry, payload,
        'composed_spell_profiles', 'composed_location_profiles', 'suspicious_discovery_profiles',
        'sham_trial_profiles', 'vanished_card_profiles', 'turn_clock_profiles',
        'standard_pack_profiles')
    if registry._second_player_cards:
        payload['second_player_cards'] = sorted(registry._second_player_cards)
    if registry._random_target_cards:
        payload['random_target_cards'] = sorted(registry._random_target_cards)
    _optional_records(registry, payload,
        'prison_profiles', 'coin_replacement_profiles')
    if registry._invoke_profile is not None:
        payload['invoke_profile'] = asdict(registry._invoke_profile)
    _optional_records(registry, payload,
        'mana_rank_families', 'unidentified_families', 'board_card_families', 'tourists',
        'sideboards', 'hand_combinations', 'deck_size_rules', 'fabled')
    if registry._modular_profiles:
        payload['modular_profiles'] = _records(registry._modular_profiles)
        modules = registry._modular_modules
        payload['modular_modules'] = [_definition_data(modules[k]) for k in sorted(modules)]
        payload['modular_faces'] = _records(registry._modular_faces)
    _optional_records(registry, payload, 'jade_families')
    if registry._cthun_profile is not None:
        payload['cthun_profile'] = asdict(registry._cthun_profile)
    _optional_records(registry, payload,
        'minion_family_profiles', 'body_target_profiles', 'body_target_bindings',
        'body_root_target_bindings', 'indirect_battlecry_bindings', 'historical_battlecry_bindings',
        'generated_whole_target_bindings')
    if registry._source_target_conditions:
        payload['source_target_conditions'] = registry._source_target_conditions
    if registry._target_predicates:
        payload['target_predicates'] = [
            {k: v for k, v in row.items() if k != 'printed_rarities' or v}
            for row in _records(registry._target_predicates)]
    _optional_records(registry, payload,
        'player_target_rules', 'minion_base_stats_profiles', 'passive_hero_power_profiles',
        'native_secret_repeat_profiles')


def compute_fingerprint(registry):
    payload = _base_inventory(registry)
    _add_extensions(registry, payload)
    serialized = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(serialized.encode('utf-8')).hexdigest()
