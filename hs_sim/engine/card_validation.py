"""Context-free checks for physical and dynamically assembled definitions.

Cross-card references are resolved separately in registry_validation. Keep
these checks independent of any particular match or registry contents.
"""
from .model import (
    ActivatedAbilitySpec, AppendageSpec, CardClass, CardDefinition, CardMetadata, CardType,
    CastWhenDrawnSpec, CostAuraSpec, DeckSacrificeSpec, HandActionSpec, HandProgressSpec,
    HealthRule, Keyword, LimitedTriggerSpec, OpeningHook, PaymentType, QuestSpec,
    SecretSpec, SpellSchool, TargetSpec, TriggerSpec,
)
from .model import _int as _number, _name


def validate_card(card: CardDefinition) -> None:
    _identity_and_play(card)
    _rewind_and_targeting(card)
    _minion_and_hand_abilities(card)
    _quests_and_secrets(card)
    _dormancy_and_actions(card)
    _metadata_and_heroes(card)
    _health_and_auras(card)
    _repeat_sources(card)
    _summons_and_replacements(card)
    _stats_and_type(card)
    _damage_policies(card)
    _targets_and_triggers(card)


def _identity_and_play(card):
    if not isinstance(card, CardDefinition):
        raise ValueError("definition must be a CardDefinition")
    from .discard_history import validate_definition as validate_discard_definition
    validate_discard_definition(card)
    from .zones import validate_destroyed_definition
    validate_destroyed_definition(card)
    from .intrinsic_costs import validate_definition_intrinsics
    validate_definition_intrinsics(card)
    _name(card.id, "card ID")
    _name(card.name, "card name")
    from .native_conditions import validate_definition as validate_native_conditions
    validate_native_conditions(card)
    if card.native_deathrattle is not None:
        from .model import NativeDeathrattleSpec
        if (type(card.native_deathrattle)is not NativeDeathrattleSpec or
                (card.kind!=CardType.MINION and not(card.kind==CardType.WEAPON and card.native_deathrattle.kind=='weapon_kills'))or
                card.kind==CardType.MINION and card.native_deathrattle.kind=='weapon_kills'or
                not card.deathrattle or not card.hand_playable or card.choice_only or card.starship_for):
            raise ValueError('Native Deathrattle memory requires an ordinary printed minion body')
        card.native_deathrattle.__post_init__()
        if card.native_deathrattle.kind in ('draw_link','discard_link','dormancy_link','discovery_summon','hand_selection','destroyed_group')and not card.battlecry:
            raise ValueError('Native draw linkage requires its actual Battlecry')
    if card.hand_mirror is not None:
        from .model import HandMirrorSpec
        if type(card.hand_mirror)is not HandMirrorSpec or card.kind!=CardType.MINION or not card.hand_playable or card.starship_for:
            raise ValueError('Native hand mirror requires a physical minion declaration')
        card.hand_mirror.__post_init__()
    from .model import validate_reborn_policy
    validate_reborn_policy(card.reborn_policy, Keyword.REBORN if Keyword.REBORN in card.keywords else None)
    if card.reborn_policy is not None and (card.kind != CardType.MINION or card.choice_only or
            card.starship_for or any(s.keyword == Keyword.REBORN for s in card.timed_keywords)):
        raise ValueError('Native full-health Reborn requires an ordinary removable minion keyword')
    if not isinstance(card.kind, CardType):
        raise ValueError(f"card {card.id} kind must be a CardType")
    if type(card.manual_playable) is not bool:
        raise ValueError('manual_playable must be boolean')
    if type(card.requires_weapon) is not bool:
        raise ValueError('requires_weapon must be boolean')
    if card.requires_weapon and not card.hand_playable:
        raise ValueError('Weapon play prerequisite requires a physical hand card')
    if not card.manual_playable and not card.hand_playable:
        raise ValueError('Manual play prohibition requires a physical hand/deck card')
    if type(card.cost_payment) is not PaymentType:
        raise ValueError('Native card cost payment requires PaymentType')
    if card.cost_payment != PaymentType.MANA and not (card.hand_playable or
            (card.kind == CardType.HERO_POWER and not card.passive_hero_power)):
        raise ValueError('Native alternative payment requires a payable card or hero power')
    from .disguised import validate_definition as validate_disguised
    validate_disguised(card)
    from .timed_keywords import validate_definition
    validate_definition(card)
    from .choose_one import normalize
    normalize(card)
    if card.combo is not None:
        if (card.kind not in (CardType.MINION,CardType.WEAPON,CardType.HERO) or card.choice_only or
                Keyword.COMBO not in card.keywords):
            raise ValueError('Combo declaration requires a physical Combo card')
        _name(card.combo,'Combo behavior')
    if card.battlecry is not None:
        if (card.kind not in (CardType.MINION, CardType.WEAPON, CardType.HERO) or card.choice_only):
            raise ValueError('Battlecry requires a physical minion, weapon or hero')
        _name(card.battlecry, 'Battlecry behavior')
    if type(card.choose_both) is not bool or card.choose_both and card.kind != CardType.MINION:
        raise ValueError('Choose Both requires a minion carrier')


def _rewind_and_targeting(card):
    from .model import RewindSpec
    if (Keyword.REWIND in card.keywords) != (card.rewind is not None):
        raise ValueError('Rewind requires a marker and declaration')
    if card.rewind is not None:
        if type(card.rewind) is not RewindSpec:
            raise ValueError('Rewind requires a typed declaration')
        if card.kind == CardType.HERO_POWER:
            if card.on_use is None or card.choice_only or card.rewind.next_card_id is not None:
                raise ValueError('Rewind hero powers require an active payload and a per-activation budget without hand faces')
        elif not card.hand_playable or card.kind not in (CardType.SPELL,CardType.MINION) or (card.on_play is None and card.battlecry is None and card.combo is None):
            raise ValueError('Rewind requires a spell/minion play effect or active hero power')
        card.rewind.__post_init__()
    if (Keyword.CASTS_WHEN_DRAWN in card.keywords) != (card.cast_when_drawn is not None):
        raise ValueError('Casts When Drawn requires a marker and declaration')
    if card.cast_when_drawn is not None:
        if type(card.cast_when_drawn) is not CastWhenDrawnSpec or card.kind != CardType.SPELL or not card.hand_playable:
            raise ValueError('Casts When Drawn requires a physical spell')
        card.cast_when_drawn.__post_init__()
    if card.target_condition is not None:
        from .target_conditions import TARGET_CONDITIONS,target_condition_keyword
        if (card.target_condition not in TARGET_CONDITIONS or not card.hand_playable or
                card.kind == CardType.LOCATION or not (card.requires_target or card.targeting)):
            raise ValueError('Invalid conditional play target declaration')
        if Keyword(target_condition_keyword(card.target_condition)) not in card.keywords:
            raise ValueError('Conditional targeting requires its printed keyword')
    if type(card.choice_only) is not bool:
        raise ValueError('choice_only must be boolean')


def _minion_and_hand_abilities(card):
    from .interactables import validate_definition as validate_interactable_definition
    validate_interactable_definition(card)
    if type(card.herald_scaling) is not bool or card.herald_scaling and (
            card.kind != CardType.MINION or card.choice_only or card.starship_for or card.colossal):
        raise ValueError('Herald scaling requires a physical non-composite appendage/Soldier')
    if card.herald_soldier_for is not None and (
            not isinstance(card.herald_soldier_for, CardClass) or not card.herald_scaling):
        raise ValueError('Herald Soldier mapping requires a class and scaling')
    if type(card.colossal) is not tuple or any(type(s) is not AppendageSpec for s in card.colossal):
        raise ValueError('Colossal requires an immutable AppendageSpec tuple')
    for spec in card.colossal:spec.__post_init__()
    if (Keyword.COLOSSAL in card.keywords)!=bool(card.colossal) or card.colossal and (card.kind!=CardType.MINION or card.choice_only or card.starship_for):
        raise ValueError('Colossal requires a physical non-composite minion and explicit appendages')
    if (type(card.magnetic_tribes) is not tuple or len(set(card.magnetic_tribes))!=len(card.magnetic_tribes) or
            any(type(t) is not str or not t.strip() for t in card.magnetic_tribes)):
        raise ValueError('Magnetic requires an immutable set of host tribes')
    if (Keyword.MAGNETIC in card.keywords)!=bool(card.magnetic_tribes) or card.magnetic_tribes and (card.kind!=CardType.MINION or card.choice_only or card.starship_for):
        raise ValueError('Magnetic requires a physical minion, marker and host tribes')
    if card.manathirst is not None and (type(card.manathirst) is not int or card.manathirst < 1):
        raise ValueError('Manathirst threshold must be a positive integer')
    if (Keyword.MANATHIRST in card.keywords) != (card.manathirst is not None):
        raise ValueError('Manathirst requires matching keyword and threshold')
    if type(card.limited_triggers) is not tuple or any(type(t) is not LimitedTriggerSpec for t in card.limited_triggers):
        raise ValueError('Limited triggers require an immutable specification tuple')
    for spec in card.limited_triggers:
        spec.__post_init__()
        from .limited_triggers import supports_carrier
        if not supports_carrier(card.kind,spec):
            raise ValueError('Invalid limited trigger card type')
    if ({s.keyword for s in card.limited_triggers if s.keyword is not None} !=
            set(card.keywords).intersection((Keyword.SPELLBURST, Keyword.FRENZY))):
        raise ValueError('Spellburst/Frenzy markers require matching trigger definitions')
    if card.hand_progress is not None:
        if type(card.hand_progress) is not HandProgressSpec or card.kind not in (CardType.MINION, CardType.SPELL, CardType.WEAPON) or card.choice_only or card.starship_for:
            raise ValueError('Invalid hand progress definition')
        card.hand_progress.__post_init__()
    if card.defining_hand_source is not None:
        from .model import validate_defining_hand_spec
        validate_defining_hand_spec(card.defining_hand_source)
        if card.defining_hand_source.event == 'card_played' and card.kind != CardType.MINION:
            raise ValueError('Held minion play mimic requires its printed minion source')
        if card.kind not in (CardType.MINION, CardType.SPELL, CardType.WEAPON) or card.choice_only or card.starship_for:
            raise ValueError('Defining hand source requires an ordinary physical card')
    markers = set(card.keywords).intersection((Keyword.CORRUPT, Keyword.INFUSE))
    expected = {card.hand_progress.keyword} if card.hand_progress is not None and card.hand_progress.keyword else set()
    if markers != expected:
        raise ValueError('Corrupt/Infuse markers require matching hand progress')
    if card.choice_only and (card.kind != CardType.SPELL or card.attack or card.health or
            card.on_play is not None or card.keywords or card.hand_actions or card.opening_hooks or
            card.targeting is not None or card.requires_target or card.spell_damage):
        raise ValueError('Choice-only definitions describe options, not playable effects')
    if (type(card.starship_for) is not tuple or len(set(card.starship_for)) != len(card.starship_for) or
            any(not isinstance(c, CardClass) for c in card.starship_for)):
        raise ValueError('Starship classes require a unique CardClass tuple')
    if card.starship_for and (card.kind != CardType.MINION or card.attack or card.health or
                              Keyword.STARSHIP_PIECE in card.keywords):
        raise ValueError('Starship bodies require an empty minion template without Starship Piece')
    if (card.on_launch is not None or Keyword.STARSHIP_PIECE in card.keywords) and card.kind != CardType.MINION:
        raise ValueError('Starship abilities require minions')
    if (type(card.activated_abilities) is not tuple or
            any(type(a) is not ActivatedAbilitySpec for a in card.activated_abilities)):
        raise ValueError('activated_abilities must be an immutable specification tuple')
    action_keywords = {Keyword.TITAN,Keyword.OLD_GOD} & set(card.keywords)
    if card.activated_abilities or action_keywords:
        count = 4 if action_keywords == {Keyword.OLD_GOD} else 3
        if (card.kind != CardType.MINION or card.starship_for or len(action_keywords) != 1 or
                len(card.activated_abilities) != count or len({a.id for a in card.activated_abilities}) != count):
            if Keyword.OLD_GOD in action_keywords:
                raise ValueError('Old God policy requires an ordinary minion with four distinct abilities')
            raise ValueError('Titan policy requires an ordinary minion with three distinct abilities')
        for ability in card.activated_abilities:
            ability.__post_init__()


def _quests_and_secrets(card):
    quest_keywords = {Keyword.QUEST, Keyword.QUESTLINE, Keyword.SIDEQUEST} & set(card.keywords)
    if card.quest is not None:
        if type(card.quest) is not QuestSpec or card.kind != CardType.SPELL or card.choice_only:
            raise ValueError('Quest requires a physical spell definition')
        card.quest.__post_init__()
        from .choose_one import DISPATCH
        if any(DISPATCH in (stage.progress_behavior, stage.reward_behavior) for stage in card.quest.stages):
            raise ValueError('Quest progress and rewards cannot dispatch an immediate Choose One branch')
        quest_keyword = Keyword.QUEST if card.quest.kind in ('repeatable_quest', 'paired_quest') else Keyword(card.quest.kind)
        if quest_keywords != {quest_keyword} or card.quest.kind != 'paired_quest' and card.quest.stages[0].card_id != card.id:
            raise ValueError('Quest keyword and first stage must match its definition')
        if card.requires_target or card.targeting is not None:
            raise ValueError('Quest activation cannot require a target')
    elif quest_keywords:
        raise ValueError('Quest keyword requires an explicit QuestSpec')
    if card.secret is not None:
        from .choose_one import DISPATCH
        if (type(card.secret) is not SecretSpec or card.kind != CardType.SPELL or card.choice_only or
                card.quest is not None or card.ongoing_effect_id is not None or
                card.on_play is not None or
                card.requires_target or card.targeting is not None or Keyword.SECRET not in card.keywords):
            raise ValueError('Secret requires an untargeted physical spell with its own SecretSpec')
        card.secret.__post_init__()
        if card.secret.behavior_id == DISPATCH:
            raise ValueError('Secret future text cannot dispatch an immediate Choose One branch')
    elif Keyword.SECRET in card.keywords:
        raise ValueError('Secret keyword requires SecretSpec')
    if card.ongoing_effect_id is not None:
        _name(card.ongoing_effect_id, 'ongoing effect ID')
        if (card.kind != CardType.SPELL or card.choice_only or card.quest is not None or
                card.on_play is not None or card.requires_target or card.targeting is not None):
            raise ValueError('Ongoing activation requires an untargeted physical spell without quest')


def _dormancy_and_actions(card):
    if card.dormant_turns is not None:
        _number(card.dormant_turns, 'dormant_turns', 0)
    if type(card.dormant_board_full) is not bool:
        raise ValueError('dormant_board_full must be boolean')
    if card.dormant_board_full and (card.kind != CardType.MINION or card.dormant_turns is not None or
            card.permanent_dormancy or card.starship_for or card.choice_only):
        raise ValueError('Full-board awakening requires an indefinite ordinary dormant minion')
    if type(card.permanent_dormancy) is not bool:
        raise ValueError('permanent_dormancy must be boolean')
    if card.permanent_dormancy and (card.kind != CardType.MINION or
            card.dormant_turns is not None or card.on_awaken is not None):
        raise ValueError('Permanent dormancy requires an indefinite minion without awakening')
    if (card.dormant_turns != 0 or card.on_awaken or card.dormant_triggers) and (
            card.kind != CardType.MINION or card.starship_for):
        raise ValueError('Dormancy definitions require ordinary minions')
    if type(card.dormant_triggers) is not tuple:
        raise ValueError('dormant_triggers must be an immutable tuple')
    if type(card.hand_actions) is not tuple or any(type(s) is not HandActionSpec for s in card.hand_actions):
        raise ValueError('hand_actions must be an immutable tuple of HandActionSpec')
    if card.hand_actions and not card.hand_playable:
        raise ValueError('Hand actions require a hand-playable definition')
    if len({s.id for s in card.hand_actions}) != len(card.hand_actions):
        raise ValueError('Duplicate hand action ID')
    for spec in card.hand_actions:
        spec.__post_init__()
        if spec.kind == 'prepare' and card.kind not in (CardType.MINION, CardType.SPELL):
            raise ValueError('Prepare currently supports minion and spell cards')


def _metadata_and_heroes(card):
    if card.metadata is not None:
        if type(card.metadata) is not CardMetadata:
            raise ValueError('Expected CardMetadata')
        card.metadata.__post_init__()
        if card.metadata.subtypes and card.kind != CardType.MINION:
            raise ValueError('Printed subtypes require a minion definition')
        if card.choice_only and card.metadata.collectible:
            raise ValueError('Choice-only definitions cannot be collectible')
    if not isinstance(card.opening_hooks, tuple) or any(type(h) is not OpeningHook for h in card.opening_hooks):
        raise ValueError('opening_hooks must be an immutable tuple of OpeningHook')
    for hook in card.opening_hooks:
        hook.__post_init__()
    if type(card.hero_card) is not bool or type(card.keep_hero_class) is not bool:
        raise ValueError('Hero flags must be boolean')
    from .effects import validate_additional_power_policy
    validate_additional_power_policy(card.additional_power_policy)
    if card.additional_power_policy != 'preserve' and not card.hero_card:
        raise ValueError('Additional power replacement policy requires a playable hero')
    _number(card.hero_armor, 'hero armor', 0)
    if (card.hero_card or card.hero_armor or card.keep_hero_class) and card.kind != CardType.HERO:
        raise ValueError('Hero card fields require a hero definition')
    if card.hero_card and card.initial_hero_power is None:
        raise ValueError('Playable heroes require their replacement hero power')
    if (card.hero_armor or card.keep_hero_class) and not card.hero_card:
        raise ValueError('Hero card fields require a playable hero')
    if card.initial_hero_power is not None:
        _name(card.initial_hero_power, 'initial_hero_power')
        if card.kind != CardType.HERO:
            raise ValueError('Only heroes define an initial hero power')
    if card.spell_school is not None and (not isinstance(card.spell_school, SpellSchool) or card.kind != CardType.SPELL):
        raise ValueError('Spell schools require a spell definition and SpellSchool')


def _health_and_auras(card):
    if not isinstance(card.health_rules, tuple) or any(not isinstance(rule, HealthRule) for rule in card.health_rules):
        raise ValueError('health_rules must be a tuple of HealthRule')
    if (card.health_rules and card.kind not in (CardType.HERO, CardType.MINION, CardType.WEAPON) and
            not (card.kind==CardType.SPELL and card.secret is not None and
                 all(rule.operation.value=='secret_fatal_immunity' for rule in card.health_rules))):
        raise ValueError('Health rules require an in-play aura holder')
    from .health_floors import validate_face as validate_floor_face
    if any(rule.operation.value == 'floor' for rule in card.health_rules):
        validate_floor_face(card)
    for rule in card.health_rules:
        rule.__post_init__()
        if card.kind == CardType.WEAPON and rule.redirect_to == 'self':
            raise ValueError('Weapons cannot receive redirected health effects')
    if (not isinstance(card.cost_auras, tuple) or any(type(a) is not CostAuraSpec for a in card.cost_auras)):
        raise ValueError('cost_auras must be a tuple of CostAuraSpec')
    if card.cost_auras and card.kind not in (CardType.MINION, CardType.WEAPON, CardType.LOCATION) and not (
            card.kind == CardType.SPELL and all(a.hand_adjacent for a in card.cost_auras)) and not (
            card.kind==CardType.HERO_POWER and card.passive_hero_power):
        raise ValueError('Cost auras require a minion, weapon or location')
    for aura in card.cost_auras:
        aura.__post_init__()
    from .costs import validate_cost_aura_definition
    validate_cost_aura_definition(card)
    if card.deck_sacrifice is not None:
        if type(card.deck_sacrifice) is not DeckSacrificeSpec or card.kind != CardType.MINION:
            raise ValueError('Deck sacrifice auras require a minion and DeckSacrificeSpec')
        card.deck_sacrifice.__post_init__()
    from .model import KeywordAuraSpec
    from .model import AttackPolicySpec
    if type(card.attack_policies) is not tuple or any(type(s) is not AttackPolicySpec for s in card.attack_policies):
        raise ValueError('attack_policies requires an immutable AttackPolicySpec tuple')
    if card.attack_policies and (card.kind not in (CardType.MINION, CardType.HERO, CardType.WEAPON) or card.choice_only):
        raise ValueError('Attack policies require a physical character or weapon')
    for spec in card.attack_policies:
        spec.__post_init__()
        if spec.mode=='friendly_ignore_taunt' and card.kind!=CardType.MINION:
            raise ValueError('Friendly Taunt bypass requires a native minion source')
    from .keyword_auras import validate_definition as validate_keyword_aura_definition
    validate_keyword_aura_definition(card)


def _repeat_sources(card):
    from .model import (BattlecryRepeatSpec, ComboRepeatSpec, DeathrattleRepeatSpec,
                        EndTurnRepeatSpec, HeroPowerRepeatSpec, SpellRepeatSpec)

    def check(field, expected, label):
        rows = getattr(card, field)
        if type(rows) is not tuple or any(type(row) is not expected for row in rows):
            raise ValueError(f'{field} requires a tuple of {expected.__name__}')
        if rows and card.kind != CardType.MINION:
            if field != 'battlecry_repeats' or card.kind != CardType.HERO_POWER or not card.passive_hero_power:
                raise ValueError(f'{label} repeat aura sources must be minions')
        for spec in rows:
            spec.__post_init__()

    check('deathrattle_repeats', DeathrattleRepeatSpec, 'Deathrattle')
    check('hero_power_repeats', HeroPowerRepeatSpec, 'Hero power')
    check('end_turn_repeats', EndTurnRepeatSpec, 'End-turn')
    check('battlecry_repeats', BattlecryRepeatSpec, 'Battlecry')
    check('combo_repeats', ComboRepeatSpec, 'Combo')
    if type(card.retain_rewind_outcomes) is not bool or (card.retain_rewind_outcomes and card.kind != CardType.MINION):
        raise ValueError('Rewind retention must be a boolean minion ability')
    check('spell_repeats', SpellRepeatSpec, 'Spell')


def _summons_and_replacements(card):
    from .model import SummonQuantitySpec
    if type(card.summon_quantities) is not tuple or any(type(x) is not SummonQuantitySpec for x in card.summon_quantities):
        raise ValueError('Typed summon quantity declarations required')
    for x in card.summon_quantities:x.__post_init__()
    if card.summon_quantities:
        from .summon_quantities import validate_face as validate_quantity_face
        validate_quantity_face(card)
    from .model import HealthLossFloorSpec
    if type(card.health_loss_floors) is not tuple or any(type(s) is not HealthLossFloorSpec for s in card.health_loss_floors):
        raise ValueError('health_loss_floors requires a tuple of typed specifications')
    if card.health_loss_floors:
        from .health_loss_floors import validate_face
        validate_face(card)
    for spec in card.health_loss_floors: spec.__post_init__()
    from .model import HealthLossReplacementSpec
    if (type(card.health_loss_replacements) is not tuple or
            any(type(a) is not HealthLossReplacementSpec for a in card.health_loss_replacements)):
        raise ValueError('health_loss_replacements requires a tuple of specifications')
    if card.health_loss_replacements and card.kind != CardType.MINION:
        raise ValueError('Health loss replacement sources must be minions')
    for spec in card.health_loss_replacements:
        spec.__post_init__()
    from .model import WeaponWearSpec
    if type(card.weapon_wear_policies)is not tuple or any(type(s)is not WeaponWearSpec for s in card.weapon_wear_policies):raise ValueError('Expected typed weapon wear declarations')
    for s in card.weapon_wear_policies:
        s.__post_init__()
        expected=CardType.WEAPON if s.profile.scope=='self_weapon'else CardType.MINION
        if card.kind!=expected:raise ValueError('Wear profile has another physical carrier type')


def _stats_and_type(card):
    if card.corpse_value is not None:
        _number(card.corpse_value, 'corpse_value', 0)
        if card.kind != CardType.MINION:
            raise ValueError('Only minions may define corpse_value')
    for field in ("cost", "attack", "health"):
        _number(getattr(card, field), f"card {card.id} {field}", 0)
    if card.kind in (CardType.MINION, CardType.HERO) and card.health < 1 and not card.starship_for:
        raise ValueError(f"card {card.id} requires positive health")
    _number(card.durability, 'durability', 0)
    _number(card.uses_per_turn, 'uses_per_turn', 1)
    _name(card.use_rule, 'use_rule')
    if type(card.requires_board_space) is not bool:
        raise ValueError('requires_board_space must be boolean')
    if (card.kind in (CardType.WEAPON, CardType.LOCATION)) != (card.durability > 0):
        raise ValueError('Weapons and locations require positive durability')
    if card.kind in (CardType.HERO_POWER, CardType.LOCATION):
        if not card.passive_hero_power:
            _name(card.on_use, 'active ability on_use')
        if card.on_play is not None:
            raise ValueError('Hero powers and locations use on_use, not on_play')
    elif (card.on_use is not None or card.uses_per_turn != 1 or card.requires_board_space or
            card.use_rule != 'always' and card.kind != CardType.SPELL):
        raise ValueError('Only spells may add manual use conditions; active behavior and limits require powers or locations')
    if type(card.passive_hero_power) is not bool:
        raise ValueError('passive_hero_power must be boolean')
    if card.passive_hero_power and (card.kind != CardType.HERO_POWER or card.on_use is not None or
            not(card.triggers or card.cost_auras or card.battlecry_repeats) or card.cost != 0 or card.uses_per_turn != 1 or card.use_rule != 'always' or
            card.requires_board_space or card.requires_target or card.targeting is not None or
            card.target_rule != 'any_entity' or card.rewind is not None):
        raise ValueError('Passive powers require triggers and no manual activation declaration')
    if card.kind in (CardType.WEAPON, CardType.HERO_POWER, CardType.LOCATION) and card.health != 0:
        raise ValueError('Weapons and hero powers have no character health')
    if card.kind == CardType.LOCATION and (card.attack or any(k!=Keyword.HERALD for k in card.keywords) or card.uses_per_turn != 1):
        raise ValueError('Locations permit printed Herald, no combat keywords/attack, and use cooldowns instead of use limits')
    if card.kind == CardType.WEAPON:
        from .equipment import WEAPON_KEYWORDS
        supported = WEAPON_KEYWORDS | {Keyword.SPELLBURST, Keyword.CORRUPT, Keyword.INFUSE,
            Keyword.CORRUPTED, Keyword.INFUSED, Keyword.FINALE, Keyword.MANATHIRST,
            Keyword.QUICKDRAW, Keyword.HERALD, Keyword.INVOKE, Keyword.COMBO}
        if any(k not in supported for k in card.keywords):
            raise ValueError('Unsupported weapon keyword')
    if not isinstance(card.keywords, tuple) or any(not isinstance(k, Keyword) for k in card.keywords):
        raise ValueError(f"card {card.id} keywords must be a tuple of Keyword values")
    if len(set(card.keywords)) != len(card.keywords):
        raise ValueError(f"card {card.id} contains duplicate keywords")
    if Keyword.DEATHRATTLE_SUPPRESSOR in card.keywords and card.kind != CardType.MINION:
        raise ValueError('Native Deathrattle prohibition sources must be minions')
    if Keyword.HERO_POWER_SUPPRESSOR in card.keywords and (card.kind != CardType.MINION or card.starship_for or
            Keyword.STARSHIP_PIECE in card.keywords):
        raise ValueError('Native Hero Power prohibition sources must be ordinary minions')
    if type(card.requires_target) is not bool:
        raise ValueError(f"card {card.id} requires_target must be boolean")
    _name(card.target_rule, f"card {card.id} target_rule")
    _number(card.spell_damage, f"card {card.id} spell_damage", 0)


def _damage_policies(card):
    from .health_rules import validate_school_spell_damage_definition
    validate_school_spell_damage_definition(card)
    from .weapon_damage_replacement import validate_definition as validate_weapon_damage_definition
    validate_weapon_damage_definition(card)
    from .fatal_damage_secrets import validate_definition as validate_fatal_secret_definition
    validate_fatal_secret_definition(card)
    from .shield_durability import validate_definition as validate_shield_hit_definition
    validate_shield_hit_definition(card)
    from .nature_damage_replacements import validate_definition as validate_nature_damage_definition
    validate_nature_damage_definition(card)
    from .blight_damage_replacement import validate_definition as validate_blight_definition
    validate_blight_definition(card)
    from .hero_powers import validate_use_aura_definition
    validate_use_aura_definition(card)
    from .cleave import validate_definition as validate_cleave_definition
    validate_cleave_definition(card)
    if card.spell_damage and card.kind not in (CardType.MINION, CardType.HERO):
        raise ValueError('Only in-play characters can provide spell damage')


def _targets_and_triggers(card):
    if card.targeting is not None:
        if not isinstance(card.targeting, TargetSpec):
            raise ValueError('targeting must be a TargetSpec')
        card.targeting.__post_init__()
        if card.requires_target:
            raise ValueError('Use targeting or requires_target, not both')
    for field in ("on_play", "battlecry", "combo", "deathrattle", "on_launch", "on_awaken", "on_discard", "on_destroyed"):
        value = getattr(card, field)
        if value is not None:
            _name(value, f"card {card.id} {field}")
    if type(card.stored_deathrattle) is not bool:
        raise ValueError('Stored Deathrattle permission requires bool')
    if card.stored_deathrattle and (card.kind != CardType.MINION or not card.hand_playable or
            card.deathrattle is None or card.on_discard is not None or card.on_destroyed is not None or card.starship_for):
        raise ValueError('Stored Deathrattle requires an independent physical native minion declaration')
    if not isinstance(card.triggers, tuple):
        raise ValueError(f"card {card.id} triggers must be a tuple")
    for trigger in (*card.triggers, *card.dormant_triggers):
        if not isinstance(trigger, TriggerSpec):
            raise ValueError(f"card {card.id} triggers must contain TriggerSpec values")
        _name(trigger.event, "trigger event")
        _name(trigger.behavior_id, "trigger behavior_id")
        trigger.__post_init__()
        if trigger.end_turn is not None and card.kind not in (CardType.MINION,CardType.WEAPON,CardType.LOCATION,CardType.HERO_POWER,CardType.HERO):
            raise ValueError('Classified end-turn declarations require supported trigger carriers')
    from .stat_relations import validate_definition as validate_stat_relation_definition
    validate_stat_relation_definition(card)
    from .stat_auras import validate_definition as validate_stat_aura_definition
    validate_stat_aura_definition(card)
    if card.deathrattle is not None and card.kind not in (CardType.MINION, CardType.WEAPON, CardType.LOCATION, CardType.HERO):
        raise ValueError('Only minions, weapons and locations support deathrattles')
    if card.triggers and card.kind not in (CardType.MINION, CardType.WEAPON, CardType.LOCATION, CardType.HERO_POWER, CardType.HERO):
        raise ValueError('This card type cannot carry event triggers')
