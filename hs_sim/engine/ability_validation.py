"""Validate a single ability, including its original source and lifetime.

This layer only checks the fields on the ability itself. Registry and match
checks resolve references to actual definitions, entities and event history.
"""

from dataclasses import fields

from .model import (
    AbilityInstance,
    ActivatedAbilitySpec,
    AttackPolicySpec,
    AttackSourceBinding,
    BattlecryRepeatSpec,
    BoardPresenceReference,
    CastWhenDrawnSpec,
    ComboRepeatSpec,
    CostAuraSpec,
    CostPolarityState,
    CounterPolicySpec,
    CthunRitualStamp,
    DeathrattleMemory,
    DeathrattleRepeatSpec,
    DeckSacrificeSpec,
    EndTurnRepeatSpec,
    EndTurnSpec,
    GrowingSpellDamageValue,
    HandMirrorBinding,
    HandProgressSpec,
    HealthLossFloorSpec,
    HealthLossReplacementSpec,
    HealthRule,
    HeroPowerRepeatSpec,
    HeroPowerUseAuraSpec,
    Keyword,
    KeywordAuraSpec,
    KeywordExpiry,
    LimitedTriggerSpec,
    OwnerTurnExpiry,
    PrintedAttackPermit,
    PrintedAttackPolicyDeclaration,
    PrintedWeaponWearDeclaration,
    PrisonPlaybackState,
    RememberedDiscovery,
    SourceAttackSpellValue,
    SpellBaseDamageValue,
    SpellMirrorBinding,
    SpellRemainderDamageValue,
    SpellRepeatSpec,
    SpellSchool,
    SpellStatGrantValue,
    StatRelationOperand,
    StatRelationSpec,
    SummonQuantitySpec,
    TimedKeywordSpec,
    WeaponWearSpec,
    _bool,
    _int,
    _name,
    _optional_id,
    _spell_damage_school_selector,
    higher_cost_witness,
    validate_defining_hand_spec,
    validate_reborn_policy,
)


def validate_ability(ability: AbilityInstance) -> None:
    _source_and_expiry(ability)
    _printed_triggers(ability)
    _native_values(ability)
    _inherited_and_mirrored(ability)
    _keywords_and_stats(ability)
    _attack_and_death_sources(ability)
    _timed_and_triggered(ability)
    _repeats_and_replacements(ability)
    _spell_and_keyword_auras(ability)
    _hand_progress(ability)
    _limited_and_activated(ability)
    _common_fields(ability)


def _has_other_fields(ability, allowed):
    """An exclusive ability cannot carry non-default data from another family."""
    return any(getattr(ability, field.name) != field.default for field in fields(ability) if field.name not in allowed)


def _require_spec(value, expected, message):
    if type(value) is not expected:
        raise ValueError(message)
    value.__post_init__()


def _source_and_expiry(ability):
    native_polarity = (
        ability.kind == 'cost_aura'
        and type(ability.cost_aura) is CostAuraSpec
        and ability.cost_aura.relation == 'friendly_polarity'
    )
    if ability.deathrattle_discovered_from is not None:
        link = ability.deathrattle_discovered_from
        if (
            type(link) is not RememberedDiscovery
            or ability.kind != 'deathrattle'
            or ability.origin != 'granted'
            or ability.source_id is None
            or ability.deathrattle_card_id != link.card_id
            or ability.deathrattle_grant_card_id is None
            or ability.expires_turn is not None
            or ability.consumed
            or not ability.remove_on_silence
        ):
            raise ValueError('Discovered Deathrattle requires its removable original selection provenance')
        link.__post_init__()
    if (
        ability.kind == 'deathrattle'
        and ability.origin == 'granted'
        and ability.deathrattle_card_id is not None
        and ability.deathrattle_inherited_from is None
        and ability.deathrattle_copied_from is None
        and ability.consumed_card_id is None
        and ability.magnetic_id is None
        and ability.deathrattle_discovered_from is None
    ):
        raise ValueError('Printed granted Deathrattle requires its original discovery provenance')
    if native_polarity != (ability.cost_polarity is not None):
        raise ValueError('Polarity state requires its actual native aura')
    if ability.cost_polarity is not None:
        if (
            type(ability.cost_polarity) is not CostPolarityState
            or ability.origin != 'printed'
            or ability.source_id is None
        ):
            raise ValueError('Native polarity requires an independent removable printed source')
        ability.cost_polarity.__post_init__()
        allowed = {'id', 'kind', 'source_id', 'origin', 'cost_aura', 'cost_polarity'}
        if _has_other_fields(ability, allowed):
            raise ValueError('Native polarity cannot mix another attachment operation')
    _int(ability.id, 'ability ID', 1)
    if ability.draw_cast is not None:
        if (
            type(ability.draw_cast) is not CastWhenDrawnSpec
            or ability.draw_cast != CastWhenDrawnSpec()
            or ability.kind != 'keyword'
            or ability.keyword != Keyword.CASTS_WHEN_DRAWN
            or ability.origin != 'granted'
            or ability.source_id is None
            or ability.expires_turn is not None
            or ability.timed_keyword is not None
        ):
            raise ValueError('Granted draw casting requires its finite persistent spell declaration')
        ability.draw_cast.__post_init__()
    if ability.kind in ('random_targets', 'hero_power_targets'):
        allowed = {'id', 'kind', 'source_id', 'origin', 'magnetic_id'}
        if ability.kind == 'hero_power_targets':
            allowed.remove('magnetic_id')
        if ability.origin != 'printed' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Native random targets require a pure removable printed source')
    if ability.prison_playback is not None:
        if (
            type(ability.prison_playback) is not PrisonPlaybackState
            or ability.kind != 'trigger'
            or ability.event != 'turn_ended'
            or ability.end_turn is None
        ):
            raise ValueError('Prison memory requires its classified end-turn body')
        ability.prison_playback.__post_init__()
    if ability.carved_spell_id is not None:
        _name(ability.carved_spell_id, 'carved original spell')
        if ability.kind != 'battlecry' and not (
            ability.kind == 'trigger' and ability.event == 'attack_finished' and ability.origin == 'printed'
        ):
            raise ValueError('Stored spell requires its native Battlecry or weapon attack body')
    if ability.dark_gift_id is not None:
        from .dark_gift_echo import validate_ability as validate_dark_gift_ability

        validate_dark_gift_ability(ability)
    _optional_id(ability.spell_aura_id, 'original spell Aura')
    if ability.limited_trigger_deadline is not None:
        if (
            type(ability.limited_trigger_deadline) is not OwnerTurnExpiry
            or ability.kind != 'limited_trigger'
            or ability.limited_trigger is None
            or ability.limited_trigger.event != 'turn_started'
            or ability.limited_trigger.uses != 1
            or ability.limited_trigger.reset != 'instance'
            or ability.limited_trigger.keyword is not None
            or ability.expires_turn is not None
        ):
            raise ValueError('Finite start deadline requires one original once-only start attachment')
        ability.limited_trigger_deadline.__post_init__()
        if ability.limited_trigger_deadline.boundary != 'turn_started':
            raise ValueError('Finite start deadline requires its original next-start clock')


def _printed_triggers(ability):
    if ability.kind == 'spell_aura':
        allowed = {'id', 'kind', 'source_id', 'origin', 'spell_aura_id'}
        if (
            ability.origin != 'granted'
            or ability.source_id is None
            or ability.spell_aura_id is None
            or _has_other_fields(ability, allowed)
        ):
            raise ValueError('Spell Aura requires one pure immutable original spell link')
    elif ability.spell_aura_id is not None:
        raise ValueError('Only a spell Aura attachment carries its original spell')
    if ability.kind == 'after_play':
        allowed = {'id', 'kind', 'source_id', 'origin', 'behavior_id', 'expires_turn'}
        if (
            ability.origin != 'granted'
            or ability.source_id is None
            or ability.expires_turn is None
            or _has_other_fields(ability, allowed)
        ):
            raise ValueError('After-play requires a pure granted current-turn physical body')
    if ability.kind == 'aura_duration_bonus':
        allowed = {'id', 'kind', 'source_id', 'origin'}
        if ability.origin != 'granted' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Aura duration requires one pure granted extra-turn attachment')
    if ability.kind == 'prepare':
        allowed = {'id', 'kind', 'source_id', 'origin', 'magnetic_id'}
        if ability.origin != 'granted' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Granted Prepare requires a pure removable physical ability')
    if ability.kind == 'turn_draw_suppression':
        _name(ability.turn_draw_card_id, 'native turn draw declaration')
        allowed = {'id', 'kind', 'source_id', 'origin', 'turn_draw_card_id'}
        if ability.origin != 'printed' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Turn draw suppression requires one removable native printed source')
    elif ability.turn_draw_card_id is not None:
        raise ValueError('Only turn draw suppression carries its declaration')
    if ability.kind == 'native_stat_gain':
        _name(ability.native_stat_gain_card_id, 'native stat-gain declaration')
        allowed = {'id', 'kind', 'source_id', 'origin', 'native_stat_gain_card_id'}
        if ability.origin != 'printed' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Native stat gain requires its pure removable printed source')
    elif ability.native_stat_gain_card_id is not None:
        raise ValueError('Only native stat gain carries its declaration')
    if ability.kind == 'colossal_reserve':
        from .colossal_reserves import validate_ability as validate_colossal_reserve

        validate_colossal_reserve(ability)
    elif ability.colossal_reserve_card_id is not None or ability.colossal_remaining is not None:
        raise ValueError('Only native finite Colossals carry their remaining appendages')
    if ability.kind == 'class_discovery':
        _name(ability.class_discovery_card_id, 'native discovery class declaration')
        from .rotating_discovery_classes import VALUES

        if ability.discovery_class not in VALUES:
            raise ValueError('Native discovery class requires a constructed class')
        allowed = {'id', 'kind', 'source_id', 'origin', 'class_discovery_card_id', 'discovery_class'}
        if (
            ability.origin != 'printed'
            or ability.source_id is None
            or ability.consumed
            or _has_other_fields(ability, allowed)
        ):
            raise ValueError('Native discovery class cannot carry unrelated granted state')
    elif ability.class_discovery_card_id is not None or ability.discovery_class is not None:
        raise ValueError('Only native discovery class sources carry their parameter')


def _native_values(ability):
    if ability.kind == 'remaining_mana_numbers':
        _name(ability.remaining_mana_card_id, 'remaining-mana declaration')
        allowed = {'id', 'kind', 'source_id', 'origin', 'remaining_mana_card_id'}
        if ability.origin != 'printed' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Remaining-mana numbers require one pure native printed source')
    elif ability.remaining_mana_card_id is not None:
        raise ValueError('Only remaining-mana numbers carry their declaration')
    if ability.kind == 'native_producer_quantity':
        _name(ability.native_producer_quantity_card_id, 'native producer quantity declaration')
        allowed = {'id', 'kind', 'source_id', 'origin', 'native_producer_quantity_card_id'}
        if ability.origin != 'printed' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Native quantity requires one removable pure printed source')
    elif ability.native_producer_quantity_card_id is not None:
        raise ValueError('Only native quantity sources carry their declaration')
    if ability.kind == 'spell_base_value':
        if type(ability.spell_base_value) not in (
            SpellBaseDamageValue,
            SpellRemainderDamageValue,
            SourceAttackSpellValue,
            GrowingSpellDamageValue,
        ):
            raise ValueError('Native spell requires its complete typed base value')
        ability.spell_base_value.__post_init__()
        allowed = {'id', 'kind', 'source_id', 'origin', 'spell_base_value'}
        if ability.origin != 'granted' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Native spell value cannot mix unrelated ability material')
    elif ability.spell_base_value is not None:
        raise ValueError('Only native spell values carry base damage material')
    if ability.kind == 'spell_stat_value':
        if type(ability.spell_stat_value) is not SpellStatGrantValue:
            raise ValueError('Native stat spell requires complete frozen bonuses')
        ability.spell_stat_value.__post_init__()
        allowed = {'id', 'kind', 'source_id', 'origin', 'spell_stat_value'}
        if (
            ability.origin != 'granted'
            or ability.source_id != ability.spell_stat_value.cause.source_id
            or _has_other_fields(ability, allowed)
        ):
            raise ValueError('Native stat spell cannot mix unrelated ability material')
    elif ability.spell_stat_value is not None:
        raise ValueError('Only native stat spells carry frozen bonuses')
    if ability.kind == 'spell_resummon_value':
        from .destruction_resummon_spells import SpellResummonValue

        if type(ability.spell_resummon_value) is not SpellResummonValue:
            raise ValueError('Native resummoning spell requires its complete original group')
        ability.spell_resummon_value.__post_init__()
        allowed = {'id', 'kind', 'source_id', 'origin', 'spell_resummon_value'}
        if ability.origin != 'granted' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Native resummoning spell cannot mix unrelated material')
    elif ability.spell_resummon_value is not None:
        raise ValueError('Only resummoning spells carry an original destruction group')
    if ability.kind == 'corpse_gain':
        _name(ability.corpse_gain_card_id, 'native corpse gain card')
        if ability.origin != 'printed' or ability.source_id is None or not ability.remove_on_silence:
            raise ValueError('Corpse gain requires a removable native physical source')
        allowed = {'id', 'kind', 'source_id', 'origin', 'corpse_gain_card_id'}
        if _has_other_fields(ability, allowed):
            raise ValueError('Corpse gain source cannot carry an unrelated ability profile')
    elif ability.corpse_gain_card_id is not None:
        raise ValueError('Only corpse gain sources carry their native declaration')


def _inherited_and_mirrored(ability):
    if ability.deathrattle_inherited_from is not None:
        link = ability.deathrattle_inherited_from
        if (
            type(link) is not tuple
            or len(link) != 2
            or any(type(x) is not int or x < 1 for x in link)
            or ability.kind != 'deathrattle'
            or ability.origin != 'granted'
            or ability.source_id is None
            or ability.deathrattle_grant_card_id is None
            or ability.expires_turn is not None
            or ability.consumed
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Inherited Deathrattle requires a removable physical death declaration')
    if ability.deathrattle_copied_from is not None:
        from .deathrattle_copies import CopiedDeathrattleSource

        material = ability.deathrattle_copied_from
        if (
            type(material) is not CopiedDeathrattleSource
            or type(material.original) is not AbilityInstance
            or material.original.id >= ability.id
            or material.next_attachment_id > ability.id
            or ability.kind != 'deathrattle'
            or ability.origin != 'granted'
            or ability.source_id is None
            or ability.deathrattle_grant_card_id is None
            or ability.deathrattle_inherited_from is not None
            or ability.expires_turn is not None
            or ability.consumed
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Copied Deathrattle requires older complete removable physical material')
        material.__post_init__()
    if ability.deathrattle_memory is not None:
        if type(ability.deathrattle_memory) is not DeathrattleMemory:
            raise ValueError('Expected typed native Deathrattle memory')
        ability.deathrattle_memory.__post_init__()
        granted_copy = (
            ability.origin == 'granted'
            and ability.deathrattle_memory.spec.kind == 'copy_summon'
            and ability.deathrattle_memory.summon_copy is not None
            and ability.deathrattle_grant_card_id is not None
            and ability.deathrattle_card_id is None
        )
        if (
            ability.kind != 'deathrattle'
            or ability.origin != 'printed'
            and ability.deathrattle_inherited_from is None
            and ability.deathrattle_copied_from is None
            and ability.deathrattle_discovered_from is None
            and not granted_copy
            or ability.source_id is None
            or ability.expires_turn is not None
            or ability.consumed
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Native Deathrattle memory requires printed or inherited physical provenance')
    if ability.kind == 'board_full_awaken':
        allowed = {'id', 'kind', 'source_id', 'origin'}
        if ability.origin != 'printed' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('Full-board awakening requires an unconsumed removable native declaration')
    if ability.native_condition is not None:
        from .native_conditions import leaf

        if (
            ability.kind != leaf(ability.native_condition)
            or ability.origin != 'printed'
            or ability.source_id is None
            or ability.expires_turn is not None
            or ability.consumed
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Conditional provider requires removable unconsumed native printed provenance')
    if ability.hand_mirror is not None:
        if type(ability.hand_mirror) is not HandMirrorBinding:
            raise ValueError('Hand mirror requires its complete native binding')
        ability.hand_mirror.__post_init__()
        allowed = {'id', 'kind', 'source_id', 'origin', 'hand_mirror'}
        if (
            ability.kind != 'hand_mirror'
            or ability.origin != 'printed'
            or ability.source_id is None
            or _has_other_fields(ability, allowed)
        ):
            raise ValueError('Hand mirror requires a pure native source')
    elif ability.kind == 'hand_mirror':
        raise ValueError('Hand mirror lost its native binding')
    if ability.spell_mirror is not None:
        if type(ability.spell_mirror) is not SpellMirrorBinding:
            raise ValueError('Spell mirror requires its native binding')
        ability.spell_mirror.__post_init__()
        allowed = {'id', 'kind', 'source_id', 'origin', 'spell_mirror'}
        if (
            ability.kind != 'spell_mirror'
            or ability.origin != 'printed'
            or ability.source_id is None
            or _has_other_fields(ability, allowed)
        ):
            raise ValueError('Spell mirror requires a pure native source')
    elif ability.kind == 'spell_mirror':
        raise ValueError('Spell mirror lost its native binding')


# Other operands, including current Health, allow a different lifecycle.
ACTIVE_PRINTED_RELATIONS = {
    StatRelationOperand.CONTROLLER_HAS_WEAPON: 'Weapon-presence attack requires an active native printed declaration',
    StatRelationOperand.CONTROLLER_OPPONENT_TURN: 'Opponent-turn Attack requires an active native printed declaration',
    StatRelationOperand.CONTROLLER_DISCARD_COUNT: 'Discard-count attack requires an active native printed declaration',
    StatRelationOperand.CONTROLLER_SPELL_CAST_COUNT: 'Spell-count stats require an active native printed declaration',
    StatRelationOperand.CONTROLLER_DECK_COUNT: 'Deck-count attack requires an active native printed declaration',
    StatRelationOperand.CONTROLLER_ARMOR: 'Controller-armor weapon Attack requires an active native printed declaration',
    StatRelationOperand.OTHER_BATTLEFIELD_TRIBE_COUNT: 'Other battlefield tribe Attack requires an active native printed declaration',
    StatRelationOperand.CONTROLLER_OVERLOADED_MANA: 'Overload weapon Attack requires an active native printed declaration',
    StatRelationOperand.CONTROLLER_HAS_SPELL_DAMAGE: 'Spell Damage weapon Attack requires an active native printed declaration',
    StatRelationOperand.CONTROLLER_HERO_ATTACK: 'Native hero/Imp Attack requires an active printed declaration',
    StatRelationOperand.CONTROLLER_IMP_COUNT: 'Native hero/Imp Attack requires an active printed declaration',
    StatRelationOperand.CONTROLLER_OTHER_SELF_SUMMON_COUNT: 'Named summon attributes require an active native printed declaration',
}


def _keywords_and_stats(ability):
    validate_reborn_policy(ability.reborn_policy, ability.keyword)
    if ability.reborn_policy is not None and (
        ability.kind != 'keyword'
        or ability.origin not in ('granted', 'printed')
        or ability.remove_on_silence is not True
        or ability.timed_keyword is not None
        or ability.origin == 'printed'
        and (ability.source_id is None or ability.expires_turn is not None)
    ):
        raise ValueError('Full-health Reborn requires a removable keyword grant or native declaration')
    if ability.kind in ('cleave', 'crafted_dormant_entry'):
        allowed = {'id', 'kind', 'source_id', 'origin'}
        if ability.origin != 'printed' or ability.source_id is None or _has_other_fields(ability, allowed):
            if ability.kind == 'crafted_dormant_entry':
                raise ValueError('Crafted dormancy requires a pure native removable declaration')
            raise ValueError('Cleave requires a pure native removable declaration')
    if ability.cthun_ritual is not None:
        if type(ability.cthun_ritual) is not CthunRitualStamp:
            raise ValueError('Cthun Taunt requires its typed original ritual stamp')
        ability.cthun_ritual.__post_init__()
        if (
            ability.kind != 'keyword'
            or ability.keyword != Keyword.TAUNT
            or ability.origin != 'granted'
            or ability.remove_on_silence
        ):
            raise ValueError('Cthun ritual ability requires permanent granted Taunt')
        allowed = {'id', 'kind', 'keyword', 'origin', 'remove_on_silence', 'cthun_ritual'}
        if _has_other_fields(ability, allowed):
            raise ValueError('Cthun Taunt cannot carry other ability state')
    if ability.kind == 'stat_relation':
        if type(ability.stat_relation) is not StatRelationSpec:
            raise ValueError('Stat relation requires a typed specification')
        ability.stat_relation.__post_init__()
        if ability.magnetic_id is not None or not ability.remove_on_silence:
            raise ValueError('Stat relations require removable non-fusion lifecycle')
        if ability.stat_relation.operand == StatRelationOperand.SELF_DAMAGED and ability.origin != 'printed':
            raise ValueError('Self-damaged attack currently requires a printed declaration')
        error = ACTIVE_PRINTED_RELATIONS.get(ability.stat_relation.operand)
        if error and (ability.origin != 'printed' or ability.source_id is None
                      or ability.expires_turn is not None or ability.consumed):
            raise ValueError(error)
    elif ability.stat_relation is not None:
        raise ValueError('Only stat relation abilities carry StatRelationSpec')


def _attack_and_death_sources(ability):
    if ability.attack_policy_declaration is not None:
        if (
            ability.kind != 'attack_policy'
            or type(ability.attack_policy_declaration) is not PrintedAttackPolicyDeclaration
        ):
            raise ValueError('Only attack policies carry a printed declaration')
        ability.attack_policy_declaration.__post_init__()
    if ability.kind == 'attack_policy' and ability.origin == 'printed' and ability.attack_policy_declaration is None:
        raise ValueError('Printed attack policy requires its exact declaration')
    if ability.kind == 'printed_attack_permit':
        if type(ability.printed_attack_permit) is not PrintedAttackPermit:
            raise ValueError('Printed attack permit requires its typed payload')
        ability.printed_attack_permit.__post_init__()
        if (
            ability.origin != 'granted'
            or ability.expires_turn is None
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Printed attack permit requires temporary local granted lifecycle')
    elif ability.printed_attack_permit is not None:
        raise ValueError('Only printed attack permits carry their payload')
    if ability.kind == 'attack_policy':
        _require_spec(ability.attack_policy, AttackPolicySpec, 'Attack policy ability requires AttackPolicySpec')
    elif ability.attack_policy is not None:
        raise ValueError('Only attack policy abilities carry AttackPolicySpec')
    if ability.attack_source_binding is not None:
        if ability.kind != 'attack_policy' or type(ability.attack_source_binding) is not AttackSourceBinding:
            raise ValueError('Only attack policy abilities carry AttackSourceBinding')
        ability.attack_source_binding.__post_init__()
        if ability.origin != 'granted' or ability.source_id != ability.attack_source_binding.reference.entity_id:
            raise ValueError('Bound attack grant must identify its original physical source')
    if ability.end_turn is not None:
        if type(ability.end_turn) is not EndTurnSpec:
            raise ValueError('Expected EndTurnSpec')
        ability.end_turn.__post_init__()
        if ability.kind not in ('trigger', 'dormant_trigger') or ability.event != 'turn_ended':
            raise ValueError('Only turn_ended trigger abilities carry EndTurnSpec')
    for name in ('deathrattle_card_id', 'deathrattle_grant_card_id'):
        value = getattr(ability, name)
        if value is not None:
            _name(value, name)
            if ability.kind != 'deathrattle':
                raise ValueError('Only Deathrattles carry declaration/grant provenance')
    if ability.kind == 'deathrattle' and ability.origin == 'printed' and ability.deathrattle_card_id is None:
        raise ValueError('Printed Deathrattle requires its declaration card')
    if ability.deathrattle_grant_card_id is not None and (ability.origin != 'granted' or ability.source_id is None):
        raise ValueError('Deathrattle grant provenance requires an identified grant')
    if (
        ability.kind == 'deathrattle'
        and ability.origin == 'granted'
        and ability.source_id is not None
        and ability.deathrattle_grant_card_id is None
    ):
        raise ValueError('Identified Deathrattle grant requires its captured source card')
    _optional_id(ability.consumed_card_id, 'consumed native card')
    if ability.devour_parent is not None:
        if (
            ability.kind != 'deathrattle'
            or type(ability.devour_parent) is not BoardPresenceReference
            or ability.deathrattle_card_id is None
            or ability.consumed_card_id is not None
        ):
            raise ValueError('Devoured Maw requires its original pure parent residence binding')
        ability.devour_parent.__post_init__()
    if ability.consumed_card_id is not None and (
        ability.kind != 'deathrattle' or ability.origin != 'granted' or ability.deathrattle_card_id is None
    ):
        raise ValueError('Consumed card parameters require an identified granted Deathrattle')


_ABILITY_KINDS = frozenset({
    'activated', 'after_play', 'attack_policy', 'aura', 'aura_duration_bonus', 'battlecry',
    'battlecry_repeat', 'board_full_awaken', 'card_cast_repeat', 'card_spell_repeat', 'choose_both',
    'class_discovery', 'cleave', 'colossal_reserve', 'combo', 'combo_repeat', 'corpse_gain',
    'cost_aura', 'counter_policy', 'crafted_dormant_entry', 'deathrattle', 'deathrattle_repeat',
    'deck_sacrifice', 'defining_hand_source', 'dormant_trigger', 'end_turn_repeat', 'hand_mirror',
    'hand_progress', 'health_loss_floor', 'health_loss_replacement', 'health_rule', 'hero_power_repeat',
    'hero_power_targets', 'hero_power_use_aura', 'keyword', 'keyword_aura', 'limited_trigger',
    'native_producer_quantity', 'native_stat_gain', 'on_awaken', 'on_destroyed', 'on_discard',
    'on_launch', 'on_play', 'on_use', 'prepare', 'printed_attack_permit', 'random_targets',
    'remaining_mana_numbers', 'rewind_retention', 'school_freeze', 'spell_aura', 'spell_base_value',
    'spell_damage', 'spell_mirror', 'spell_repeat', 'spell_resummon_value', 'spell_stat_value',
    'stat_relation', 'summon_quantity', 'transform_replacement', 'trigger', 'turn_draw_suppression',
    'weapon_wear_policy'
})


def _timed_and_triggered(ability):
    if ability.timed_keyword is not None:
        if type(ability.timed_keyword) is not TimedKeywordSpec:
            raise ValueError('Expected TimedKeywordSpec')
        ability.timed_keyword.__post_init__()
        if (
            ability.kind != 'keyword'
            or ability.keyword != ability.timed_keyword.keyword
            or ability.expires_turn is not None
        ):
            raise ValueError('Timed keyword must match its flag and use only one expiry policy')
        if ability.keyword_expiry is not None:
            if type(ability.keyword_expiry) is not KeywordExpiry:
                raise ValueError('Expected KeywordExpiry')
            ability.keyword_expiry.__post_init__()
            if ability.keyword_expiry.boundary != ability.timed_keyword.boundary:
                raise ValueError('Timed keyword and deadline boundaries disagree')
    elif ability.keyword_expiry is not None:
        raise ValueError('Keyword expiry requires a timed keyword specification')
    if ability.kind == 'combo':
        _name(ability.combo_card_id, 'Combo declaration card')
    elif ability.combo_card_id is not None:
        raise ValueError('Only Combo abilities have a Combo declaration card')
    if ability.kind == 'battlecry':
        _name(ability.battlecry_card_id, 'Battlecry declaration card')
    elif ability.battlecry_card_id is not None:
        raise ValueError('Only Battlecry abilities have a declaration card')
    _optional_id(ability.magnetic_id, 'magnetic group')
    _optional_id(ability.source_id, 'ability source_id')
    _optional_id(ability.expires_turn, 'ability expires_turn')
    _int(ability.divine_shield_hits, 'Divine Shield hits taken', 0)
    if ability.divine_shield_hits and (
        ability.kind != 'keyword'
        or ability.keyword != Keyword.DIVINE_SHIELD
        or ability.divine_shield_hits > 3
        or ability.divine_shield_hits == 3
        and not ability.consumed
    ):
        raise ValueError('Only a physical Divine Shield carries its bounded hit count')
    if not isinstance(ability.kind, str) or ability.kind not in _ABILITY_KINDS:
        raise ValueError('unsupported ability kind')
    if ability.kind == 'school_freeze':
        allowed = {'id', 'kind', 'source_id', 'origin', 'behavior_id', 'consumed'}
        if ability.origin != 'printed' or ability.source_id is None or _has_other_fields(ability, allowed):
            raise ValueError('School Freeze requires its pure removable native entry gate')
    if ability.kind == 'transform_replacement':
        allowed = {'id', 'kind', 'source_id', 'origin', 'native_condition'}
        if (
            ability.native_condition is None
            or ability.native_condition.kind != 'transform_destination_plus_two'
            or _has_other_fields(ability, allowed)
        ):
            raise ValueError('Transformation replacement requires a pure native declaration')
    if ability.kind == 'hero_power_use_aura':
        if type(ability.hero_power_use_aura) is not HeroPowerUseAuraSpec:
            raise ValueError('Native Hero Power use aura requires its complete declaration')
        ability.hero_power_use_aura.__post_init__()
        if (
            ability.origin != 'printed'
            or ability.expires_turn is not None
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Hero Power use aura requires a removable ordinary native source')
    elif ability.hero_power_use_aura is not None:
        raise ValueError('Only Hero Power use auras carry their cap declaration')
    if ability.kind in ('on_discard', 'on_destroyed'):
        if ability.origin != 'printed' or ability.source_id is None or ability.remove_on_silence is not True:
            raise ValueError('Own-discard body requires a removable native declaration')
        allowed = {'id', 'kind', 'source_id', 'origin', 'behavior_id', 'remove_on_silence'}
        if _has_other_fields(ability, allowed):
            raise ValueError('Own-discard declaration cannot carry another ability profile')


def _repeats_and_replacements(ability):
    if ability.kind == 'end_turn_repeat':
        _require_spec(ability.end_turn_repeat, EndTurnRepeatSpec, 'End-turn repeat requires EndTurnRepeatSpec')
    elif ability.end_turn_repeat is not None:
        raise ValueError('Only end-turn repeat abilities carry EndTurnRepeatSpec')
    if ability.kind == 'hero_power_repeat':
        _require_spec(ability.hero_power_repeat, HeroPowerRepeatSpec, 'Hero power repeat requires HeroPowerRepeatSpec')
    elif ability.hero_power_repeat is not None:
        raise ValueError('Only hero power repeat abilities carry HeroPowerRepeatSpec')
    if ability.kind == 'summon_quantity':
        _require_spec(ability.summon_quantity, SummonQuantitySpec, 'Typed summon quantity specification required')
    elif ability.summon_quantity is not None:
        raise ValueError('Quantity specification on another ability kind')
    if ability.kind == 'health_loss_floor':
        _require_spec(ability.health_loss_floor, HealthLossFloorSpec, 'Health loss floor requires its typed specification')
    elif ability.health_loss_floor is not None:
        raise ValueError('Only health loss floor abilities carry their specification')
    if ability.kind == 'weapon_wear_policy':
        if type(ability.weapon_wear_policy) is not WeaponWearSpec:
            raise ValueError('Expected typed wear policy')
        ability.weapon_wear_policy.__post_init__()
        if ability.weapon_wear_declaration is not None:
            if type(ability.weapon_wear_declaration) is not PrintedWeaponWearDeclaration:
                raise ValueError('Expected printed wear declaration')
            ability.weapon_wear_declaration.__post_init__()
        if ability.origin == 'printed' and ability.weapon_wear_declaration is None:
            raise ValueError('Printed wear policy lacks identity')
    elif ability.weapon_wear_policy is not None or ability.weapon_wear_declaration is not None:
        raise ValueError('Wear fields on another ability kind')
    if ability.kind == 'health_loss_replacement':
        _require_spec(ability.health_loss_replacement, HealthLossReplacementSpec, 'Health loss replacement requires a specification')
    elif ability.health_loss_replacement is not None:
        raise ValueError('Only health loss replacements carry their specification')
    if ability.kind == 'deathrattle_repeat':
        _require_spec(ability.deathrattle_repeat, DeathrattleRepeatSpec, 'Deathrattle repetition requires its specification')
    elif ability.deathrattle_repeat is not None:
        raise ValueError('Only Deathrattle repeat abilities carry a repeat specification')
    if ability.kind == 'battlecry_repeat':
        _require_spec(ability.battlecry_repeat, BattlecryRepeatSpec, 'Battlecry repeat requires BattlecryRepeatSpec')
    elif ability.battlecry_repeat is not None:
        raise ValueError('Only Battlecry repeat auras carry BattlecryRepeatSpec')
    if ability.kind == 'combo_repeat':
        _require_spec(ability.combo_repeat, ComboRepeatSpec, 'Combo repeat requires ComboRepeatSpec')
    elif ability.combo_repeat is not None:
        raise ValueError('Only Combo repeat auras carry ComboRepeatSpec')
    if ability.kind in ('spell_repeat', 'card_spell_repeat', 'card_cast_repeat'):
        _require_spec(ability.spell_repeat, SpellRepeatSpec, 'Spell repeat requires SpellRepeatSpec')
    elif ability.spell_repeat is not None:
        raise ValueError('Only spell repeat auras or card attachments carry SpellRepeatSpec')
    if ability.kind in ('card_spell_repeat', 'card_cast_repeat') and (
        ability.spell_repeat.class_mode != 'any'
        or ability.spell_repeat.match is not None
        or ability.origin != 'granted'
        or ability.consumed
        or not ability.remove_on_silence
        or ability.magnetic_id is not None
    ):
        raise ValueError('Card spell repeats require active unconditional removable grants')
    if ability.kind == 'card_cast_repeat':
        allowed = {'id', 'kind', 'source_id', 'expires_turn', 'spell_repeat'}
        if (
            ability.spell_repeat.casts != 2
            or ability.source_id is None
            or any(
                getattr(ability, name) != spec.default
                for name, spec in ability.__dataclass_fields__.items()
                if name not in allowed
            )
        ):
            raise ValueError('All-CAST card repeats require only two casts and their complete original source')


def _spell_and_keyword_auras(ability):
    _spell_damage_school_selector(ability.spell_damage_schools)
    fire_grant = (
        ability.origin == 'granted'
        and ability.spell_damage == 1
        and ability.spell_damage_schools == (SpellSchool.FIRE,)
        and not any(
            getattr(ability, name) != spec.default
            for name, spec in ability.__dataclass_fields__.items()
            if name not in {'id', 'kind', 'source_id', 'magnetic_id', 'spell_damage', 'spell_damage_schools'}
        )
    )
    if ability.spell_damage_schools and (
        ability.kind != 'spell_damage'
        or ability.spell_damage <= 0
        or ability.origin != 'printed'
        and not fire_grant
        or ability.source_id is None
        or ability.consumed
        or ability.expires_turn is not None
        or not ability.remove_on_silence
        or ability.magnetic_id is not None
        and not fire_grant
    ):
        raise ValueError('School spell damage requires a positive native removable minion declaration')
    if ability.kind == 'keyword_aura':
        if type(ability.keyword_aura) is not KeywordAuraSpec:
            raise ValueError('Keyword aura requires KeywordAuraSpec')
        ability.keyword_aura.__post_init__()
        if (
            ability.keyword_aura.condition != 'always'
            or ability.keyword_aura.tribes_any
            or ability.keyword_aura.card_ids
            or ability.keyword_aura.target in ('friendly_leftmost_minion', 'friendly_rightmost_minion')
        ) and (
            ability.origin != 'printed'
            or ability.source_id is None
            or ability.expires_turn is not None
            or ability.consumed
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Conditional self keywords require native removable non-fusion declarations')
    elif ability.keyword_aura is not None:
        raise ValueError('Only keyword auras carry KeywordAuraSpec')
    if ability.kind == 'deck_sacrifice':
        _require_spec(ability.deck_sacrifice, DeckSacrificeSpec, 'Deck sacrifice aura requires DeckSacrificeSpec')
    elif ability.deck_sacrifice is not None:
        raise ValueError('Only deck sacrifice auras carry DeckSacrificeSpec')


def _hand_progress(ability):
    # Most abilities have no hand progress. Require exact defaults here so
    # False, 0.0 and mutable empty containers still reach the strict checks.
    if (
        ability.hand_progress is None
        and ability.defining_card_id is None
        and ability.kind not in ('hand_progress', 'defining_hand_source')
        and type(ability.progress_value) is int and not ability.progress_value
        and type(ability.progress_completions) is int and not ability.progress_completions
        and type(ability.progress_keys) is tuple and not ability.progress_keys
        and type(ability.progress_units) is tuple and not ability.progress_units
    ):
        return
    _int(ability.progress_value, 'hand progress value', 0)
    _int(ability.progress_completions, 'hand progress completions', 0)
    if type(ability.progress_keys) is not tuple or any(type(k) is not str or not k for k in ability.progress_keys):
        raise ValueError('Progress witnesses must be immutable keys')
    if len(set(ability.progress_keys)) != len(ability.progress_keys):
        raise ValueError('Duplicate progress witness')
    if type(ability.progress_units) is not tuple or len(ability.progress_units) != len(ability.progress_keys):
        raise ValueError('Progress witnesses require matching immutable unit counts')
    for units in ability.progress_units:
        _int(units, 'progress witness units', 1)
    for key in ability.progress_keys:
        if key.startswith('higher_cost:'):
            higher_cost_witness(key)
            if (
                ability.kind != 'hand_progress'
                or ability.hand_progress is None
                or ability.hand_progress.kind != 'higher_cost_play'
            ):
                raise ValueError('Higher-cost witnesses belong only to their native held condition')
            continue
        prefix, separator, number = key.partition(':')
        if (
            prefix not in ('play', 'death', 'event', 'cast', 'payment', 'consumption')
            or separator != ':'
            or not number.isascii()
            or not number.isdigit()
            or str(int(number)) != number
            or int(number) < 1
        ):
            raise ValueError('Invalid progress witness key')
        if prefix in ('payment', 'consumption') and (
            ability.kind != 'hand_progress'
            or ability.hand_progress is None
            or ability.hand_progress.kind != 'mana_spent'
        ):
            raise ValueError('Debit keys belong only to native held mana progress')
    if ability.kind in ('hand_progress', 'defining_hand_source'):
        if type(ability.hand_progress) is not HandProgressSpec:
            raise ValueError('Hand progress requires a specification')
        ability.hand_progress.__post_init__()
        if ability.hand_progress.amount_basis == 'one' and any(units != 1 for units in ability.progress_units):
            raise ValueError('Unit progress requires one unit per witness')
        if (
            ability.progress_value > ability.hand_progress.goal
            or ability.consumed != (ability.progress_value == ability.hand_progress.goal)
            or ability.consumed
            and (ability.hand_progress.repeat or ability.progress_completions == 0)
            or ability.progress_completions > len(ability.progress_keys)
            or ability.progress_value > sum(ability.progress_units)
        ):
            raise ValueError('Invalid hand progress state')
    elif (
        ability.hand_progress is not None
        or ability.progress_value
        or ability.progress_completions
        or ability.progress_keys
        or ability.progress_units
    ):
        raise ValueError('Only hand progress abilities carry progress state')
    if ability.kind == 'defining_hand_source':
        validate_defining_hand_spec(ability.hand_progress)
        if type(ability.defining_card_id) is not str:
            raise ValueError('Defining source requires its original card identity')
        _name(ability.defining_card_id, 'defining source card')
        if (
            ability.origin != 'printed'
            or ability.source_id is None
            or ability.expires_turn is not None
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
            or ability.consumed
            or ability.progress_value
            or ability.progress_completions != len(ability.progress_keys)
            or any(not k.startswith('event:') for k in ability.progress_keys)
        ):
            raise ValueError('Invalid native defining source binding')
    elif ability.defining_card_id is not None:
        raise ValueError('Only a native defining source carries an original card identity')


def _limited_and_activated(ability):
    if ability.kind == 'limited_trigger':
        if type(ability.limited_trigger) is not LimitedTriggerSpec:
            raise ValueError('Limited trigger ability requires a specification')
        ability.limited_trigger.__post_init__()
        _int(ability.uses_remaining, 'remaining trigger uses', 0)
        if ability.limited_trigger.reset in ('turn', 'cycle_turn'):
            _int(ability.trigger_turn, 'finite trigger actual turn', 1)
        elif ability.trigger_turn is not None:
            raise ValueError('Instance-global triggers cannot carry a turn budget')
        if ability.uses_remaining > ability.limited_trigger.uses or ability.consumed != (ability.uses_remaining == 0):
            raise ValueError('Invalid limited trigger consumption')
        if ability.limited_trigger.reset == 'cycle_turn' and ability.uses_remaining == 0:
            raise ValueError('A completed cyclic trigger must retain its next full threshold')
    elif ability.limited_trigger is not None:
        raise ValueError('Only limited triggers carry LimitedTriggerSpec')
    if ability.kind != 'limited_trigger' and ability.trigger_turn is not None:
        raise ValueError('Only finite triggers carry a trigger turn')
    if ability.kind == 'counter_policy':
        if type(ability.counter_policy) is not CounterPolicySpec:
            raise ValueError('Counter ability requires CounterPolicySpec')
        ability.counter_policy.__post_init__()
        _int(ability.uses_remaining, 'remaining counter uses', 0)
        if ability.uses_remaining > ability.counter_policy.uses or ability.consumed != (ability.uses_remaining == 0):
            raise ValueError('Invalid counter policy consumption')
        if ability.origin != 'granted' or not ability.remove_on_silence:
            raise ValueError('Counter policies must be removable grants')
    elif ability.counter_policy is not None:
        raise ValueError('Only counter abilities carry CounterPolicySpec')
    if ability.kind not in ('counter_policy', 'limited_trigger') and ability.uses_remaining is not None:
        raise ValueError('Only finite trigger/counter abilities carry usage state')
    if ability.kind == 'activated':
        _require_spec(ability.activation, ActivatedAbilitySpec, 'Activated ability requires an activation spec')
    elif ability.activation is not None:
        raise ValueError('Only activated abilities may carry an activation spec')
    if ability.kind == 'health_rule':
        if not isinstance(ability.health_rule, HealthRule):
            raise ValueError('Health rule ability requires HealthRule')
        ability.health_rule.__post_init__()
    elif ability.health_rule is not None:
        raise ValueError('Only health_rule abilities may specify health_rule')
    if ability.health_rule_expiry is not None:
        if (
            type(ability.health_rule_expiry) is not OwnerTurnExpiry
            or ability.kind != 'health_rule'
            or ability.expires_turn is not None
        ):
            raise ValueError('Owner health expiry requires one independent health-rule clock')
        ability.health_rule_expiry.__post_init__()
        if ability.health_rule_expiry.boundary != 'turn_started':
            raise ValueError('Health rule expiry requires an actual owner start')
    if ability.attack_policy_expiry is not None:
        if (
            type(ability.attack_policy_expiry) is not OwnerTurnExpiry
            or ability.kind != 'attack_policy'
            or ability.origin != 'granted'
            or ability.source_id is None
            or ability.expires_turn is not None
            or ability.attack_source_binding is not None
            or ability.attack_policy != AttackPolicySpec('cannot_attack')
        ):
            raise ValueError('Timed sleep requires one independent granted attack restriction')
        ability.attack_policy_expiry.__post_init__()
        if ability.attack_policy_expiry.boundary != 'turn_ended':
            raise ValueError('Timed sleep requires an owner end')
    if ability.kind == 'cost_aura':
        if type(ability.cost_aura) is not CostAuraSpec:
            raise ValueError('Cost aura requires CostAuraSpec')
        ability.cost_aura.__post_init__()
        if (
            ability.cost_aura.relation == 'all_cards_minimum'
            or ability.cost_aura.tribes_any
            or ability.cost_aura.first_per_turn
            or ability.cost_aura.every_nth_per_turn is not None
            or ability.cost_aura.hand_adjacent
        ) and (
            ability.origin != 'printed'
            or ability.source_id is None
            or ability.consumed
            or ability.expires_turn is not None
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Native filtered cost auras require removable unconsumed printed provenance')
    elif ability.cost_aura is not None:
        raise ValueError('Only cost auras may specify cost_aura')


def _common_fields(ability):
    if not isinstance(ability.origin, str) or ability.origin not in {'printed', 'granted'}:
        raise ValueError('ability origin must be printed or granted')
    _int(ability.attack, 'ability attack')
    _int(ability.health, 'ability health', 0)
    _int(ability.spell_damage, 'ability spell_damage', 0)
    if ability.kind == 'spell_damage':
        if ability.spell_damage < 1:
            raise ValueError('spell damage ability requires a positive amount')
    elif ability.spell_damage != 0:
        raise ValueError('only spell damage abilities may specify spell_damage')
    _bool(ability.include_self, 'ability include_self')
    _bool(ability.consumed, 'ability consumed')
    _bool(ability.remove_on_silence, 'ability remove_on_silence')
    if ability.kind == 'keyword':
        if not isinstance(ability.keyword, Keyword):
            raise ValueError('keyword ability requires a Keyword value')
        if ability.keyword in (Keyword.DEATHRATTLE_SUPPRESSOR, Keyword.HERO_POWER_SUPPRESSOR) and (
            ability.origin != 'printed'
            or ability.expires_turn is not None
            or ability.timed_keyword is not None
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Global prohibition requires its removable native declaration')
        if ability.keyword in (Keyword.SPELLBURST, Keyword.FRENZY, Keyword.CORRUPT, Keyword.INFUSE):
            raise ValueError('Finite trigger keywords require a limited trigger instance')
    elif ability.keyword is not None:
        raise ValueError('only keyword abilities may specify keyword')
    if ability.kind in {
        'trigger',
        'deathrattle',
        'battlecry',
        'combo',
        'on_play',
        'on_use',
        'on_launch',
        'on_awaken',
        'dormant_trigger',
        'on_discard',
        'on_destroyed',
        'after_play',
        'school_freeze',
    }:
        _name(ability.behavior_id, 'ability behavior_id')
    elif ability.behavior_id is not None:
        raise ValueError('this ability kind cannot specify behavior_id')
    if ability.kind in {'trigger', 'dormant_trigger'}:
        _name(ability.event, 'ability event')
    elif ability.event is not None:
        raise ValueError('only trigger abilities may specify event')
    _bool(ability.adjacent_only, 'adjacent_only')
    if ability.adjacent_only and ability.include_self:
        raise ValueError('Adjacent auras cannot include their source')
    if ability.kind != 'aura' and (
        ability.attack != 0 or ability.health != 0 or ability.include_self or ability.adjacent_only
    ):
        raise ValueError('only aura abilities may specify attack, health or include_self')
    if ability.kind == 'aura':
        ability.aura_spec.__post_init__()
        if type(ability.aura_target) is BoardPresenceReference and (
            ability.origin != 'granted' or ability.source_id is None or ability.expires_turn is not None
            or ability.magnetic_id is not None or ability.consumed or not ability.remove_on_silence
        ):
            raise ValueError('Targeted aura requires a removable grant on a physical source')
        if (ability.aura_condition != 'always' or ability.aura_tribes_any or ability.aura_card_ids) and (
            ability.origin != 'printed'
            or ability.source_id is None
            or ability.consumed
            or ability.expires_turn is not None
            or not ability.remove_on_silence
            or ability.magnetic_id is not None
        ):
            raise ValueError('Conditional weapon auras require removable unconsumed printed provenance')
    elif (
        type(ability.aura_tribes_any) is not tuple
        or ability.aura_tribes_any
        or type(ability.aura_card_ids) is not tuple
        or ability.aura_card_ids
        or type(ability.aura_target) is not str
        or ability.aura_target != 'friendly_minions'
        or type(ability.aura_condition) is not str
        or ability.aura_condition != 'always'
    ):
        raise ValueError('Only aura abilities carry aura target or condition')
