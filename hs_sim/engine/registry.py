"""Explicit card/behavior registry with a versioned replay identity."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from types import MappingProxyType
from typing import Callable, Mapping, Sequence, TypeAlias

from .effects import Effect
from .secret_conditions import SecretHandSpace
from .model import HeroPowerRecord, BattlecryRecord, ComboRecord, DeathrattleCapture, HeroPowerPayloadCapture, EndTurnCapture, KindredActivation, KindredProfile
from .model import SummonProducerProfile
from .model import EndTurnActivationProfile, EndTurnCandidateProfile, RepeatWitnessProfile, CostQueryProfile
from .model import ActionWindow, PlayRecord, AbilityInstance, LimitedTriggerSpec, HandProgressSpec, SpellCastRecord, DrawRecord
from .pools import GenerationContext, PoolCard, PoolDefinition
from .model import (_name, PlayerEffect, PlayerEffectSpec, AuraSpec, CardDefinition, CardType, ChoiceResult,
                    CostSpec, DeathRecord, Entity, Event, GameState, Zone)


class UnsupportedDefinitionError(ValueError):
    """A requested card or behavior has not been implemented in this ruleset."""


@dataclass(frozen=True)
class RuleContext:
    """A behavior's view of state; the engine supplies a detached state snapshot."""

    state: GameState
    source_id: int
    player_id: int
    target_id: int | None = None
    event: Event | None = None
    death: DeathRecord | None = None
    choice: ChoiceResult | None = None
    player_effect: PlayerEffect | None = None
    window: ActionWindow | None = None
    play: PlayRecord | None = None
    trigger: AbilityInstance | None = None
    cast: 'SpellCastRecord | None' = None
    draw: DrawRecord | None = None
    rewind_attempt: int = 0
    power: 'HeroPowerRecord | None' = None
    battlecry: BattlecryRecord | None = None
    combo: ComboRecord | None = None
    deathrattle: DeathrattleCapture | None = None
    power_payload: HeroPowerPayloadCapture | None = None
    end_turn: EndTurnCapture | None = None
    physical: object | None = None
    discard: object | None = None
    kindred: KindredActivation | None = None
    draw_group: object | None = None
    deathrattle_followup: object | None = None
    paid_battlecry_followup: object | None = None

    @property
    def destruction(self):
        from .zones import destruction_result
        return destruction_result(self.event)

    @property
    def hero_lethal(self):
        from .hero_lethal_windows import context_reference
        return context_reference(self)

    @property
    def resource_result(self):
        from .resource_operations import resource_result
        return resource_result(self.event)

    @property
    def armor_result(self):
        from .resources import armor_loss_result
        return armor_loss_result(self.event)

    @property
    def mana_result(self):
        from .resources import mana_consumption_result
        return mana_consumption_result(self.event)

    @property
    def health_result(self):
        from .health_outcomes import health_result
        return health_result(self.event)

    @property
    def spell_conditions(self):
        """Shared conditions without representing an effect cast as a hand play."""
        return self.physical if self.physical is not None else self.cast if self.cast is not None else self.play

    @property
    def generated_activation(self):
        """Trusted body acceptance, independent of physical paid-hand history."""
        return None if self.physical is None else self.physical.activation

    @property
    def source(self) -> Entity:
        if self.paid_battlecry_followup is not None:
            from .assemble_corpse_prefixes import AssemblePaidBattlecryContinuation
            if type(self.paid_battlecry_followup)is not AssemblePaidBattlecryContinuation:
                raise ValueError('Unknown paid Battlecry continuation material')
            self.paid_battlecry_followup.__post_init__()
            return self.paid_battlecry_followup.accepted.source
        if self.deathrattle_followup is not None:
            from .assemble_death_programs import AssembleDeathContinuation
            if type(self.deathrattle_followup) is not AssembleDeathContinuation:
                raise ValueError('Unknown Deathrattle continuation material')
            self.deathrattle_followup.__post_init__()
            return self.deathrattle_followup.accepted.source
        return self.state.entities[self.source_id]


@dataclass(frozen=True)
class PlayerRuleContext:
    """Detached player DTOs for legality, with no internal IDs or full GameState.

    Hand backs contain slot/controller information, but no hidden attributes.
    Trusted callbacks must remain pure and must not capture an external Game.
    """
    player_id: int
    observation: dict
    source: dict
    target: dict | None = None


Behavior: TypeAlias = Callable[[RuleContext], Sequence[Effect]]
TargetRule: TypeAlias = Callable[[RuleContext], bool]
SecretCondition: TypeAlias = Callable[[RuleContext], bool | SecretHandSpace]


def _any_character(context: RuleContext) -> bool:
    entity = context.state.entities.get(context.target_id)
    return entity is not None and entity.active and entity.is_character and entity.zone in (Zone.HERO, Zone.BOARD) and entity.health > 0


def _triggerable_deathrattle(context: RuleContext) -> bool:
    from .deathrattles import triggerable_deathrattles
    entity = context.state.entities.get(context.target_id)
    return (entity is not None and entity.zone == Zone.BOARD and entity.kind == CardType.MINION
        and entity.active and not entity.doomed and entity.health > 0
        and bool(triggerable_deathrattles(context.state, entity)))


class Registry:
    """Definitions are immutable once a match has frozen this registry.

    Fingerprints include normalized definitions and behavior identifiers, NOT
    Python callback implementation code.  Change version whenever callback
    semantics change; otherwise old replay compatibility cannot be guaranteed.
    """

    def __init__(self, version: str) -> None:
        _name(version, "version")
        self._version = version
        self._cards: dict[str, CardDefinition] = {}
        self._shatter_families: dict[str, CardDefinition] = {}
        self._hand_mirror_ids = frozenset()
        self._spell_mirror_ids = frozenset()
        self._defining_hand_copy_ids = frozenset()
        self._assemble_templates = {}
        self._assemble_local_restrictions = {}
        self._assemble_inner_conditions = set()
        self._assemble_reaction_continuations = {}
        self._assemble_reaction_sources = {}
        self._assemble_colossal_sources = {}
        self._assemble_on_play_sources = {}
        self._assemble_on_play_death_sources = {}
        self._assemble_static_material_sources = {}
        self._assemble_native_end_conditions = {}
        self._assemble_fixed_battlecry_sources = {}
        self._assemble_draw_group_sources = {}
        self._assemble_deferred_death_sources = {}
        self._assemble_corpse_gain_sources = {}
        self._assemble_paid_battlecry_sources = {}
        self._assemble_health_prefix_sources = {}
        self._assemble_conditional_death_sources = {}
        self._assemble_hand_progress_sources = {}
        self._assemble_reveal_sources = {}
        self._assemble_projections = {}
        self._assembled_power_profiles = {}
        self._crafted_minion_blueprints = {}
        self._crafted_minion_parts = set()
        self._composed_spell_profiles = {}
        self._composed_location_profiles = {}
        self._suspicious_discovery_profiles = {}
        self._sham_trial_profiles = {}
        self._standard_pack_profiles = {}
        self._turn_clock_profiles = {}
        self._vanished_card_profiles = {}
        self._second_player_cards = set()
        self._coin_replacement_profiles = {}
        self._prison_profiles = {}
        self._random_target_cards = set()
        self._coin_replacement_programs = {}
        self._player_effects: dict[str, PlayerEffectSpec] = {}
        self._minion_base_stats_profiles = {}
        self._passive_hero_power_profiles = {}
        self._native_secret_repeat_profiles = {}
        self._kindred_profiles: dict[str, KindredProfile] = {}
        self._spell_target_profiles = {}
        self._turn_draw_profiles = {}
        self._turn_draw_replacement_profiles = {}
        self._spell_mana_freeze_profiles = {}
        self._school_freeze_profiles = {}
        self._trigger_value_profiles = {}
        self._minion_ability_power_profiles = {}
        self._colossal_crew_profiles = {}
        self._native_producer_quantity_profiles = {}
        self._temporary_hero_power_profiles = {}
        self._hero_power_discovery_profiles = {}
        self._hero_power_value_profiles = {}
        self._hero_power_target_profiles = {}
        self._discovery_trigger_profiles = {}
        self._hand_parity_profiles = {}
        self._historical_deathrattle_spells = set()
        self._consumption_profiles = {}
        self._spell_value_profiles = {}
        self._source_attack_spell_profiles = {}
        self._spell_source_cost_profiles = {}
        self._spell_source_cost_observers = {}
        self._dormant_spell_mana_profiles = {}
        self._armor_gain_bonus_profiles = {}
        self._discovery_guess_profiles = {}
        self._spell_target_group_profiles = {}
        self._hand_cost_rank_profiles = {}
        self._summon_entry_stats_profiles = {}
        self._next_spell_body_profiles = {}
        self._carved_spell_profiles = {}
        self._live_hand_spell_profiles = {}
        self._native_stat_gain_profiles = {}
        self._remaining_mana_numbers_profiles = {}
        self._infused_battlecry_profiles = {}
        self._cost_polarity_profiles = {}
        self._recruit_expansion_profiles = {}
        self._attack_substitution_profiles = {}
        self._generation_scopes = {}
        self._lifesteal_recipient_profiles = {}
        self._ability_family_profiles = {}
        self._rotating_discovery_class_profiles = {}
        self._held_battlecry_forms_profiles = {}
        self._stored_launch_form_profiles = {}
        self._named_minion_boon_profiles = {}
        self._named_minion_boon_programs = {}
        self._adjoining_spell_profiles = {}
        self._colossal_reserve_profiles = {}
        self._hero_health_target_profiles = {}
        self._kindred_target_profiles = {}
        self._corpse_summon_profiles = {}
        self._corpse_gain_profiles = {}
        self._summon_attack_profiles = {}
        self._secret_expiry_profiles = {}
        self._outcast_summon_profiles = {}
        self._summon_producer_profiles: dict[str, SummonProducerProfile] = {}
        self._end_turn_profiles: dict[str, EndTurnActivationProfile] = {
            'end_turn.effect': EndTurnActivationProfile('end_turn.effect'),
            'end_turn.phase': EndTurnActivationProfile('end_turn.phase', kind='phase', cause_events=('turn_started',)),
        }
        self._end_turn_candidate_profiles: dict[str, EndTurnCandidateProfile] = {
            'end_turn.candidates': EndTurnCandidateProfile('end_turn.candidates'),
        }
        self._repeat_witness_profiles: dict[str, RepeatWitnessProfile] = {
            'repeat.witness.controlled': RepeatWitnessProfile('repeat.witness.controlled'),
            'repeat.witness.active_live': RepeatWitnessProfile(
                'repeat.witness.active_live', include_dormant=False,
                include_starship_building=False, include_doomed=False,
                require_positive_health=True),
        }
        self._cost_query_profiles: dict[str, CostQueryProfile] = {
            'repeat.cost.accepted_hand': CostQueryProfile('repeat.cost.accepted_hand'),
        }
        self._body_target_profiles = {}
        self._body_target_bindings = {}
        self._body_root_target_bindings = {}
        self._indirect_battlecry_bindings = {}
        self._historical_battlecry_bindings = {}
        self._generated_whole_target_bindings = {}
        self._pool_cards: dict[str, PoolCard] = {}
        self._pools: dict[tuple[str, str, str], PoolDefinition] = {}
        self._generation_families: dict[str, tuple[str, ...]] = {}
        self._generation_family_members: dict[str, str] = {}
        self._excavation_profiles = {}
        self._imbue_profiles = {}
        self._invoke_profile = None
        self._mana_rank_families = {}
        self._mana_rank_forms = {}
        self._unidentified_families = {}
        self._unidentified_bases = {}
        self._unidentified_members = set()
        self._board_card_families = {}
        self._board_card_members = {}
        self._tourists = {}
        self._sideboards = {}
        self._hand_combinations = {}
        self._deck_size_rules = {}
        self._fabled = {}
        self._fabled_generation_exclusions = set()
        self._modular_profiles = {}
        self._modular_modules = {}
        self._modular_faces = {}
        self._jade_families = {}
        self._cthun_profile = None
        self._minion_family_profiles = {}
        from .choose_one import DISPATCH, dispatch
        self._behaviors: dict[str, Behavior] = {DISPATCH: lambda c: dispatch(self, c)}
        from .dark_gifts import LIVING_NIGHTMARE_BEHAVIOR, living_nightmare
        self._behaviors[LIVING_NIGHTMARE_BEHAVIOR] = living_nightmare
        self._secret_conditions: dict[str, SecretCondition] = {}
        self._trigger_conditions: dict[str, TargetRule] = {'always': lambda c: True}
        self._target_rules: dict[str, TargetRule] = {"any_character": _any_character, "any_entity": lambda ctx: ctx.target_id in ctx.state.entities,
            "triggerable_deathrattle": _triggerable_deathrattle}
        self._use_rules: dict[str, TargetRule] = {"always": lambda ctx: True}
        # Only these engine-owned predicates may inspect the legacy context
        # during player validation; their inputs are audited in player_api.
        self._target_visibility = {name: 'builtin' for name in self._target_rules}
        self._target_predicates = {}
        self._source_target_conditions = {}
        self._player_target_rules = {}
        self._use_visibility = {name: 'builtin' for name in self._use_rules}
        self._frozen = False
        self._identity_guard = None
        self._fingerprint_cache = None

    @property
    def version(self) -> str:
        return self._version

    @property
    def cards(self) -> Mapping[str, CardDefinition]:
        if self._assemble_templates or self._assemble_projections or self._assembled_power_profiles or self._crafted_minion_blueprints or self._composed_spell_profiles or self._composed_location_profiles or self._sham_trial_profiles:
            from .assemble_faces import AssembleCardCatalog
            return AssembleCardCatalog(self)
        return MappingProxyType(self._cards)

    @property
    def assemble_templates(self):
        return MappingProxyType(self._assemble_templates)

    @property
    def assemble_local_restrictions(self):
        return MappingProxyType(self._assemble_local_restrictions)

    def register_assemble_local_restriction(self, profile):
        from .assemble_restrictions import validate_restriction
        self._require_mutable()
        validate_restriction(self, profile)
        if profile.card_id in self._assemble_local_restrictions:
            raise ValueError('Duplicate local assembly restriction')
        self._assemble_local_restrictions[profile.card_id] = profile

    @property
    def assemble_reaction_sources(self):
        return MappingProxyType(self._assemble_reaction_sources)

    def register_assemble_reaction_source(self, profile):
        from .assemble_reactions import validate_source
        self._require_mutable()
        validate_source(self, profile)
        if profile.card_id in self._assemble_reaction_sources:
            raise ValueError('Duplicate assembly reaction source')
        self._assemble_reaction_sources[profile.card_id] = profile

    @property
    def assemble_colossal_sources(self):
        return MappingProxyType(self._assemble_colossal_sources)

    @property
    def assemble_on_play_sources(self):
        return MappingProxyType(self._assemble_on_play_sources)

    @property
    def assemble_static_material_sources(self):
        return MappingProxyType(self._assemble_static_material_sources)

    @property
    def assemble_native_end_conditions(self):
        return MappingProxyType(self._assemble_native_end_conditions)

    @property
    def assemble_fixed_battlecry_sources(self):
        return MappingProxyType(self._assemble_fixed_battlecry_sources)

    def register_assemble_fixed_battlecry_source(self, source):
        from .assemble_fixed_battlecry import validate_source
        self._require_mutable()
        validate_source(self, source)
        if source.card_id in self._assemble_fixed_battlecry_sources:
            raise ValueError('Duplicate assembly fixed Battlecry source')
        self._assemble_fixed_battlecry_sources[source.card_id] = source

    @property
    def assemble_draw_group_sources(self):
        return MappingProxyType(self._assemble_draw_group_sources)

    def register_assemble_draw_group_source(self, source):
        from .assemble_draw_groups import validate_source
        self._require_mutable()
        validate_source(self, source)
        if (source.card_id in self._assemble_draw_group_sources or any(
                p.original_battlecry_id == source.original_battlecry_id
                for p in self._assemble_draw_group_sources.values())):
            raise ValueError('Duplicate original draw-group assembly source')
        self._assemble_draw_group_sources[source.card_id] = source

    @property
    def assemble_deferred_death_sources(self):
        return MappingProxyType(self._assemble_deferred_death_sources)

    def register_assemble_deferred_death_source(self, source):
        from .assemble_death_programs import validate_source
        self._require_mutable();validate_source(self,source)
        if source.card_id in self._assemble_deferred_death_sources or any(
                p.original_deathrattle_id==source.original_deathrattle_id
                for p in (*self._assemble_deferred_death_sources.values(),*self._assemble_conditional_death_sources.values())):
            raise ValueError('Duplicate original deferred Deathrattle source')
        self._assemble_deferred_death_sources[source.card_id]=source

    @property
    def assemble_conditional_death_sources(self):return MappingProxyType(self._assemble_conditional_death_sources)

    def register_assemble_conditional_death_source(self,source):
        from .assemble_death_programs import validate_conditional_source
        self._require_mutable();validate_conditional_source(self,source)
        if source.card_id in self._assemble_conditional_death_sources or source.card_id in self._assemble_deferred_death_sources or any(
                p.original_deathrattle_id==source.original_deathrattle_id
                for p in (*self._assemble_deferred_death_sources.values(),*self._assemble_conditional_death_sources.values())):
            raise ValueError('Duplicate original conditional Deathrattle source')
        self._assemble_conditional_death_sources[source.card_id]=source

    @property
    def assemble_hand_progress_sources(self):return MappingProxyType(self._assemble_hand_progress_sources)

    def register_assemble_hand_progress_source(self,source):
        from .assemble_hand_progress import validate_source
        self._require_mutable();validate_source(self,source)
        if source.card_id in self._assemble_hand_progress_sources or any(
                p.condition_id==source.condition_id for p in self._assemble_hand_progress_sources.values()):
            raise ValueError('Duplicate original held progress source')
        self._assemble_hand_progress_sources[source.card_id]=source

    @property
    def assemble_reveal_sources(self):return MappingProxyType(self._assemble_reveal_sources)

    def register_assemble_reveal_source(self,source):
        from .assemble_reveals import validate_source
        self._require_mutable();validate_source(self,source)
        if source.card_id in self._assemble_reveal_sources or any(
                p.original_battlecry_id==source.original_battlecry_id for p in self._assemble_reveal_sources.values()):
            raise ValueError('Duplicate original reveal prefix')
        self._assemble_reveal_sources[source.card_id]=source

    @property
    def assemble_corpse_gain_sources(self):return MappingProxyType(self._assemble_corpse_gain_sources)

    def register_assemble_corpse_gain_source(self,source):
        from .assemble_corpse_prefixes import validate_gain_source
        self._require_mutable();validate_gain_source(self,source)
        if source.card_id in self._assemble_corpse_gain_sources:raise ValueError('Duplicate corpse prefix source')
        self._assemble_corpse_gain_sources[source.card_id]=source

    @property
    def assemble_paid_battlecry_sources(self):return MappingProxyType(self._assemble_paid_battlecry_sources)

    def register_assemble_paid_battlecry_source(self,source):
        from .assemble_corpse_prefixes import validate_paid_source
        self._require_mutable();validate_paid_source(self,source)
        if source.card_id in self._assemble_paid_battlecry_sources or any(
                s.original_battlecry_id==source.original_battlecry_id for s in self._assemble_paid_battlecry_sources.values()):
            raise ValueError('Duplicate native paid Battlecry source')
        self._assemble_paid_battlecry_sources[source.card_id]=source

    @property
    def assemble_health_prefix_sources(self):return MappingProxyType(self._assemble_health_prefix_sources)

    def register_assemble_health_prefix_source(self,source):
        from .assemble_health_prefixes import validate_source
        self._require_mutable();validate_source(self,source)
        if source.card_id in self._assemble_health_prefix_sources or any(
                p.original_battlecry_id==source.original_battlecry_id for p in self._assemble_health_prefix_sources.values()):
            raise ValueError('Duplicate native health prefix source')
        self._assemble_health_prefix_sources[source.card_id]=source

    def register_assemble_native_end_condition(self, source):
        from .assemble_end_conditions import validate_source
        self._require_mutable()
        validate_source(self, source)
        if (source.condition_id in self._assemble_native_end_conditions or
                any(old.card_id == source.card_id for old in self._assemble_native_end_conditions.values())):
            raise ValueError('Duplicate native end condition source')
        self._assemble_native_end_conditions[source.condition_id] = source

    def register_assemble_static_material_source(self, profile):
        from .assemble_static_materials import validate_source
        self._require_mutable()
        validate_source(self, profile)
        if profile.card_id in self._assemble_static_material_sources:
            raise ValueError('Duplicate assembly static material source')
        self._assemble_static_material_sources[profile.card_id] = profile

    @property
    def assemble_on_play_death_sources(self):
        return MappingProxyType(self._assemble_on_play_death_sources)

    def register_assemble_on_play_death_source(self, profile):
        from .assemble_on_play import validate_death_source
        self._require_mutable()
        validate_death_source(self, profile)
        if profile.card_id in self._assemble_on_play_death_sources or profile.card_id in self._assemble_on_play_sources:
            raise ValueError('Duplicate assembly actual play/death source')
        self._assemble_on_play_death_sources[profile.card_id] = profile

    def register_assemble_on_play_source(self, profile):
        from .assemble_on_play import validate_source
        self._require_mutable()
        validate_source(self, profile)
        if profile.card_id in self._assemble_on_play_sources or profile.card_id in self._assemble_on_play_death_sources:
            raise ValueError('Duplicate assembly minion play source')
        self._assemble_on_play_sources[profile.card_id] = profile

    def register_assemble_colossal_source(self, profile):
        from .assemble_colossal import validate_source
        self._require_mutable()
        validate_source(self, profile)
        if profile.card_id in self._assemble_colossal_sources:
            raise ValueError('Duplicate assembly Colossal source')
        self._assemble_colossal_sources[profile.card_id] = profile

    @property
    def assemble_inner_conditions(self):
        return frozenset(self._assemble_inner_conditions)

    def register_assemble_inner_condition(self, condition_id):
        """One reviewed assembly predicate uses the native inner-call window."""
        self._require_mutable()
        self.trigger_condition(condition_id)
        if condition_id in self._assemble_inner_conditions:
            raise ValueError('Duplicate assembled inner-call condition')
        self._assemble_inner_conditions.add(condition_id)

    @property
    def assemble_reaction_continuations(self):
        return MappingProxyType(self._assemble_reaction_continuations)

    def register_assemble_reaction_continuation(self, profile):
        from .assemble_reactions import validate_continuation
        self._require_mutable()
        validate_continuation(self, profile)
        if profile.condition_id in self._assemble_reaction_continuations:
            raise ValueError('Duplicate assembly reaction continuation')
        self._assemble_reaction_continuations[profile.condition_id] = profile

    @property
    def assemble_projections(self):
        return MappingProxyType(self._assemble_projections)

    def register_assemble_projection(self, projection):
        from .assemble_faces import AssembleProjection, validate_projection
        self._require_mutable()
        if type(projection)is not AssembleProjection:
            raise ValueError('Expected AssembleProjection')
        validate_projection(self,projection)
        if projection.card_id in self._assemble_templates or projection.card_id in self._assemble_projections:
            raise ValueError('Duplicate assembly text source')
        self._assemble_projections[projection.card_id]=projection

    @property
    def assembled_power_profiles(self):
        return MappingProxyType(self._assembled_power_profiles)

    def register_assembled_power_profile(self, profile):
        self._require_mutable()
        from .assembled_powers import validate_profile
        validate_profile(self, profile)
        if profile.template_card_id in self._assembled_power_profiles:
            raise ValueError('Duplicate assembled passive power template')
        self._assembled_power_profiles[profile.template_card_id] = profile

    def extend_assembled_power_profile(self, profile):
        self._require_mutable()
        from .assembled_powers import validate_extension
        original = self._assembled_power_profiles.get(profile.template_card_id)
        if original is None:
            raise ValueError('Passive compatibility extension requires its original registered template')
        validate_extension(self, original, profile)
        self._assembled_power_profiles[profile.template_card_id] = profile

    @property
    def crafted_minion_blueprints(self):return MappingProxyType(self._crafted_minion_blueprints)

    @property
    def crafted_minion_parts(self):return frozenset(self._crafted_minion_parts)

    def register_composed_spell_profile(self,profile):
        self._require_mutable()
        from .composed_spells import validate_profile
        validate_profile(self,profile)
        if profile.template_card_id in self._composed_spell_profiles:raise ValueError('Duplicate Potion template profile')
        self._composed_spell_profiles[profile.template_card_id]=profile

    def register_location_recipe_profile(self, profile):
        self._require_mutable()
        from .composed_locations import validate_profile
        validate_profile(self, profile)
        if profile.template_card_id in self._composed_location_profiles:
            raise ValueError('Duplicate native location recipe template')
        self._composed_location_profiles[profile.template_card_id] = profile

    def register_suspicious_discovery_profile(self, profile):
        self._require_mutable()
        from .suspicious_discoveries import validate_profile
        validate_profile(self, profile)
        if profile.source_card_id in self._suspicious_discovery_profiles:
            raise ValueError('Duplicate native suspicious discovery source')
        self._suspicious_discovery_profiles[profile.source_card_id] = profile

    def register_sham_trial_profile(self, profile):
        self._require_mutable()
        from .sham_trials import validate_profile
        validate_profile(self, profile)
        if profile.source_card_id in self._sham_trial_profiles:
            raise ValueError('Duplicate original sham trial source')
        self._sham_trial_profiles[profile.source_card_id] = profile

    def register_vanished_card_profile(self, profile):
        self._require_mutable()
        from .vanished_cards import validate_profile
        validate_profile(self, profile)
        if profile.source_card_id in self._vanished_card_profiles:
            raise ValueError('Duplicate native disappeared-card profile')
        self._vanished_card_profiles[profile.source_card_id] = profile

    def register_turn_clock_profile(self, profile):
        self._require_mutable()
        from .turn_clocks import validate_profile
        validate_profile(self, profile)
        if profile.source_card_id in self._turn_clock_profiles:
            raise ValueError('Duplicate original-deck turn clock')
        self._turn_clock_profiles[profile.source_card_id] = profile

    def register_standard_pack_profile(self, profile):
        self._require_mutable()
        from .card_packs import validate_profile
        validate_profile(self, profile)
        if profile.source_card_id in self._standard_pack_profiles:
            raise ValueError('Duplicate Standard-pack source')
        self._standard_pack_profiles[profile.source_card_id] = profile

    @property
    def second_player_cards(self):return frozenset(self._second_player_cards)

    @property
    def prison_profiles(self): return MappingProxyType(self._prison_profiles)

    @property
    def random_target_cards(self): return frozenset(self._random_target_cards)

    def register_random_target_card(self, card_id):
        self._require_mutable()
        from .native_random_targets import validate_source_card
        validate_source_card(self,card_id)
        if card_id in self._random_target_cards: raise ValueError('Duplicate native random target declaration')
        self._random_target_cards.add(card_id)

    def register_prison_profile(self, profile):
        self._require_mutable()
        from .prison_playback import validate_profile
        validate_profile(self, profile)
        if profile.prison_card_id in self._prison_profiles:
            raise ValueError('Duplicate Prison profile')
        self._prison_profiles[profile.prison_card_id] = profile

    def register_second_player_card(self,card_id):
        self._require_mutable()
        if self.card(card_id).kind!=CardType.MINION or card_id in self._second_player_cards:
            raise ValueError('Original-deck second-player rule requires a distinct actual minion')
        self._second_player_cards.add(card_id)

    @property
    def coin_replacement_programs(self):return MappingProxyType(self._coin_replacement_programs)

    def register_coin_replacement_profile(self,profile):
        self._require_mutable()
        from .coin_replacements import validate_profile
        validate_profile(self,profile)
        if profile.battlecry_card_id in self._coin_replacement_profiles or any(
                c.program_id in self._coin_replacement_programs for c in profile.choices):
            raise ValueError('Duplicate Coin replacement source or selected program')
        self._coin_replacement_profiles[profile.battlecry_card_id]=profile
        for c in profile.choices:self._coin_replacement_programs[c.program_id]=(profile,c)

    def register_crafted_minion_part(self,card_id):
        self._require_mutable();_name(card_id,'reviewed crafted ingredient')
        from .crafted_faces import validate_part_shape
        if card_id not in self._cards:raise UnsupportedDefinitionError('Crafted ingredient needs its original static adapter')
        validate_part_shape(self,self._cards[card_id])
        if card_id in self._crafted_minion_parts:raise ValueError('Duplicate reviewed crafted ingredient')
        self._crafted_minion_parts.add(card_id)

    def register_crafted_minion_blueprint(self,blueprint):
        self._require_mutable()
        from .crafted_faces import validate_blueprint
        validate_blueprint(self,blueprint)
        if blueprint.template_card_id in self._crafted_minion_blueprints:raise ValueError('Duplicate crafted minion blueprint')
        self._crafted_minion_blueprints[blueprint.template_card_id]=blueprint

    def register_assemble_template(self, template):
        from .assemble_faces import AssembleTemplate, validate_template
        self._require_mutable()
        if type(template) is not AssembleTemplate:
            raise ValueError('Expected AssembleTemplate')
        validate_template(self,template)
        if template.card_id in self._assemble_templates or template.card_id in self._assemble_projections:
            raise ValueError('Duplicate assembly template')
        self._assemble_templates[template.card_id] = template

    def extend_assemble_suffix_timings(self, card_id, timings, *, expected_template_sha256):
        """Review more windows for an exact existing body, preserving every other field."""
        from dataclasses import replace
        from .assemble_faces import validate_template, validate_projection
        from .serialization import canonical_hash
        self._require_mutable()
        _name(card_id,'assembly timing source');_name(expected_template_sha256,'original assembly declaration pin')
        original=self._assemble_templates.get(card_id)
        projection=original is None
        if projection:original=self._assemble_projections.get(card_id)
        if original is None or canonical_hash(asdict(original))!=expected_template_sha256:
            raise ValueError('Assembly timing amendment changed its exact original declaration')
        if type(timings)is not tuple or not timings:
            raise ValueError('Assembly timing amendment requires immutable explicit additions')
        updated=replace(original,suffix=replace(original.suffix,
            allowed_timings=(*original.suffix.allowed_timings,*timings)))
        (validate_projection if projection else validate_template)(self,updated)
        (self._assemble_projections if projection else self._assemble_templates)[card_id]=updated

    def set_assemble_suffix_deathrattle_body(self, card_id, behavior_id, *, expected_template_sha256):
        """Add a reviewed death-only body to an exact existing declaration."""
        from dataclasses import replace
        from .assemble_faces import validate_template
        from .serialization import canonical_hash
        self._require_mutable()
        _name(card_id, 'assembly death body source')
        _name(behavior_id, 'assembly death body')
        _name(expected_template_sha256, 'original assembly declaration pin')
        original = self._assemble_templates.get(card_id)
        if original is None or canonical_hash(asdict(original)) != expected_template_sha256:
            raise ValueError('Assembly death body changed its exact original declaration')
        if 'deathrattle' not in original.suffix.allowed_timings or original.suffix.deathrattle_behavior_id is not None:
            raise ValueError('Assembly death body requires one previously unfilled reviewed death window')
        updated = replace(original, suffix=replace(original.suffix, deathrattle_behavior_id=behavior_id))
        validate_template(self, updated)
        self._assemble_templates[card_id] = updated

    @property
    def pool_cards(self) -> Mapping[str, PoolCard]:
        return MappingProxyType(self._pool_cards)

    @property
    def generation_families(self):
        """Reviewed same-card editions, independent of pool weights/copy limits."""
        return MappingProxyType(self._generation_families)

    def register_generation_family(self, card_ids):
        self._require_mutable()
        if type(card_ids) is not tuple or len(card_ids) < 2:
            raise ValueError('Generation family requires an immutable group of editions')
        for card_id in card_ids:
            _name(card_id, 'generation family card')
        if card_ids != tuple(sorted(set(card_ids))):
            raise ValueError('Generation family editions must be unique and sorted')
        if any(cid in self._generation_family_members for cid in card_ids):
            raise ValueError('Duplicate or overlapping generation family')
        self._generation_families[card_ids[0]] = card_ids
        self._generation_family_members.update((cid, card_ids[0]) for cid in card_ids)

    def generation_family(self, card_id):
        _name(card_id, 'generation source card')
        key = self._generation_family_members.get(card_id)
        return (card_id,) if key is None else self._generation_families[key]

    @property
    def player_effects(self) -> Mapping[str, PlayerEffectSpec]:
        return MappingProxyType(self._player_effects)

    @property
    def consumption_profiles(self):
        return MappingProxyType(self._consumption_profiles)

    def register_consumption_profile(self, profile):
        if self._frozen:
            raise ValueError('Registry is frozen')
        from .consumed_cards import validate_profile
        validate_profile(self, profile)
        if profile.card_id in self._consumption_profiles:
            raise ValueError('Duplicate native consumption profile')
        self._consumption_profiles[profile.card_id] = profile

    @property
    def kindred_profiles(self):
        if self._assemble_on_play_sources or self._assemble_on_play_death_sources:
            from .assemble_on_play import KindredCatalog
            return KindredCatalog(self)
        return MappingProxyType(self._kindred_profiles)

    @property
    def spell_target_profiles(self):return MappingProxyType(self._spell_target_profiles)

    @property
    def turn_draw_profiles(self):return MappingProxyType(self._turn_draw_profiles)

    @property
    def turn_draw_replacement_profiles(self):return MappingProxyType(self._turn_draw_replacement_profiles)

    @property
    def spell_mana_freeze_profiles(self):return MappingProxyType(self._spell_mana_freeze_profiles)

    @property
    def school_freeze_profiles(self):return MappingProxyType(self._school_freeze_profiles)

    @property
    def trigger_value_profiles(self):return MappingProxyType(self._trigger_value_profiles)

    @property
    def minion_ability_power_profiles(self):return MappingProxyType(self._minion_ability_power_profiles)

    @property
    def colossal_crew_profiles(self):return MappingProxyType(self._colossal_crew_profiles)

    @property
    def native_producer_quantity_profiles(self):return MappingProxyType(self._native_producer_quantity_profiles)

    @property
    def temporary_hero_power_profiles(self):return MappingProxyType(self._temporary_hero_power_profiles)

    @property
    def hero_power_discovery_profiles(self):return MappingProxyType(self._hero_power_discovery_profiles)

    @property
    def hero_power_value_profiles(self):return MappingProxyType(self._hero_power_value_profiles)

    @property
    def hero_power_target_profiles(self):return MappingProxyType(self._hero_power_target_profiles)

    @property
    def discovery_trigger_profiles(self):return MappingProxyType(self._discovery_trigger_profiles)

    @property
    def hand_parity_profiles(self):return MappingProxyType(self._hand_parity_profiles)

    @property
    def historical_deathrattle_spells(self):
        return frozenset(self._historical_deathrattle_spells)

    def register_historical_deathrattle_spell(self, card_id):
        if self._frozen:
            raise ValueError('Registry is frozen')
        if card_id in self._historical_deathrattle_spells or self.card(card_id).kind != CardType.SPELL:
            raise ValueError('Historical Deathrattle prerequisite requires a unique spell')
        self._historical_deathrattle_spells.add(card_id)

    @property
    def spell_value_profiles(self):return MappingProxyType(self._spell_value_profiles)

    @property
    def source_attack_spell_profiles(self):return MappingProxyType(self._source_attack_spell_profiles)

    @property
    def spell_source_cost_profiles(self):return MappingProxyType(self._spell_source_cost_profiles)

    @property
    def spell_source_cost_observers(self):return MappingProxyType(self._spell_source_cost_observers)

    @property
    def dormant_spell_mana_profiles(self):return MappingProxyType(self._dormant_spell_mana_profiles)

    @property
    def armor_gain_bonus_profiles(self):return MappingProxyType(self._armor_gain_bonus_profiles)

    @property
    def spell_target_group_profiles(self): return MappingProxyType(self._spell_target_group_profiles)

    @property
    def hand_cost_rank_profiles(self):return MappingProxyType(self._hand_cost_rank_profiles)

    @property
    def summon_entry_stats_profiles(self):return MappingProxyType(self._summon_entry_stats_profiles)

    def register_summon_entry_stats_profile(self, profile):
        self._require_mutable()
        from .summon_entry_stats import validate_profile
        validate_profile(self, profile)
        if profile.program_id in self._summon_entry_stats_profiles: raise ValueError('Duplicate summon entry stats program')
        self._summon_entry_stats_profiles[profile.program_id] = profile

    @property
    def next_spell_body_profiles(self):return MappingProxyType(self._next_spell_body_profiles)

    def register_next_spell_body_profile(self, profile):
        self._require_mutable()
        from .next_spell_bodies import validate_profile
        validate_profile(self, profile)
        if profile.program_id in self._next_spell_body_profiles: raise ValueError('Duplicate next spell body program')
        self._next_spell_body_profiles[profile.program_id] = profile

    def register_hand_cost_rank_profile(self, profile):
        self._require_mutable()
        from .hand_cost_rank import validate_profile
        validate_profile(self, profile)
        if profile.card_id in self._hand_cost_rank_profiles: raise ValueError('Duplicate hand-cost rank profile')
        self._hand_cost_rank_profiles[profile.card_id] = profile

    @property
    def carved_spell_profiles(self):return MappingProxyType(self._carved_spell_profiles)

    @property
    def live_hand_spell_profiles(self):return MappingProxyType(self._live_hand_spell_profiles)

    @property
    def native_stat_gain_profiles(self):return MappingProxyType(self._native_stat_gain_profiles)

    @property
    def minion_base_stats_profiles(self):return MappingProxyType(self._minion_base_stats_profiles)

    @property
    def passive_hero_power_profiles(self):return MappingProxyType(self._passive_hero_power_profiles)

    @property
    def native_secret_repeat_profiles(self):return MappingProxyType(self._native_secret_repeat_profiles)

    def register_native_secret_repeat_profile(self,profile):
        self._require_mutable()
        from .secret_repeats import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._native_secret_repeat_profiles:raise ValueError('Duplicate native Secret repeat source')
        self._native_secret_repeat_profiles[profile.card_id]=profile

    def register_passive_hero_power_profile(self,profile):
        self._require_mutable()
        from .passive_hero_powers import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._passive_hero_power_profiles:raise ValueError('Duplicate passive power profile')
        self._passive_hero_power_profiles[profile.card_id]=profile

    def register_minion_base_stats_profile(self,profile):
        self._require_mutable()
        from .minion_base_programs import validate_profile
        validate_profile(self,profile)
        if profile.program_id in self._minion_base_stats_profiles:raise ValueError('Duplicate minion base program')
        self._minion_base_stats_profiles[profile.program_id]=profile

    @property
    def recruit_expansion_profiles(self):return MappingProxyType(self._recruit_expansion_profiles)

    @property
    def generation_scopes(self):return MappingProxyType(self._generation_scopes)

    def register_generation_scope(self,scope):
        self._require_mutable()
        from .generation_scopes import validate_scope
        validate_scope(self,scope)
        if scope.id in self._generation_scopes:raise ValueError('Duplicate generation coverage identity')
        if any((s.pool_key,s.source_card_id,s.current_class,s.query,s.policy)==
                (scope.pool_key,scope.source_card_id,scope.current_class,scope.query,scope.policy)for s in self._generation_scopes.values()):
            raise ValueError('Duplicate original generation scope')
        self._generation_scopes[scope.id]=scope

    @property
    def attack_substitution_profiles(self):return MappingProxyType(self._attack_substitution_profiles)

    def register_attack_substitution_profile(self,profile):
        self._require_mutable()
        from .attack_substitution import validate_profile
        validate_profile(self,profile)
        if profile.id in self._attack_substitution_profiles:raise ValueError('Duplicate native attack substitution policy')
        if any(p.card_id==profile.card_id for p in self._attack_substitution_profiles.values()):raise ValueError('An attacker cannot have two native substitution policies')
        self._attack_substitution_profiles[profile.id]=profile

    def register_recruit_expansion_profile(self,profile):
        self._require_mutable()
        from .recruit_expansions import RecruitExpansionProfile
        if type(profile) is not RecruitExpansionProfile:raise ValueError('Typed printed-expansion recruit inventory required')
        profile.__post_init__()
        if profile.id in self._recruit_expansion_profiles:raise ValueError('Duplicate printed-expansion recruit inventory')
        self._recruit_expansion_profiles[profile.id]=profile

    @property
    def cost_polarity_profiles(self):return MappingProxyType(self._cost_polarity_profiles)

    def register_cost_polarity_profile(self,profile):
        self._require_mutable()
        from .cost_polarities import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._cost_polarity_profiles:raise ValueError('Duplicate native polarity declaration')
        self._cost_polarity_profiles[profile.card_id]=profile

    @property
    def infused_battlecry_profiles(self):return MappingProxyType(self._infused_battlecry_profiles)

    def register_infused_battlecry_profile(self,profile):
        self._require_mutable()
        from .infused_battlecries import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._infused_battlecry_profiles:raise ValueError('Duplicate native Infuse declaration')
        self._infused_battlecry_profiles[profile.card_id]=profile

    @property
    def remaining_mana_numbers_profiles(self):return MappingProxyType(self._remaining_mana_numbers_profiles)

    @property
    def ability_family_profiles(self):return MappingProxyType(self._ability_family_profiles)

    @property
    def lifesteal_recipient_profiles(self):return MappingProxyType(self._lifesteal_recipient_profiles)

    @property
    def rotating_discovery_class_profiles(self):return MappingProxyType(self._rotating_discovery_class_profiles)

    @property
    def held_battlecry_forms_profiles(self):return MappingProxyType(self._held_battlecry_forms_profiles)

    @property
    def stored_launch_form_profiles(self):return MappingProxyType(self._stored_launch_form_profiles)

    @property
    def named_minion_boon_profiles(self):return MappingProxyType(self._named_minion_boon_profiles)

    @property
    def named_minion_boon_programs(self):return MappingProxyType(self._named_minion_boon_programs)

    @property
    def adjoining_spell_profiles(self):return MappingProxyType(self._adjoining_spell_profiles)

    def register_adjoining_spell_profile(self,profile):
        self._require_mutable()
        from .adjoining_spells import validate_profile
        validate_profile(self,profile)
        if any(cid in self._adjoining_spell_profiles for cid in profile.spell_card_ids):
            raise ValueError('Adjoining spell cannot belong to two distinct cohorts')
        for cid in profile.spell_card_ids:self._adjoining_spell_profiles[cid]=profile

    @property
    def colossal_reserve_profiles(self):return MappingProxyType(self._colossal_reserve_profiles)

    def register_colossal_reserve_profile(self,profile):
        self._require_mutable()
        from .colossal_reserves import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._colossal_reserve_profiles:raise ValueError('Duplicate finite Colossal declaration')
        self._colossal_reserve_profiles[profile.card_id]=profile

    @property
    def hero_health_target_profiles(self):return MappingProxyType(self._hero_health_target_profiles)

    @property
    def kindred_target_profiles(self):return MappingProxyType(self._kindred_target_profiles)

    @property
    def corpse_summon_profiles(self):return MappingProxyType(self._corpse_summon_profiles)

    @property
    def corpse_gain_profiles(self):return MappingProxyType(self._corpse_gain_profiles)

    @property
    def secret_expiry_profiles(self):return MappingProxyType(self._secret_expiry_profiles)

    def register_secret_expiry_profile(self,profile):
        self._require_mutable()
        from .secret_expirations import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._secret_expiry_profiles:raise ValueError('Duplicate Secret expiration profile')
        self._secret_expiry_profiles[profile.card_id]=profile

    @property
    def summon_attack_profiles(self):return MappingProxyType(self._summon_attack_profiles)

    @property
    def outcast_summon_profiles(self):return MappingProxyType(self._outcast_summon_profiles)

    def register_outcast_summon_profile(self,profile):
        self._require_mutable()
        from .summon_keyword_groups import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._outcast_summon_profiles:raise ValueError('Duplicate native Outcast summon profile')
        self._outcast_summon_profiles[profile.card_id]=profile

    def register_summon_attack_profile(self,profile):
        self._require_mutable()
        from .summon_attack_groups import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._summon_attack_profiles:raise ValueError('Duplicate native summon attack profile')
        self._summon_attack_profiles[profile.card_id]=profile

    def register_corpse_gain_profile(self, profile):
        self._require_mutable()
        from .corpse_gains import validate_profile
        validate_profile(self, profile)
        if profile.card_id in self._corpse_gain_profiles:
            raise ValueError('Duplicate native corpse gain profile')
        self._corpse_gain_profiles[profile.card_id] = profile

    def register_corpse_summon_profile(self,profile):
        self._require_mutable()
        from .corpse_summon_rewards import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._corpse_summon_profiles:raise ValueError('Duplicate native corpse summon profile')
        self._corpse_summon_profiles[profile.card_id]=profile

    def register_spell_target_profile(self,profile):
        self._require_mutable()
        from .spell_target_conditions import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._spell_target_profiles:raise ValueError('Duplicate native spell target profile')
        self._spell_target_profiles[profile.card_id]=profile

    def register_turn_draw_profile(self,profile):
        self._require_mutable()
        from .turn_start_draws import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._turn_draw_profiles:raise ValueError('Duplicate native turn draw profile')
        self._turn_draw_profiles[profile.card_id]=profile

    def register_turn_draw_replacement_profile(self, profile):
        self._require_mutable()
        from .turn_start_draws import validate_replacement_profile
        validate_replacement_profile(self, profile)
        if profile.spec_id in self._turn_draw_replacement_profiles:
            raise ValueError('Duplicate native turn draw replacement')
        self._turn_draw_replacement_profiles[profile.spec_id] = profile

    def register_spell_mana_freeze_profile(self, profile):
        self._require_mutable()
        from .spell_mana_freeze import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._spell_mana_freeze_profiles:raise ValueError('Duplicate native spell-Mana Freeze profile')
        self._spell_mana_freeze_profiles[profile.card_id]=profile

    def register_school_freeze_profile(self, profile):
        self._require_mutable()
        from .school_freeze import validate_profile
        validate_profile(self,profile)
        if (profile.card_id in self._school_freeze_profiles or
                any(p.behavior_id==profile.behavior_id for p in self._school_freeze_profiles.values())):
            raise ValueError('Duplicate native school Freeze card or original body')
        self._school_freeze_profiles[profile.card_id]=profile

    def register_minion_ability_power_profile(self,profile):
        self._require_mutable()
        from .minion_ability_power import validate_profile
        validate_profile(self,profile)
        if (profile.id in self._minion_ability_power_profiles or any(
                p.card_id==profile.card_id for p in self._minion_ability_power_profiles.values())):
            raise ValueError('Native ability power declarations cannot overlap source cards')
        self._minion_ability_power_profiles[profile.id]=profile

    def register_trigger_value_profile(self, profile):
        self._require_mutable()
        from .native_trigger_values import validate_profile
        validate_profile(self, profile)
        if (profile.id in self._trigger_value_profiles or any(
                set(p.recipient_ids) & set(profile.recipient_ids) for p in self._trigger_value_profiles.values())):
            raise ValueError('Native trigger values require independent nonoverlapping recipients')
        self._trigger_value_profiles[profile.id] = profile

    def register_colossal_crew_profile(self, profile):
        self._require_mutable()
        from .colossal_crew import validate_profile
        validate_profile(self, profile)
        if (profile.id in self._colossal_crew_profiles or any(
                p.root_card_id == profile.root_card_id or p.ship_card_id == profile.ship_card_id
                for p in self._colossal_crew_profiles.values())):
            raise ValueError('Colossal crew requires one independent native producer and Ship')
        self._colossal_crew_profiles[profile.id] = profile

    def register_native_producer_quantity_profile(self,profile):
        self._require_mutable()
        from .native_producer_quantities import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._native_producer_quantity_profiles:
            raise ValueError('Duplicate native producer quantity profile')
        self._native_producer_quantity_profiles[profile.card_id]=profile

    def register_temporary_hero_power_profile(self,profile):
        self._require_mutable()
        from .temporary_hero_powers import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._temporary_hero_power_profiles:raise ValueError('Duplicate temporary power profile')
        occupied={cid for p in self._temporary_hero_power_profiles.values() for cid in p.stages}
        if occupied.intersection(profile.stages):raise ValueError('Temporary power face already belongs to another source')
        self._temporary_hero_power_profiles[profile.card_id]=profile

    def register_hero_power_discovery_profile(self, profile):
        self._require_mutable()
        from .hero_power_discovery import validate_profile
        validate_profile(self, profile)
        if profile.card_id in self._hero_power_discovery_profiles:
            raise ValueError('Duplicate basic skill discovery profile')
        self._hero_power_discovery_profiles[profile.card_id] = profile

    def register_discovery_trigger_profile(self, profile):
        self._require_mutable()
        from .discovery_trigger_sources import validate_profile
        validate_profile(self, profile)
        if profile.behavior_id in self._discovery_trigger_profiles:
            raise ValueError('Duplicate native discovery observer behavior')
        self._discovery_trigger_profiles[profile.behavior_id] = profile

    def register_hero_power_value_profile(self, profile):
        self._require_mutable()
        from .hero_power_values import validate_profile
        validate_profile(self, profile)
        if profile.effect_id in self._hero_power_value_profiles:
            raise ValueError('Duplicate personal skill value profile')
        self._hero_power_value_profiles[profile.effect_id] = profile

    def register_hero_power_target_profile(self, profile):
        self._require_mutable()
        from .hero_power_targets import validate_profile
        validate_profile(self, profile)
        if profile.card_id in self._hero_power_target_profiles:
            raise ValueError('Duplicate native skill target profile')
        self._hero_power_target_profiles[profile.card_id] = profile

    def register_hand_parity_profile(self,profile):
        self._require_mutable()
        from .hand_parity import validate_profile
        validate_profile(self,profile)
        if (profile.card_id in self._hand_parity_profiles or profile.transformed_id in self._hand_parity_profiles or
                any(p.transformed_id==profile.card_id for p in self._hand_parity_profiles.values())):
            raise ValueError('Duplicate or chained native hand parity declaration')
        self._hand_parity_profiles[profile.card_id]=profile

    def register_spell_value_profile(self,profile):
        self._require_mutable()
        from .native_spell_values import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._spell_value_profiles:raise ValueError('Duplicate native spell value profile')
        self._spell_value_profiles[profile.card_id]=profile

    def register_source_attack_spell_profile(self, profile):
        self._require_mutable()
        from .source_attack_spells import validate_profile
        validate_profile(self, profile)
        if profile.card_id in self._source_attack_spell_profiles:
            raise ValueError('Duplicate source Attack spell declaration')
        self._source_attack_spell_profiles[profile.card_id] = profile

    def register_spell_source_cost_profile(self, profile):
        self._require_mutable()
        from .spell_source_costs import SpellSourceCostProfile
        if type(profile) is not SpellSourceCostProfile:
            raise ValueError('Typed ordinary spell source-cost profile required')
        profile.__post_init__()
        if profile.card_id in self._spell_source_cost_profiles:
            raise ValueError('Duplicate ordinary spell source-cost profile')
        self._spell_source_cost_profiles[profile.card_id] = profile

    def register_spell_source_cost_observer(self, profile):
        self._require_mutable()
        from .spell_source_costs import SpellSourceCostObserverProfile
        if type(profile) is not SpellSourceCostObserverProfile:
            raise ValueError('Typed original spell-cost observer required')
        profile.__post_init__()
        if profile.effect_id in self._spell_source_cost_observers:
            raise ValueError('Duplicate original spell-cost observer')
        self._spell_source_cost_observers[profile.effect_id]=profile

    def register_dormant_spell_mana_profile(self, profile):
        self._require_mutable()
        from .dormant_spell_mana import DormantSpellManaProfile
        if type(profile) is not DormantSpellManaProfile:
            raise ValueError('Typed dormant spell-mana declaration required')
        profile.__post_init__()
        if profile.card_id in self._dormant_spell_mana_profiles:
            raise ValueError('Duplicate dormant spell-mana declaration')
        self._dormant_spell_mana_profiles[profile.card_id] = profile

    def register_armor_gain_bonus_profile(self,profile):
        self._require_mutable()
        from .armor_gains import ArmorGainBonusProfile
        if type(profile)is not ArmorGainBonusProfile:raise ValueError('Typed extra armor profile required')
        profile.__post_init__()
        if profile.card_id in self._armor_gain_bonus_profiles:raise ValueError('Duplicate native extra armor source')
        self._armor_gain_bonus_profiles[profile.card_id]=profile

    @property
    def discovery_guess_profiles(self):return MappingProxyType(self._discovery_guess_profiles)

    def register_discovery_guess_profile(self, profile):
        self._require_mutable()
        from .discovery_guesses import DiscoveryGuessProfile
        if type(profile) is not DiscoveryGuessProfile:raise ValueError('Typed native guess profile required')
        profile.__post_init__()
        if profile.card_id in self._discovery_guess_profiles:raise ValueError('Duplicate native guess source')
        self._discovery_guess_profiles[profile.card_id] = profile

    def register_spell_target_group_profile(self, profile):
        self._require_mutable()
        from .spell_target_groups import SpellTargetGroupProfile
        if type(profile) is not SpellTargetGroupProfile:
            raise ValueError('Typed spell target-group profile required')
        profile.__post_init__()
        if profile.card_id in self._spell_target_group_profiles:
            raise ValueError('Duplicate spell target-group profile')
        self._spell_target_group_profiles[profile.card_id] = profile

    def register_carved_spell_profile(self,profile):
        self._require_mutable()
        from .carved_spells import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._carved_spell_profiles:raise ValueError('Duplicate carved spell profile')
        self._carved_spell_profiles[profile.card_id]=profile

    def register_live_hand_spell_profile(self, profile):
        self._require_mutable()
        from .live_hand_spells import validate_profile
        validate_profile(self, profile)
        if profile.card_id in self._live_hand_spell_profiles:raise ValueError('Duplicate live hand spell source')
        self._live_hand_spell_profiles[profile.card_id]=profile

    def register_native_stat_gain_profile(self, profile):
        self._require_mutable()
        from .native_stat_gains import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._native_stat_gain_profiles:raise ValueError('Duplicate native stat-gain source')
        self._native_stat_gain_profiles[profile.card_id]=profile

    def register_rotating_discovery_class_profile(self,profile):
        self._require_mutable()
        from .rotating_discovery_classes import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._rotating_discovery_class_profiles:raise ValueError('Duplicate discovery class declaration')
        self._rotating_discovery_class_profiles[profile.card_id]=profile

    def register_held_battlecry_forms_profile(self,profile):
        self._require_mutable()
        from .held_battlecry_forms import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._held_battlecry_forms_profiles:raise ValueError('Duplicate held Battlecry declaration')
        self._held_battlecry_forms_profiles[profile.card_id]=profile

    def register_stored_launch_form_profile(self,profile):
        self._require_mutable()
        from .stored_launch_forms import validate_profile
        validate_profile(self,profile)
        if (profile.card_id in self._stored_launch_form_profiles or
                any(p.form_card_id == profile.card_id for p in self._stored_launch_form_profiles.values())):
            raise ValueError('Duplicate or chained stored launch declaration')
        self._stored_launch_form_profiles[profile.card_id]=profile

    def register_named_minion_boon_profile(self,profile):
        self._require_mutable()
        from .named_minion_boons import validate_profile
        validate_profile(self,profile)
        if profile.recipient_card_id in self._named_minion_boon_profiles or any(b.program_id in self._named_minion_boon_programs for b in profile.boons):
            raise ValueError('Duplicate named-minion boon declaration')
        self._named_minion_boon_profiles[profile.recipient_card_id]=profile
        for boon in profile.boons:self._named_minion_boon_programs[boon.program_id]=(profile,boon)

    def register_remaining_mana_numbers_profile(self,profile):
        self._require_mutable()
        from .remaining_mana_numbers import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._remaining_mana_numbers_profiles:raise ValueError('Duplicate remaining-mana declaration')
        self._remaining_mana_numbers_profiles[profile.card_id]=profile

    def register_ability_family_profile(self, profile):
        self._require_mutable()
        from .ability_families import validate_profile
        validate_profile(self, profile)
        if profile.id in self._ability_family_profiles:raise ValueError("Duplicate ability family")
        self._ability_family_profiles[profile.id] = profile

    def register_lifesteal_recipient_profile(self,profile):
        self._require_mutable()
        from .lifesteal_recipients import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._lifesteal_recipient_profiles:
            raise ValueError('Duplicate native Lifesteal recipient declaration')
        self._lifesteal_recipient_profiles[profile.card_id]=profile

    def register_hero_health_target_profile(self,profile):
        self._require_mutable()
        from .hero_health_targets import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._hero_health_target_profiles:raise ValueError('Duplicate native hero-health target profile')
        self._hero_health_target_profiles[profile.card_id]=profile

    def register_kindred_profile(self,profile):
        self._require_mutable()
        from .kindred import validate_profile
        validate_profile(self,profile)
        if profile.card_id in self._kindred_profiles:raise ValueError('Duplicate native Kindred profile')
        if profile.mode=='body':
            users=[c.id for c in self._cards.values()if profile.wrapper in(c.on_play,c.battlecry)]
            if users!=[profile.card_id]:raise ValueError('A native Kindred wrapper must identify one reviewed definition')
            from .kindred import request
            self._behaviors[profile.wrapper]=lambda c,card_id=profile.card_id:request(c,card_id)
        self._kindred_profiles[profile.card_id]=profile

    def register_kindred_target_profile(self, profile):
        self._require_mutable()
        from .kindred_targets import validate_profile
        validate_profile(self, profile)
        if profile.card_id in self._kindred_target_profiles:
            raise ValueError('Duplicate native targeted Kindred profile')
        self._kindred_target_profiles[profile.card_id] = profile

    def register_player_effect(self, spec: PlayerEffectSpec) -> None:
        self._require_mutable()
        from .sham_trials import PREFIX as trial_prefix
        if type(spec) is PlayerEffectSpec and spec.id.startswith(trial_prefix):
            raise ValueError('Trial countdowns use immutable native recipe resolution')
        if type(spec) is not PlayerEffectSpec:
            raise ValueError('Expected PlayerEffectSpec')
        spec.__post_init__()
        from .repeat_source_conditions import validate_source_declaration
        for repeat in (*spec.deathrattle_repeats, *spec.end_turn_repeats):
            validate_source_declaration(self, repeat, allow_source=False)
        if spec.id in self._player_effects:
            raise ValueError('Duplicate player effect specification')
        self._player_effects[spec.id] = spec

    def player_effect(self, spec_id: str) -> PlayerEffectSpec:
        _name(spec_id, 'player effect specification')
        from .sham_trials import PREFIX as trial_prefix, resolve_program
        if spec_id.startswith(trial_prefix): return resolve_program(self, spec_id)
        try:
            return self._player_effects[spec_id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported player effect: {spec_id}') from None

    @property
    def summon_producer_profiles(self) -> Mapping[str, SummonProducerProfile]:
        return MappingProxyType(self._summon_producer_profiles)

    def register_summon_producer_profile(self, profile: SummonProducerProfile) -> None:
        self._require_mutable()
        if type(profile) is not SummonProducerProfile:
            raise ValueError('Typed logical summon producer profile required')
        profile.__post_init__()
        if profile.id in self._summon_producer_profiles:
            raise ValueError('Duplicate logical summon producer profile')
        self._summon_producer_profiles[profile.id] = profile

    def summon_producer_profile(self, profile_id: str) -> SummonProducerProfile:
        _name(profile_id, 'logical summon producer profile')
        try:
            return self._summon_producer_profiles[profile_id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported logical summon producer: {profile_id}') from None

    @property
    def end_turn_profiles(self) -> Mapping[str, EndTurnActivationProfile]:
        return MappingProxyType(self._end_turn_profiles)

    def register_end_turn_profile(self, profile: EndTurnActivationProfile) -> None:
        self._require_mutable()
        if type(profile) is not EndTurnActivationProfile:
            raise ValueError('Expected EndTurnActivationProfile')
        profile.__post_init__()
        if profile.id in self._end_turn_profiles:
            raise ValueError('Duplicate end-turn activation profile')
        self._end_turn_profiles[profile.id] = profile

    def end_turn_profile(self, profile_id: str) -> EndTurnActivationProfile:
        _name(profile_id, 'end-turn activation profile')
        try:
            return self._end_turn_profiles[profile_id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported end-turn activation profile: {profile_id}') from None

    @property
    def end_turn_candidate_profiles(self) -> Mapping[str, EndTurnCandidateProfile]:
        return MappingProxyType(self._end_turn_candidate_profiles)

    def register_end_turn_candidate_profile(self, profile: EndTurnCandidateProfile) -> None:
        self._require_mutable()
        if type(profile) is not EndTurnCandidateProfile:
            raise ValueError('Expected EndTurnCandidateProfile')
        profile.__post_init__()
        if profile.id in self._end_turn_candidate_profiles:
            raise ValueError('Duplicate end-turn candidate profile')
        self._end_turn_candidate_profiles[profile.id] = profile

    def end_turn_candidate_profile(self, profile_id: str) -> EndTurnCandidateProfile:
        _name(profile_id, 'end-turn candidate profile')
        try:
            return self._end_turn_candidate_profiles[profile_id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported end-turn candidate profile: {profile_id}') from None

    @property
    def repeat_witness_profiles(self) -> Mapping[str, RepeatWitnessProfile]:
        return MappingProxyType(self._repeat_witness_profiles)

    def register_repeat_witness_profile(self, profile: RepeatWitnessProfile) -> None:
        self._require_mutable()
        if type(profile) is not RepeatWitnessProfile:
            raise ValueError('Expected RepeatWitnessProfile')
        profile.__post_init__()
        if profile.id in self._repeat_witness_profiles:
            raise ValueError('Duplicate repeat witness profile')
        self._repeat_witness_profiles[profile.id] = profile

    def repeat_witness_profile(self, profile_id: str) -> RepeatWitnessProfile:
        _name(profile_id, 'repeat witness profile')
        try:
            return self._repeat_witness_profiles[profile_id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported repeat witness profile: {profile_id}') from None

    @property
    def cost_query_profiles(self) -> Mapping[str, CostQueryProfile]:
        return MappingProxyType(self._cost_query_profiles)

    def register_cost_query_profile(self, profile: CostQueryProfile) -> None:
        self._require_mutable()
        if type(profile) is not CostQueryProfile:
            raise ValueError('Expected CostQueryProfile')
        profile.__post_init__()
        if profile.id in self._cost_query_profiles:
            raise ValueError('Duplicate cost query profile')
        self._cost_query_profiles[profile.id] = profile

    def cost_query_profile(self, profile_id: str) -> CostQueryProfile:
        if type(profile_id) is not str:
            raise ValueError('Cost query profile ID requires a string')
        _name(profile_id, 'cost query profile')
        try:
            return self._cost_query_profiles[profile_id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported cost query profile: {profile_id}') from None

    @property
    def body_target_profiles(self):
        return MappingProxyType(self._body_target_profiles)

    def register_body_target_profile(self, profile) -> None:
        from .body_targets import BodyTargetProfile
        self._require_mutable()
        if type(profile) is not BodyTargetProfile:
            raise ValueError('Expected exact typed BodyTargetProfile')
        profile.__post_init__()
        if profile.id in self._body_target_profiles:
            raise ValueError('Duplicate body target profile')
        self._body_target_profiles[profile.id] = profile

    def body_target_profile(self, profile_id):
        if type(profile_id) is not str:
            raise ValueError('Body target profile ID requires a string')
        _name(profile_id, 'body target profile')
        try:
            return self._body_target_profiles[profile_id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported body target profile: {profile_id}') from None

    @property
    def body_target_bindings(self):
        return MappingProxyType(self._body_target_bindings)

    def register_body_target_binding(self, binding):
        from .body_target_authority import validate_binding
        self._require_mutable()
        validate_binding(self, binding)
        key = (binding.declaration_card_id, binding.family, binding.profile_id)
        if key in self._body_target_bindings:
            raise ValueError('Duplicate body target declaration binding')
        profile = self.body_target_profile(binding.profile_id)
        for other in self._body_target_bindings.values():
            if ((other.declaration_card_id, other.family) == (binding.declaration_card_id, binding.family)
                    and self.body_target_profile(other.profile_id).origin == profile.origin
                    and set(other.origins) & set(binding.origins)):
                raise ValueError('Ambiguous body target profiles for this declaration and physical origin')
        self._body_target_bindings[key] = binding

    def body_target_binding(self, declaration_card_id, family, profile_id):
        from .errors import IllegalAction
        for value in (declaration_card_id, family, profile_id):
            if type(value) is not str:
                raise ValueError('Body target binding key requires exact strings')
            _name(value, 'body target binding key')
        try:
            return self._body_target_bindings[(declaration_card_id, family, profile_id)]
        except KeyError:
            raise IllegalAction('Physical body has no trusted binding for the requested target policy') from None

    @property
    def body_root_target_bindings(self):
        return MappingProxyType(self._body_root_target_bindings)

    def register_body_root_target_binding(self, binding):
        from .body_root_targets import validate_root_binding
        self._require_mutable()
        validate_root_binding(self, binding)
        key = (binding.carrier_card_id, binding.profile_id)
        if key in self._body_root_target_bindings:
            raise ValueError('Duplicate ordinary root/body targeting policy')
        self._body_root_target_bindings[key] = binding

    def body_root_target_binding(self, carrier_card_id, profile_id):
        from .errors import IllegalAction
        for value in (carrier_card_id, profile_id):
            if type(value) is not str:
                raise ValueError('Root target policy key requires exact strings')
            _name(value, 'root target policy key')
        try:
            return self._body_root_target_bindings[(carrier_card_id, profile_id)]
        except KeyError:
            raise IllegalAction('Physical carrier has no trusted ordinary root/body target policy') from None

    @property
    def indirect_battlecry_bindings(self):
        return MappingProxyType(self._indirect_battlecry_bindings)

    def register_indirect_battlecry_binding(self, binding):
        from .indirect_body_targets import validate_binding
        self._require_mutable(); validate_binding(self,binding)
        key = binding.carrier_card_id,binding.profile_id
        if key in self._indirect_battlecry_bindings:
            raise ValueError('Duplicate connected indirect Battlecry binding')
        self._indirect_battlecry_bindings[key] = binding

    def indirect_battlecry_binding(self, carrier_card_id, profile_id):
        from .errors import IllegalAction
        for value in (carrier_card_id,profile_id): _name(value,'indirect Battlecry key')
        try:
            return self._indirect_battlecry_bindings[(carrier_card_id,profile_id)]
        except KeyError:
            raise IllegalAction('Physical carrier has no connected indirect Battlecry policy') from None

    @property
    def generated_whole_target_bindings(self):
        return MappingProxyType(self._generated_whole_target_bindings)

    @property
    def historical_battlecry_bindings(self):
        return MappingProxyType(self._historical_battlecry_bindings)

    def register_historical_battlecry_binding(self, binding):
        from .historical_body_targets import validate_binding
        self._require_mutable(); validate_binding(self,binding)
        key=binding.carrier_card_id,binding.profile_id
        if key in self._historical_battlecry_bindings: raise ValueError('Duplicate historical Battlecry source binding')
        self._historical_battlecry_bindings[key]=binding

    def historical_battlecry_binding(self, carrier_card_id, profile_id):
        from .errors import IllegalAction
        for value in (carrier_card_id,profile_id): _name(value,'historical Battlecry key')
        try: return self._historical_battlecry_bindings[(carrier_card_id,profile_id)]
        except KeyError:
            raise IllegalAction('Carrier has no connected historical Battlecry producer') from None

    def register_generated_whole_target_binding(self, binding):
        from .generated_body_targets import validate_binding
        self._require_mutable(); validate_binding(self,binding)
        key=binding.carrier_card_id,binding.profile_id
        if key in self._generated_whole_target_bindings: raise ValueError('Duplicate generated whole target source')
        self._generated_whole_target_bindings[key]=binding

    def generated_whole_target_binding(self, carrier_card_id, profile_id):
        from .errors import IllegalAction
        for value in (carrier_card_id,profile_id): _name(value,'generated whole target key')
        try: return self._generated_whole_target_bindings[(carrier_card_id,profile_id)]
        except KeyError: raise IllegalAction('Physical carrier has no connected generated target policy') from None

    @property
    def pools(self) -> Mapping[tuple[str, str, str], PoolDefinition]:
        return MappingProxyType(self._pools)

    def register_pool_card(self, card: PoolCard) -> None:
        self._require_mutable()
        if type(card) is not PoolCard:
            raise ValueError('Expected PoolCard')
        card.__post_init__()
        if card.card_id in self._pool_cards:
            raise ValueError('Duplicate pool inventory card')
        self._pool_cards[card.card_id] = card

    def register_pool(self, pool: PoolDefinition) -> None:
        self._require_mutable()
        if type(pool) is not PoolDefinition:
            raise ValueError('Expected PoolDefinition')
        pool.__post_init__()
        if pool.key in self._pools:
            raise ValueError('Duplicate generation pool for target/mode')
        self._pools[pool.key] = pool

    def pool_card(self, card_id: str) -> PoolCard:
        try:
            return self._pool_cards[card_id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Missing generation metadata: {card_id}') from None

    @property
    def excavation_profiles(self):
        return MappingProxyType(self._excavation_profiles)

    def register_excavation_profile(self, profile):
        from .excavate import ExcavationProfile
        self._require_mutable()
        if type(profile) is not ExcavationProfile: raise ValueError('Expected ExcavationProfile')
        profile.__post_init__()
        if profile.key in self._excavation_profiles: raise ValueError('Duplicate Excavation profile')
        self._excavation_profiles[profile.key] = profile

    def excavation_profile(self, profile_id, context):
        try: return self._excavation_profiles[(profile_id,context.target_id,context.mode)]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported Excavation profile: {profile_id}/{context.target_id}/{context.mode}') from None

    @property
    def imbue_profiles(self):
        return MappingProxyType(self._imbue_profiles)

    def register_imbue_profile(self, profile):
        from .imbue import ImbueProfile
        self._require_mutable()
        if type(profile) is not ImbueProfile:
            raise ValueError('Expected ImbueProfile')
        profile.__post_init__()
        if profile.id in self._imbue_profiles:
            raise ValueError('Duplicate Imbue profile')
        self._imbue_profiles[profile.id] = profile

    @property
    def invoke_profile(self):
        return self._invoke_profile

    def register_invoke_profile(self, profile):
        from .invoke import InvokeProfile
        self._require_mutable()
        if type(profile) is not InvokeProfile:
            raise ValueError('Expected InvokeProfile')
        profile.__post_init__()
        if self._invoke_profile is not None:
            raise ValueError('Invoke profile is already registered')
        self._invoke_profile = profile

    @property
    def jade_families(self):
        return MappingProxyType(self._jade_families)

    @property
    def mana_rank_families(self):
        return MappingProxyType(self._mana_rank_families)

    def mana_rank_family(self, card_id):
        return self._mana_rank_forms.get(card_id)

    def register_mana_rank_family(self, family):
        from .mana_ranks import ManaRankFamily
        self._require_mutable()
        if type(family) is not ManaRankFamily:
            raise ValueError('Expected ManaRankFamily')
        family.__post_init__()
        if family.id in self._mana_rank_families or any(cid in self._mana_rank_forms for cid in family.forms):
            raise ValueError('Duplicate mana rank family or shared form')
        self._mana_rank_families[family.id] = family
        self._mana_rank_forms.update({cid: family for cid in family.forms})

    @property
    def unidentified_families(self):
        return MappingProxyType(self._unidentified_families)

    def unidentified_family(self, card_id):
        """Only an unidentified base can acquire a bonus; results never reroll."""
        return self._unidentified_bases.get(card_id)

    def register_unidentified_family(self, family):
        from .unidentified import UnidentifiedFamily
        self._require_mutable()
        if type(family) is not UnidentifiedFamily:
            raise ValueError('Expected UnidentifiedFamily')
        family.__post_init__()
        members = (family.base, *family.forms)
        if family.id in self._unidentified_families or any(cid in self._unidentified_members for cid in members):
            raise ValueError('Duplicate unidentified family or shared form')
        self._unidentified_families[family.id] = family
        self._unidentified_bases[family.base] = family
        self._unidentified_members.update(members)

    @property
    def cthun_profile(self):
        return self._cthun_profile

    @property
    def tourists(self):
        return MappingProxyType(self._tourists)

    def register_tourist(self, spec):
        from .tourists import TouristSpec
        self._require_mutable()
        if type(spec) is not TouristSpec:
            raise ValueError('Expected exact TouristSpec')
        spec.__post_init__()
        if spec.card_id in self._tourists:
            raise ValueError('Duplicate Tourist source')
        self._tourists[spec.card_id] = spec

    @property
    def sideboards(self):
        return MappingProxyType(self._sideboards)

    @property
    def hand_combinations(self):
        return MappingProxyType(self._hand_combinations)

    def register_hand_combination(self, profile):
        from .hand_combinations import HandCombinationProfile
        self._require_mutable()
        if type(profile) is not HandCombinationProfile:
            raise ValueError('Expected exact HandCombinationProfile')
        profile.__post_init__()
        if profile.result_card_id in self._hand_combinations:
            raise ValueError('Duplicate hand combination result')
        self._hand_combinations[profile.result_card_id] = profile

    def register_sideboard(self, profile):
        from .sideboards import SideboardProfile, DeckCopySideboardProfile, ContrabandSideboardProfile
        self._require_mutable()
        if type(profile) not in (SideboardProfile, DeckCopySideboardProfile, ContrabandSideboardProfile):
            raise ValueError('Expected an exact registered sideboard profile type')
        profile.__post_init__()
        if profile.source_card_id in self._sideboards:
            raise ValueError('Duplicate sideboard source')
        self._sideboards[profile.source_card_id] = profile

    @property
    def deck_size_rules(self):
        return MappingProxyType(self._deck_size_rules)

    def register_deck_size_rule(self, rule):
        from .deck_size_rules import DeckSizeRule
        self._require_mutable()
        if type(rule) is not DeckSizeRule:
            raise ValueError('Expected exact DeckSizeRule')
        rule.__post_init__()
        if rule.source_card_id in self._deck_size_rules:
            raise ValueError('Duplicate deck-size source')
        self._deck_size_rules[rule.source_card_id] = rule

    @property
    def fabled(self):
        return MappingProxyType(self._fabled)

    @property
    def fabled_generation_exclusions(self):
        return frozenset(self._fabled_generation_exclusions)

    def register_fabled_generation_exclusion(self,card_id):
        self._require_mutable()
        _name(card_id,'Fabled random-generation exclusion')
        self._fabled_generation_exclusions.add(card_id)

    def register_generation_exclusion(self,card_id):
        """Reviewed hard bans share the historical Fabled exclusion inventory."""
        self.register_fabled_generation_exclusion(card_id)

    def register_fabled(self, spec):
        from .fabled_decks import FabledSpec
        self._require_mutable()
        if type(spec) is not FabledSpec:
            raise ValueError('Expected exact FabledSpec')
        spec.__post_init__()
        if spec.source_card_id in self._fabled:
            raise ValueError('Duplicate Fabled root')
        self._fabled[spec.source_card_id] = spec
        self._fabled_generation_exclusions.update((spec.source_card_id,*spec.companion_card_ids))

    @property
    def board_card_families(self):
        return MappingProxyType(self._board_card_families)

    def board_card_family(self, card_id):
        return self._board_card_members.get(card_id)

    def register_board_card_family(self, family):
        from .game_boards import BoardCardFamily
        self._require_mutable()
        if type(family) is not BoardCardFamily:
            raise ValueError('Expected exact BoardCardFamily')
        family.__post_init__()
        if family.id in self._board_card_families or any(cid in self._board_card_members for cid in family.members):
            raise ValueError('Duplicate board family or shared form')
        self._board_card_families[family.id] = family
        self._board_card_members.update({cid: family for cid in family.members})

    def register_cthun_profile(self, profile):
        from .cthun import CthunProfile
        self._require_mutable()
        if type(profile) is not CthunProfile:
            raise ValueError('Expected CthunProfile')
        profile.__post_init__()
        if self._cthun_profile is not None:
            raise ValueError('Cthun profile is already registered')
        self._cthun_profile = profile

    @property
    def minion_family_profiles(self):
        return MappingProxyType(self._minion_family_profiles)

    def minion_family_profile(self, family_id):
        try:
            return self._minion_family_profiles[family_id]
        except KeyError as exc:
            raise UnsupportedDefinitionError('Unknown minion family: '+str(family_id)) from exc

    def register_minion_family_profile(self, profile):
        from .minion_families import MinionFamilyProfile
        self._require_mutable()
        if type(profile) is not MinionFamilyProfile:
            raise ValueError('Expected exact MinionFamilyProfile')
        profile.__post_init__()
        if profile.id in self._minion_family_profiles:
            raise ValueError('Duplicate minion family')
        self._minion_family_profiles[profile.id] = profile

    def register_jade_family(self, family):
        from .jade import JadeGolemFamily
        self._require_mutable()
        if type(family) is not JadeGolemFamily:
            raise ValueError('Expected JadeGolemFamily')
        family.__post_init__()
        if family.id in self._jade_families:
            raise ValueError('Duplicate Jade family')
        self._jade_families[family.id] = family

    def imbue_profile(self, profile_id):
        try:
            return self._imbue_profiles[profile_id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported Imbue profile: {profile_id}') from None

    def pool(self, pool_id: str, context: GenerationContext) -> PoolDefinition:
        try:
            return self._pools[(pool_id, context.target_id, context.mode)]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported generation pool: {pool_id}/{context.target_id}/{context.mode}') from None

    def _require_mutable(self) -> None:
        if self._frozen:
            raise ValueError("registry is frozen; construct a new version to add rules")

    def register_card(self, definition: CardDefinition) -> None:
        self._require_mutable()
        from .assemble_faces import PREFIX as assembly_prefix
        if isinstance(definition,CardDefinition) and definition.id.startswith(assembly_prefix):
            raise ValueError('Assembled identities require reviewed recipe resolution')
        from .assembled_powers import PREFIX as assembled_power_prefix
        if isinstance(definition, CardDefinition) and definition.id.startswith(assembled_power_prefix):
            raise ValueError('Passive assembly identities require reviewed original template resolution')
        from .crafted_faces import PREFIX as crafted_prefix
        if isinstance(definition,CardDefinition)and definition.id.startswith(crafted_prefix):
            raise ValueError('Crafted identities require immutable original ingredient resolution')
        from .composed_spells import PREFIX as potion_prefix
        if isinstance(definition,CardDefinition)and definition.id.startswith(potion_prefix):
            raise ValueError('Potion identities require immutable reviewed ingredient resolution')
        from .composed_locations import PREFIX as location_prefix
        if isinstance(definition, CardDefinition) and definition.id.startswith(location_prefix):
            raise ValueError('Location identities require immutable native recipe resolution')
        from .sham_trials import PREFIX as trial_prefix
        if isinstance(definition, CardDefinition) and definition.id.startswith(trial_prefix):
            raise ValueError('Trial identities require immutable native recipe resolution')
        from .modular_decks import PREFIX, option_ids
        if isinstance(definition, CardDefinition) and (
                definition.id.startswith(PREFIX) or definition.id in option_ids(self)):
            raise ValueError('Modular blueprints, options and compiled identities use their dedicated construction API')
        from .choose_one import normalize
        if isinstance(definition, CardDefinition): definition = normalize(definition)
        self._validate_card(definition)
        if definition.id in self._cards:
            raise ValueError(f"duplicate card definition: {definition.id}")
        from .repeat_source_conditions import validate_source_declaration
        for spec in (*definition.spell_repeats, *definition.battlecry_repeats,
                     *definition.combo_repeats, *definition.deathrattle_repeats,
                     *definition.hero_power_repeats, *definition.end_turn_repeats):
            validate_source_declaration(self, spec)
        from .repeat_matching import validate_repeat_cost_declaration
        for spec in definition.spell_repeats:
            validate_repeat_cost_declaration(self, spec)
        self._cards[definition.id] = definition
        if definition.hand_mirror is not None:self._hand_mirror_ids=self._hand_mirror_ids|{definition.id}

    @property
    def spell_mirror_ids(self):
        return self._spell_mirror_ids

    def register_spell_mirror(self, card_id):
        self._require_mutable()
        from .spell_mirrors import validate_declaration
        validate_declaration(self, card_id)
        if card_id in self._spell_mirror_ids:raise ValueError('Duplicate native spell mirror')
        self._spell_mirror_ids = self._spell_mirror_ids | {card_id}

    @property
    def hand_mirror_ids(self):
        return self._hand_mirror_ids

    @property
    def defining_hand_copy_ids(self):
        return self._defining_hand_copy_ids

    def register_defining_hand_copy(self, card_id):
        self._require_mutable()
        from .defining_hand_copies import validate_declaration
        validate_declaration(self, card_id)
        if card_id in self._defining_hand_copy_ids:
            raise ValueError('Duplicate native opposing-hand shifter')
        self._defining_hand_copy_ids = self._defining_hand_copy_ids | {card_id}

    @property
    def modular_profiles(self):
        return MappingProxyType(self._modular_profiles)

    @property
    def modular_modules(self):
        return MappingProxyType(self._modular_modules)

    @property
    def modular_faces(self):
        return MappingProxyType(self._modular_faces)

    def register_modular_profile(self, profile):
        from .modular_decks import ModularProfile, option_ids
        self._require_mutable()
        if type(profile) is not ModularProfile:
            raise ValueError('Expected ModularProfile')
        profile.__post_init__()
        members = {profile.source_card_id, *profile.module_card_ids, *profile.cosmetic_card_ids}
        if members & (option_ids(self) | set(self._cards)):
            raise ValueError('Duplicate or physically occupied modular blueprint/options')
        self._modular_profiles[profile.source_card_id] = profile

    def register_modular_module(self, definition):
        from .modular_decks import validate_module
        self._require_mutable()
        validate_module(self, definition)
        if (definition.id in self._modular_modules or not any(definition.id in p.module_card_ids
                for p in self._modular_profiles.values())):
            raise ValueError('Duplicate module or module outside registered functional options')
        self._modular_modules[definition.id] = definition

    def register_behavior(self, id: str, handler: Behavior) -> None:
        self._require_mutable()
        _name(id, "behavior ID")
        from .assemble_faces import TIMING_PREFIXES
        if id.startswith(TIMING_PREFIXES):raise ValueError('Derived assembly timing namespace is reserved')
        if not callable(handler):
            raise ValueError("behavior handler must be callable")
        if id in self._behaviors:
            raise ValueError(f"duplicate behavior definition: {id}")
        self._behaviors[id] = handler

    def register_secret_condition(self, id: str, handler: SecretCondition) -> None:
        self._require_mutable()
        _name(id, 'secret condition ID')
        if id in self._secret_conditions or not callable(handler):
            raise ValueError('Duplicate or invalid secret condition')
        self._secret_conditions[id] = handler

    def secret_condition(self, id: str) -> SecretCondition:
        try:
            return self._secret_conditions[id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported secret condition: {id}') from None

    def register_trigger_condition(self, id: str, handler: TargetRule) -> None:
        self._require_mutable()
        _name(id, 'trigger condition ID')
        if id in self._trigger_conditions or not callable(handler):
            raise ValueError('Duplicate or invalid trigger condition')
        self._trigger_conditions[id] = handler

    def trigger_condition(self, id: str) -> TargetRule:
        try:
            return self._trigger_conditions[id]
        except KeyError:
            raise UnsupportedDefinitionError(f'Unsupported trigger condition: {id}') from None

    def validate_limited_trigger(self, spec):
        if type(spec) is not LimitedTriggerSpec:
            raise ValueError('Expected LimitedTriggerSpec')
        spec.__post_init__()
        self.behavior(spec.behavior_id)
        self.trigger_condition(spec.condition_id)
        if spec.end_turn is not None:
            self.trigger_condition(spec.end_turn.condition_id)

    def validate_hand_progress(self, spec, source_kind=None):
        if type(spec) is not HandProgressSpec:
            raise ValueError('Expected HandProgressSpec')
        spec.__post_init__()
        from .held_spells import validate_spec as validate_held_spell_spec
        validate_held_spell_spec(spec)
        if spec.kind == 'higher_cost_play' and source_kind is not None and source_kind != CardType.SPELL:
            raise ValueError('Native higher-cost held condition currently requires a spell')
        if Zone.DECK in spec.zones and source_kind is not None and source_kind != CardType.MINION:
            raise ValueError('Native deck event listeners require an ordinary minion')
        self.trigger_condition(spec.condition_id)
        for behavior in (spec.on_progress, spec.on_complete):
            if behavior is not None:
                self.behavior(behavior)
        if spec.upgrade_card_id is not None:
            target = self.card(spec.upgrade_card_id)
            if not target.hand_playable or target.starship_for or target.kind not in (CardType.MINION, CardType.SPELL, CardType.WEAPON):
                raise ValueError('Progress upgrade requires an ordinary playable form')
            spell_minion=(source_kind,target.kind)==(CardType.SPELL,CardType.MINION)and spec.kind=='event'and spec.event=='spell_cast_accepted'
            if source_kind is not None and ((source_kind != target.kind and not spec.health_to_durability and not spell_minion) or
                    spec.health_to_durability and (source_kind, target.kind) != (CardType.MINION, CardType.WEAPON)):
                raise ValueError('Invalid hand progress type conversion')

    def validate_defining_hand_binding(self, entity, binding):
        from .model import validate_defining_hand_spec
        binding.__post_init__()
        validate_defining_hand_spec(binding.hand_progress)
        original = self.card(binding.defining_card_id)
        cross_kind = binding.defining_card_id in self._defining_hand_copy_ids
        mimic = binding.hand_progress.event == 'card_played'
        if (original.defining_hand_source != binding.hand_progress or binding.source_id != entity.id or
                original.kind != entity.kind and not cross_kind or
                entity.zone not in (Zone.HAND, Zone.DECK) or
                entity.kind not in (CardType.MINION, CardType.SPELL, CardType.WEAPON) and not cross_kind or
                cross_kind and not self.card(entity.card_id).hand_playable or
                mimic and original.kind != CardType.MINION or entity.components and not mimic):
            raise ValueError('Defining source differs from its native declaration or physical carrier')

    def card(self, id: str) -> CardDefinition:
        _name(id, "card ID")
        # Static IDs use the existing in-memory inventory. Every dynamic recipe
        # has a ':' namespace; keep all such IDs on the original resolver path.
        if ':' not in id and id in self._cards:
            return self._cards[id]
        from .assemble_faces import PREFIX as assembly_prefix, resolve_face
        if id.startswith(assembly_prefix):
            return resolve_face(self,id)
        from .assembled_powers import PREFIX as assembled_power_prefix, resolve_face as resolve_assembled_power
        if id.startswith(assembled_power_prefix):
            return resolve_assembled_power(self, id)
        from .crafted_faces import PREFIX as crafted_prefix,resolve_face as resolve_crafted_face
        if id.startswith(crafted_prefix):return resolve_crafted_face(self,id)
        from .composed_spells import PREFIX as potion_prefix,resolve_face as resolve_potion
        if id.startswith(potion_prefix):return resolve_potion(self,id)
        from .composed_locations import PREFIX as location_prefix, resolve_face as resolve_location
        if id.startswith(location_prefix): return resolve_location(self, id)
        from .sham_trials import PREFIX as trial_prefix, resolve_face as resolve_trial
        if id.startswith(trial_prefix): return resolve_trial(self, id)
        try:
            return self._cards[id]
        except KeyError:
            raise UnsupportedDefinitionError(f"unsupported card definition: {id}") from None

    def register_target_rule(self, id: str, handler: TargetRule, *, visibility='omniscient') -> None:
        self._require_mutable()
        _name(id, "target rule ID")
        if not callable(handler):
            raise ValueError("target rule handler must be callable")
        if id in self._target_rules:
            raise ValueError(f"duplicate target rule definition: {id}")
        if visibility not in ('omniscient', 'player'):
            raise ValueError('Target visibility must be omniscient or player')
        self._target_rules[id] = handler
        self._target_visibility[id] = visibility

    def register_source_target_condition(self, id: str, condition: str) -> None:
        """Expose only target availability, never deck contents or draw records."""
        from .target_conditions import no_three_cost_cards, source_not_drawn_this_turn
        rules = {'no_three_cost_cards': no_three_cost_cards,
                 'source_not_drawn_this_turn': source_not_drawn_this_turn}
        if type(condition) is not str or condition not in rules:
            raise ValueError('Unknown native source target condition')
        self.register_target_rule(id, rules[condition])
        self._target_visibility[id] = 'builtin'
        self._source_target_conditions[id] = condition

    def register_target_predicate(self, spec) -> None:
        """Register an engine-owned predicate from immutable explicit filters."""
        from .target_predicates import TargetPredicateSpec, evaluate
        self._require_mutable()
        if type(spec) is not TargetPredicateSpec:
            raise ValueError('Expected exact TargetPredicateSpec')
        spec.__post_init__()
        if spec.id in self._target_rules:
            raise ValueError('Duplicate target rule definition: ' + spec.id)
        self._target_predicates[spec.id] = spec
        self._target_rules[spec.id] = lambda context: evaluate(spec, self, context)
        self._target_visibility[spec.id] = 'builtin'

    def target_predicate(self, id: str):
        """Return a declarative rule, or None for a known callback rule."""
        self.target_rule(id)
        return self._target_predicates.get(id)

    def register_player_target_rule(self, spec, handler) -> None:
        """Explicitly bind a pure DTO predicate to original-input reconstruction."""
        from .player_target_inputs import PlayerTargetRuleSpec
        self._require_mutable()
        if type(spec) is not PlayerTargetRuleSpec:
            raise ValueError('Expected exact PlayerTargetRuleSpec')
        spec.__post_init__()
        self.register_target_rule(spec.id, handler, visibility='player')
        self._player_target_rules[spec.id] = spec

    def player_target_rule(self, id: str):
        self.target_rule(id)
        return self._player_target_rules.get(id)

    def target_visibility(self, id: str) -> str:
        self.target_rule(id)
        return self._target_visibility[id]

    def target_rule(self, id: str) -> TargetRule:
        _name(id, "target rule ID")
        try:
            return self._target_rules[id]
        except KeyError:
            raise UnsupportedDefinitionError(f"unsupported target rule definition: {id}") from None

    def behavior(self, id: str) -> Behavior:
        _name(id, "behavior ID")
        from .assemble_faces import (OWNER_START_PREFIX, owner_start_behavior, CONDITION_PREFIX,
            conditional_behavior, BEFORE_PREFIX, before_behavior, INNER_CONDITION_PREFIX,
            inner_condition_behavior)
        from .assemble_reactions import (REACTION_PREFIX, reaction_behavior,
            LATE_REACTION_PREFIX, late_reaction_behavior)
        if id.startswith(LATE_REACTION_PREFIX):
            return late_reaction_behavior(self, id)
        if id.startswith(REACTION_PREFIX):
            return reaction_behavior(self, id)
        if id.startswith(OWNER_START_PREFIX):
            return owner_start_behavior(self,id)
        if id.startswith(CONDITION_PREFIX):
            return conditional_behavior(self,id)
        if id.startswith(INNER_CONDITION_PREFIX):
            return inner_condition_behavior(self, id)
        if id.startswith(BEFORE_PREFIX):
            return before_behavior(self,id)
        try:
            return self._behaviors[id]
        except KeyError:
            raise UnsupportedDefinitionError(f"unsupported behavior definition: {id}") from None

    def register_use_rule(self, id: str, handler: TargetRule, *, visibility='omniscient') -> None:
        self._require_mutable()
        _name(id, 'use rule ID')
        if id in self._use_rules or not callable(handler):
            raise ValueError('Duplicate or invalid use rule')
        if visibility not in ('omniscient', 'player'):
            raise ValueError('Use visibility must be omniscient or player')
        self._use_rules[id] = handler
        self._use_visibility[id] = visibility

    def use_visibility(self, id: str) -> str:
        self.use_rule(id)
        return self._use_visibility[id]

    def use_rule(self, id: str) -> TargetRule:
        try:
            return self._use_rules[id]
        except KeyError:
            raise UnsupportedDefinitionError(f'unsupported use rule: {id}') from None

    @staticmethod
    def _validate_card(card: CardDefinition) -> None:
        from .card_validation import validate_card
        validate_card(card)

    def validate(self) -> None:
        from .registry_validation import validate_registry
        validate_registry(self)

    def validate_activation(self, spec):
        spec.__post_init__()
        self.behavior(spec.behavior_id)
        self.use_rule(spec.use_rule)
        if spec.targeting is not None:
            self.target_rule(spec.target_rule)
        if spec.card_id is not None and not self.card(spec.card_id).choice_only:
            raise ValueError('Ability display card must be a nonphysical choice-only descriptor')

    def freeze(self) -> None:
        if self._frozen and self._identity_unchanged():
            return
        self._identity_guard = None
        self._fingerprint_cache = None
        self.validate()
        self._shatter_families = self._build_shatter_families()
        self._frozen = True
        self._capture_identity_guard()

    def freeze_and_fingerprint(self) -> str:
        """Bind a match in one operation, without a second inventory scan."""
        self.freeze()
        # freeze clears the digest on every change. No extension or game code
        # runs between the identity check and this read of the cached digest.
        if type(self) is Registry and self._identity_guard is not None and type(self._fingerprint_cache) is str:
            return self._fingerprint_cache
        return self.fingerprint()

    def _capture_identity_guard(self):
        from .registry_identity import RegistryInventoryGuard
        # Subclasses and unknown extension values retain their original live
        # validation path. The guard invokes no extension equality/copy hooks.
        if type(self) is Registry:
            from .record_memo import scope
            self._identity_guard = RegistryInventoryGuard.capture(self, scope(len(self._cards)))

    def _identity_unchanged(self):
        from .registry_identity import RegistryInventoryGuard
        return (type(self) is Registry and type(self._identity_guard) is RegistryInventoryGuard
                and self._identity_guard.matches(self))

    def _build_shatter_families(self):
        # Catalog iteration lists static definitions only. Reading that inventory
        # directly avoids routing every ordinary face through dynamic lookup.
        return {part: root for root in self._cards.values() if root.shatter is not None
                for part in (root.shatter.left_card_id, root.shatter.right_card_id)}

    def shatter_families(self):
        # Construction may still add families; only freeze establishes a cache.
        # Callers retain the original detached-dict contract.
        return dict(self._shatter_families) if self._frozen else self._build_shatter_families()

    def fingerprint(self) -> str:
        unchanged = self._frozen and self._identity_unchanged()
        if unchanged and type(self._fingerprint_cache) is str:
            return self._fingerprint_cache
        if not unchanged:
            self._identity_guard = None
            self._fingerprint_cache = None
            self.validate()
            if self._frozen:
                self._capture_identity_guard()
        from .registry_fingerprint import compute_fingerprint
        result = compute_fingerprint(self)
        if self._frozen and self._identity_unchanged():
            self._fingerprint_cache = result
        return result
