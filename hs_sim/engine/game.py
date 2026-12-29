"""Public match API. All accepted actions commit at a stable resolution boundary."""
from __future__ import annotations
from .hand_capacity import hand_capacity
from .turn_clocks import AdvanceTurnTime, history_action_to_dict

from .runtime_copy import deepcopy
from dataclasses import asdict, dataclass
import random
from itertools import combinations
from math import comb

from .actions import UseMinionAbility, Action, Attack, EndTurn, PlayCard, UseHeroPower, UseLocation, UseHandAction, LaunchStarship, SelectChoice, action_from_dict, action_to_dict
from .errors import IllegalAction, ResolutionError, ResolutionLimitExceeded, SnapshotError
from .runtime import RuntimeMode
from .continuations import FrameCodec
from .choices import resume_choice
from .construction import MatchSetup, validate_setup
from .pools import GenerationContext
from .opening import BeginGame
from .model import CardType, Event, GameState, Keyword, OpeningState, PlayerState, Resource, TargetMode, Zone
from .costs import quote_cost, payment_error
from .resources import refresh_mana
from .registry import Registry
from .resolver import BeginAttack, EndTurnPhase, Mechanics, PlayFromHand, Resolution, default_mechanics
from .rules import Ruleset
from .combat import attack_error
from .targeting import legal_target_ids, target_choices, target_error
from .hero_powers import ActivateHeroPower, use_error
from .starships import ActivateStarship, construction, launch_error
from .minion_abilities import ActivateMinionAbility, ability_error, ability_definition, remaining_abilities, specification as minion_specification
from .locations import ActivateLocation, location_error
from .play_history import play_definition
from .hand_actions import ActivateHandAction, hand_action_error, quote_hand_action, specification, specifications
from .serialization import canonical_hash, event_to_dict
from .actions import UseInteractable, Concede
from .interactables import ActivateInteractable, use_error as interactable_error


@dataclass(frozen=True)
class PlayerSetup:
    hero_card_id: str
    deck: tuple[str, ...] = ()
    hand: tuple[str, ...] = ()
    board: tuple[str, ...] = ()
    max_mana: int = 0
    mana: int = 0
    armor: int = 0
    weapon_card_id: str | None = None
    hero_power_card_id: str | None = None
    mana_cap: int | None = None
    temporary_mana: int = 0
    overload_owed: int = 0
    overload_locked: int = 0
    corpses: int = 0
    additional_hero_power_card_ids: tuple[str, ...] = ()
    hand_cap: int | None = None

    def __post_init__(self):
        if not isinstance(self.hero_card_id, str) or not self.hero_card_id:
            raise ValueError('hero_card_id must be a nonempty string')
        for field in ('weapon_card_id', 'hero_power_card_id'):
            value = getattr(self, field)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f'{field} must be a nonempty definition ID or None')
        for field in ('deck', 'hand', 'board', 'additional_hero_power_card_ids'):
            items = getattr(self, field)
            if not isinstance(items, tuple) or any(not isinstance(i, str) or not i for i in items):
                raise ValueError(f'{field} must be a tuple of definition IDs')
        for field in ('max_mana', 'mana', 'armor', 'temporary_mana', 'overload_owed', 'overload_locked', 'corpses'):
            if type(getattr(self, field)) is not int or getattr(self, field) < 0:
                raise ValueError(f'{field} must be a nonnegative integer')
        if self.mana_cap is not None and (type(self.mana_cap) is not int or self.mana_cap < 0):
            raise ValueError('mana_cap must be a nonnegative integer or None')
        if self.hand_cap is not None and (type(self.hand_cap) is not int or self.hand_cap < 1):
            raise ValueError('hand_cap must be a positive integer or None')
        if self.mana > max(0, self.max_mana - self.overload_locked + self.temporary_mana):
            raise ValueError('Starting mana exceeds available accounts')


@dataclass(frozen=True)
class Scenario:
    players: tuple[PlayerSetup, PlayerSetup]
    active_player: int = 1
    seed: int = 0
    name: str = 'scenario'
    generation_context: GenerationContext | None = None
    board_id: int | None = None

    def __post_init__(self):
        from .game_boards import validate_board_id
        validate_board_id(self.board_id)
        if not isinstance(self.players, tuple) or len(self.players) != 2 or any(not isinstance(p, PlayerSetup) for p in self.players):
            raise ValueError('Scenario requires exactly two PlayerSetup objects')
        if type(self.active_player) is not int or self.active_player not in (1, 2):
            raise ValueError('active_player must be 1 or 2')
        if type(self.seed) is not int or not isinstance(self.name, str):
            raise ValueError('Invalid scenario seed or name')
        if self.generation_context is not None:
            if type(self.generation_context) is not GenerationContext:
                raise ValueError('Expected GenerationContext')
            self.generation_context.__post_init__()

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, value):
        if not isinstance(value, dict) or set(value) - {'players', 'active_player', 'seed', 'name', 'generation_context', 'board_id'}:
            raise ValueError('Invalid scenario fields')
        value = dict(value)
        if value.get('generation_context') is not None:
            value['generation_context'] = GenerationContext.from_dict(value['generation_context'])
        players = value.pop('players', None)
        if not isinstance(players, list) or len(players) != 2:
            raise ValueError('Scenario JSON requires a two-player array')
        result = []
        for row in players:
            if not isinstance(row, dict):
                raise ValueError('Player setup must be an object')
            row = dict(row)
            for field in ('deck', 'hand', 'board', 'additional_hero_power_card_ids'):
                if field in row:
                    if not isinstance(row[field], list):
                        raise ValueError(f'{field} must be an array')
                    row[field] = tuple(row[field])
            result.append(PlayerSetup(**row))
        return cls(players=tuple(result), **value)


@dataclass(frozen=True)
class ActionResult:
    """Accepted events; the optional per-action digest is collected in debug."""
    events: tuple[Event, ...]
    state_hash: str | None


class Game:
    """Owns state, deterministic RNG, and a versioned mechanism set.

    Use the factory methods. A Game is single-threaded; independent clones can
    be explored in parallel. Callback closures must be deterministic and pure.
    """
    def __init__(self):
        # Host-side diagnostics, not a rule or part of saved match identity.
        self._runtime_mode = RuntimeMode.RELEASE
        self._debug_trace = None
        self._debug_records = None
        self.debug_log_failures = 0
        self._resolving = False
        self._frame = None
        self._frame_encoding = None
        self._match_setup = None
        self._generation_context = None
        self._information = None
        self._rewind = None
        self._observation_cache = None

    @property
    def runtime_mode(self):
        return self._runtime_mode

    @runtime_mode.setter
    def runtime_mode(self, value):
        self._require_boundary()
        self._runtime_mode = RuntimeMode(value)
        self._frame_encoding = None

    @property
    def runtime_audits(self):
        """Compatibility alias; prefer runtime_mode for new callers."""
        return self._runtime_mode is RuntimeMode.DEBUG

    @runtime_audits.setter
    def runtime_audits(self, enabled):
        if type(enabled) is not bool:
            raise ValueError('runtime_audits must be a boolean')
        self.runtime_mode = RuntimeMode.DEBUG if enabled else RuntimeMode.RELEASE

    @property
    def debug_records(self):
        """Detached recent host diagnostics, never included in player output."""
        return tuple(deepcopy(self._debug_records)) if self._debug_records is not None else ()

    def _require_boundary(self):
        if self._resolving:
            raise ResolutionError('This operation requires a completed action boundary')

    @classmethod
    def from_scenario(cls, scenario: Scenario, registry: Registry,
                      ruleset: Ruleset | None = None, mechanics: Mechanics | None = None,
                      *, mode: RuntimeMode | str = RuntimeMode.RELEASE):
        if not isinstance(scenario, Scenario):
            raise ValueError('Expected a Scenario')
        if ruleset is not None and type(ruleset) is not Ruleset:
            raise ValueError('Custom Ruleset subclasses cannot be restored; use a supported Ruleset')
        game = cls()
        game.runtime_mode = mode
        game._generation_context = scenario.generation_context
        game.registry = registry
        game.ruleset = ruleset or Ruleset()
        game.mechanics = (mechanics or default_mechanics()).freeze()
        game._registry_fingerprint = registry.freeze_and_fingerprint()
        game._rng = random.Random(scenario.seed)
        game._state = GameState(players={i: PlayerState(i, 0) for i in (1, 2)}, entities={},
            active_player=scenario.active_player, board_id=scenario.board_id)
        if game._generation_context is not None and game._generation_context.starting_decks is not None:
            for player_id, cards in enumerate(game._generation_context.starting_decks, 1):
                game._state.players[player_id].original_deck = cards
        game._events = []
        game._history = []
        resolution = Resolution(game)
        for player_id, setup in enumerate(scenario.players, 1):
            definition = registry.card(setup.hero_card_id)
            if definition.kind != CardType.HERO:
                raise ValueError('Hero setup requires a hero definition')
            hero = resolution.create_entity(player_id, setup.hero_card_id, Zone.HERO, ready=True)
            hero.armor = setup.armor
            player = game._state.players[player_id]
            player.hand_cap = setup.hand_cap
            if len(setup.hand) > hand_capacity(player, game.ruleset):
                raise ValueError('Initial hand exceeds player capacity')
            player.mana, player.max_mana = setup.mana, setup.max_mana
            player.mana_cap = game.ruleset.max_mana if setup.mana_cap is None else setup.mana_cap
            player.temporary_mana = setup.temporary_mana
            player.overload_owed, player.overload_locked = setup.overload_owed, setup.overload_locked
            player.mana_spent = max(0, setup.max_mana - setup.overload_locked + setup.temporary_mana - setup.mana)
            player.resources[Resource.CORPSES] = setup.corpses
            refresh_mana(player)
            for field, kind, zone in (('weapon_card_id', CardType.WEAPON, Zone.WEAPON),
                                      ('hero_power_card_id', CardType.HERO_POWER, Zone.HERO_POWER)):
                card_id = getattr(setup, field)
                if card_id is not None:
                    if registry.card(card_id).kind != kind:
                        raise ValueError(f'{field} requires a {kind} definition')
                    resolution.create_entity(player_id, card_id, zone, ready=True, hand_entry_reason='scenario')
                    if kind == CardType.HERO_POWER:
                        player.starting_hero_power_card_id = card_id
            for card_id in setup.additional_hero_power_card_ids:
                resolution.create_entity(player_id, card_id, Zone.HERO_POWER, additional_hero_power=True)
            for zone in (Zone.DECK, Zone.HAND, Zone.BOARD):
                for card_id in getattr(setup, zone.value):
                    definition = registry.card(card_id)
                    if definition.choice_only:
                        raise ResolutionError('Choice-only definitions cannot become physical cards')
                    if not definition.hand_playable or (zone == Zone.BOARD and definition.kind not in (CardType.MINION, CardType.LOCATION)):
                        raise ValueError(f'Invalid {definition.kind} in setup {zone}')
                    resolution.create_entity(player_id, card_id, zone, ready=True, hand_entry_reason='scenario')
        from .herald import initialize_bindings as initialize_herald_bindings
        initialize_herald_bindings(game._state)
        from .shatter import settle_hands
        settle_hands(resolution, initial=True)
        resolution.refresh_auras()
        from .invoke import synchronize as synchronize_galakrond
        synchronize_galakrond(game._state, registry)
        from .information import Information
        game._information = Information()
        from .mana_ranks import synchronize as synchronize_mana_ranks
        synchronize_mana_ranks(resolution)
        from .unidentified import synchronize as synchronize_unidentified
        synchronize_unidentified(resolution)
        game._information.sync(game)
        from .owner_turns import start_owner_turn
        start_owner_turn(game._state, len(game._events), origin='scenario')
        from .dormancy import capture_board_full
        initial_conditions = Resolution(game)
        from .hand_parity import synchronize as synchronize_hand_parity
        from .live_hand_spells import settle as settle_live_hand_spells
        settle_live_hand_spells(initial_conditions)
        synchronize_hand_parity(initial_conditions, initial=True)
        initial_work = [*initial_conditions._captured, *capture_board_full(initial_conditions)]
        initial_conditions._captured.clear()
        if initial_work:
            initial_conditions.run(initial_work)
        game._assert_stable()
        game._origin = game.snapshot()
        return game

    @classmethod
    def from_decks(cls, setup: MatchSetup, registry: Registry,
                   ruleset: Ruleset | None = None, mechanics: Mechanics | None = None,
                   *, mode: RuntimeMode | str = RuntimeMode.RELEASE):
        ruleset = ruleset or Ruleset()
        validate_setup(setup, registry, ruleset)
        scenario = Scenario(tuple(PlayerSetup(deck.hero_card_id, deck=deck.cards,
                            hero_power_card_id=deck.hero_power_card_id) for deck in setup.decks), seed=setup.seed,
                            board_id=setup.board_id, generation_context=GenerationContext(setup.policy.target_id, setup.policy.mode,
                                tuple(deck.cards for deck in setup.decks)))
        game = cls.from_scenario(scenario, registry, ruleset, mechanics, mode=mode)
        # The scenario used to construct physical entities is not a real
        # constructed turn. Opening can suspend or end before StartFirstTurn.
        game._state.owner_turn_history.clear()
        game._match_setup = setup
        from .opening_turn_order import choose as choose_turn_order,publish as publish_turn_order
        first,turn_order_proof = choose_turn_order(game)
        game._state.active_player = first
        game._state.opening = OpeningState(first, original_entities=tuple(tuple(p.deck) for p in game._state.players.values()))
        for player_id, deck in enumerate(setup.decks, 1):
            player = game._state.players[player_id]
            player.deck_class, player.runes, player.original_deck = deck.card_class, deck.runes, deck.cards
            from .sideboards import SideboardState
            player.sideboards = tuple(SideboardState(b.source_card_id, b.cards) for b in deck.sideboards)
        game._resolving = True
        try:
            resolution=Resolution(game)
            publish_turn_order(resolution,turn_order_proof)
            resolution.run([BeginGame()])
            game._information.sync(game)
            game._assert_stable()
        except Exception as exc:
            if isinstance(exc, ResolutionError):
                raise
            raise ResolutionError(f'Opening failed before a game was returned: {exc}') from exc
        finally:
            game._resolving = False
        game._origin = game.snapshot()
        return game

    @property
    def state(self):
        return deepcopy(self._state)

    @property
    def events(self):
        return tuple(deepcopy(self._events))

    @property
    def history(self):
        return deepcopy(self._history)

    @property
    def origin(self):
        return deepcopy(self._origin)

    def observe(self, viewer):
        """Detached player DTO; excludes engine IDs, RNG, frames and private data.

        The trusted host binds viewer to its authenticated seat. Passing a Game
        itself to an untrusted agent still exposes its omniscient host APIs.
        """
        return self._observed(viewer)[0]

    def _observed(self, viewer, *, revision=False):
        """Detached observation, plus its player-visible revision on request.

        Release reuses both for repeated queries of an unchanged committed
        boundary (observation is boundary-only; a resolving transaction
        cannot reach it). Every commit installs new state/ledger objects, so
        the identity key cannot survive an action. Debug always recomputes.
        Each call still returns an independent copy. Hosts that edit a live
        state in place must use debug or call _invalidate_observations().
        """
        self._require_boundary()
        from .information import player_id
        from .runtime_queries import query_materials
        # bool and float keys can alias integer seats in a Python dictionary.
        viewer = player_id(viewer)
        key = None
        if not self.runtime_audits:
            key = (self._state, self._information, self._frame, self._rewind,
                   len(self._events), self._state.action_number)
            cache = self._observation_cache
            if (cache is not None and all(a is b for a, b in zip(cache[0][:4], key[:4]))
                    and cache[0][4:] == key[4:]):
                row = cache[1].get(viewer)
                if row is not None:
                    observation, digest = row
                    if revision and digest is None:
                        digest = canonical_hash(observation)
                        cache[1][viewer] = (observation, digest)
                    return deepcopy(observation), digest
            else:
                cache = self._observation_cache = (key, {})
        with query_materials(self):
            # The ledger builds this view privately; only detached copies leave.
            observation = self._information.observe(self, viewer)
        digest = canonical_hash(observation) if revision else None
        if key is not None:
            # Committed boundaries are never edited by the engine; the key only
            # matches while this exact state/ledger is current.
            cache[1][viewer] = (observation, digest)
        return deepcopy(observation), digest

    def _invalidate_observations(self):
        self._observation_cache = None

    def for_player(self, viewer):
        """Bind a trusted host-selected seat to the restricted JSON command API."""
        from .player_api import PlayerPort
        self._require_boundary()
        return PlayerPort(self, viewer)

    def player_events(self, viewer, *, after=0):
        """Event-time filtered log, with a viewer-local contiguous cursor."""
        from .information import player_id
        self._require_boundary()
        player_id(viewer)
        events = self._information.players[viewer].events
        if type(after) is not int or not 0 <= after <= len(events):
            raise ValueError('Invalid player event cursor')
        return deepcopy(events[after:])

    def clone(self):
        return self._clone()

    def _clone(self, *, transfer_proofs=False):
        self._require_boundary()
        from .continuations import native_work_ownership
        transfer_proofs = transfer_proofs and native_work_ownership(self.mechanics)
        result = type(self)()
        result._runtime_mode = self._runtime_mode
        result.registry, result.ruleset, result.mechanics = self.registry, self.ruleset, self.mechanics
        result._registry_fingerprint = self._registry_fingerprint
        # Release transactions share proven deeply immutable native records
        # (history/proof rows) with the committed state; every mutable
        # container, entity and player stays independent. Debug copies all.
        release = transfer_proofs and not self.runtime_audits
        if release:
            from .runtime_copy import release_copy
            result._state = release_copy(self._state)
        else:
            result._state = deepcopy(self._state)
        result._frame = (FrameCodec(self.mechanics, self.registry).copy_owned_runtime(self._frame)
                         if transfer_proofs and self._frame is not None else deepcopy(self._frame))
        if self._frame_encoding is not None and self._frame_encoding[0] is self._frame:
            result._frame_encoding = (result._frame, self._frame_encoding[1])
        result._match_setup = self._match_setup
        result._generation_context = self._generation_context
        result._information = (self._information.fork() if release
                                else deepcopy(self._information))
        result._rewind = release_copy(self._rewind) if release else deepcopy(self._rewind)
        result._rng = random.Random()
        result._rng.setstate(self._rng.getstate())
        # Native execution only appends to these logs. Old entries and replay
        # origin stay private and read-only; callbacks/public exports detach.
        result._events = list(self._events) if transfer_proofs else deepcopy(self._events)
        result._history = list(self._history) if transfer_proofs else deepcopy(self._history)
        result._origin = self._origin if transfer_proofs else deepcopy(self._origin)
        return result

    def _encoded_frame(self):
        if self._frame is None:
            self._frame_encoding = None
            return None
        cached = self._frame_encoding
        if self.runtime_audits or cached is None or cached[0] is not self._frame:
            wire = FrameCodec(self.mechanics, self.registry).encode_runtime(self._frame, readonly=True)
            self._frame_encoding = (self._frame, wire)
        return self._frame_encoding[1]

    def _hash_payload(self, *, readonly=False):
        from .match_snapshot import hash_payload
        return hash_payload(self, readonly=readonly)

    def state_hash(self):
        return canonical_hash(self._hash_payload(readonly=True))

    def audit(self):
        """Run the complete diagnostic audit without modifying this match."""
        self.clone()._assert_stable()

    def snapshot(self):
        from .match_snapshot import export_snapshot
        return export_snapshot(self)

    @classmethod
    def from_snapshot(cls, snapshot: dict, registry: Registry, mechanics: Mechanics | None = None,
                      *, mode: RuntimeMode | str = RuntimeMode.RELEASE):
        try:
            from .match_snapshot import restore_snapshot
            return restore_snapshot(cls, snapshot, registry, mechanics, mode)
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError) as exc:
            raise SnapshotError(f'Invalid snapshot: {exc}') from exc

    def _assert_stable(self):
        from .match_audit import assert_stable
        assert_stable(self)

    def validate(self, action: Action):
        from .runtime_queries import query_materials
        with query_materials(self):
            return self._validate_with_queries(action)

    def _validate_with_queries(self, action: Action):
        if type(action) is AdvanceTurnTime:
            from .turn_clocks import validate_input
            return validate_input(self, action)
        if type(action) is PlayCard:
            from .hand_admission import root_target_contract
            return self._validate_action(action, play_target_definition=root_target_contract(self, action))
        return self._validate_action(action)

    def _validate_action(self, action: Action, *, play_target_definition=None):
        self._require_boundary()
        # The codecs also reject boolean IDs, unknown fields and malformed values.
        try:
            action = action_from_dict(action_to_dict(action))
        except (ValueError, TypeError) as exc:
            raise IllegalAction(str(exc)) from exc
        return self._check_action_rules(action, play_target_definition=play_target_definition)

    def _check_action_rules(self, action, *, play_target_definition=None, context=None):
        """Shared legality after strict external decoding or native construction."""
        state = self._state
        if state.status != 'playing':
            raise IllegalAction('The game has ended')
        if type(action) is Concede:
            return
        choice = state.pending_choice
        if choice is not None:
            if not isinstance(action, SelectChoice):
                raise IllegalAction('A pending choice must be resolved first')
            if action.player_id != choice.player_id or action.choice_id != choice.id:
                raise IllegalAction('Wrong choice owner or stale choice ID')
            if (set(action.option_ids) - {o.id for o in choice.options} or
                    not choice.min_count <= len(action.option_ids) <= choice.max_count):
                raise IllegalAction('Invalid choice options or selection count')
            return
        if isinstance(action, SelectChoice):
            raise IllegalAction('There is no pending choice')
        if state.opening is not None and state.opening.stage != 'complete':
            raise IllegalAction('The opening must finish before normal actions')
        if action.player_id != state.active_player:
            raise IllegalAction('It is not this player\'s turn')
        player = state.players[action.player_id]
        if context is None:
            from .player_api import context_factory
            context = context_factory(self, player.id)
        if isinstance(action, EndTurn):
            return
        if isinstance(action, UseInteractable):
            if reason := interactable_error(state, self.registry, player.id,
                    action.entity_id, action.card_entity_id):
                raise IllegalAction(reason)
            return
        if isinstance(action, UseMinionAbility):
            reason = ability_error(state, self.registry, self.ruleset, player.id, action.entity_id,
                                   action.ability_id, action.target_id, context_factory=context)
            if reason is not None:
                raise IllegalAction(reason)
            return
        if isinstance(action, UseLocation):
            reason = location_error(state, self.registry, self.ruleset, player.id, action.entity_id, context_factory=context)
            if reason is None:
                source = state.entities[action.entity_id]
                reason = target_error(state, self.registry, source, self.registry.card(source.card_id), action.target_id, context_factory=context)
            if reason is not None:
                raise IllegalAction(reason)
            return
        if isinstance(action, LaunchStarship):
            if reason := launch_error(state, player.id, action.entity_id):
                raise IllegalAction(reason)
            return
        if isinstance(action, UseHandAction):
            if action.entity_id not in player.hand:
                raise IllegalAction('Hand action requires an owned hand card')
            source = state.entities[action.entity_id]
            reason = hand_action_error(state, self.registry, player, source, action.action_id, context_factory=context)
            if reason is not None:
                raise IllegalAction(reason)
            return
        if isinstance(action, UseHeroPower):
            if action.entity_id not in player.hero_power_ids:
                raise IllegalAction('This is not the current hero power')
            source = state.entities[action.entity_id]
            from .choose_one import selection_error, effective
            definition = self.registry.card(source.card_id)
            reason = selection_error(state,definition,player.id,action.branch_id,self.ruleset,entity=source)
            if reason is None:
                reason = use_error(state, self.registry, self.ruleset, player, source, context_factory=context, branch_id=action.branch_id)
            if reason is None:
                reason = target_error(state, self.registry, source, effective(definition,action.branch_id), action.target_id, context_factory=context)
            if reason is not None:
                raise IllegalAction(reason)
            return
        if isinstance(action, PlayCard):
            from .hand_admission import validate_hand_play
            return validate_hand_play(state, self.registry, self.ruleset, action,
                context=context, play_target_definition=play_target_definition)
        if isinstance(action, Attack):
            reason = attack_error(state, action.attacker_id, action.defender_id, player.id, registry=self.registry)
            if reason is not None:
                raise IllegalAction(reason)
            return
        raise IllegalAction('Unsupported action')

    def quote_cost(self, entity_id):
        """Immutable current price for an active hand card or current hero power."""
        self._require_boundary()
        player = self._state.players[self._state.active_player]
        if type(entity_id) is not int or (entity_id not in player.hand and entity_id not in player.hero_power_ids):
            raise IllegalAction('Cost query requires an active hand card or hero power')
        return quote_cost(self._state, self.registry, self._state.entities[entity_id])

    def quote_hand_action(self, entity_id, action_id):
        self._require_boundary()
        player = self._state.players[self._state.active_player]
        if type(entity_id) is not int or entity_id not in player.hand or type(action_id) is not str:
            raise IllegalAction('Hand price query requires an active hand card and action ID')
        source = self._state.entities[entity_id]
        spec = specification(self.registry, source, action_id)
        if spec is None:
            raise IllegalAction('This card has no such hand action')
        return quote_hand_action(self._state, self.registry, source, spec)

    def legal_targets(self, entity_id, *, branch_id=None):
        """Selectable IDs for an active hand card, hero power or location.

        This does not assert affordability or board space. None choices are
        represented by legal_actions according to the card's target mode.
        """
        self._require_boundary()
        player = self._state.players[self._state.active_player]
        locations = [i for i in player.board if self._state.entities[i].kind == CardType.LOCATION]
        if type(entity_id) is not int or (entity_id not in player.hand and entity_id not in player.hero_power_ids and entity_id not in locations):
            raise IllegalAction('Target query requires an active hand card, hero power or location')
        source = self._state.entities[entity_id]
        from .player_api import context_factory
        definition = self.registry.card(source.card_id)
        from .choose_one import effective, branches
        if branch_id not in branches(self._state,definition,player.id,entity=source):
            raise IllegalAction('Choose a currently available branch before querying targets')
        return legal_target_ids(self._state, self.registry, source,
                                play_definition(self._state, self.registry, source,branch_id=branch_id) if source.zone == Zone.HAND else effective(definition,branch_id),
                                context_factory=context_factory(self, player.id))

    def legal_ability_targets(self, entity_id, ability_id):
        self._require_boundary()
        player = self._state.players[self._state.active_player]
        if type(entity_id) is not int or entity_id not in player.board:
            raise IllegalAction('Ability target query requires a controlled board minion')
        source = self._state.entities[entity_id]
        ability = minion_specification(source, ability_id)
        if ability is None:
            raise IllegalAction('Missing or exhausted minion ability')
        from .player_api import context_factory
        return legal_target_ids(self._state, self.registry, source,
            ability_definition(self.registry, source, ability.activation),
            context_factory=context_factory(self, player.id))

    def legal_actions(self):
        from .runtime_queries import query_materials
        with query_materials(self):
            return self._legal_actions_with_queries()

    def _legal_actions_with_queries(self):
        self._require_boundary()
        if self._state.status != 'playing':
            return ()
        state, result = self._state, [Concede(1), Concede(2)]
        if state.pending_choice is not None:
            choice = state.pending_choice
            count = sum(comb(len(choice.options), n) for n in range(choice.min_count, choice.max_count + 1))
            if count > self.ruleset.max_choice_combinations:
                raise ResolutionLimitExceeded('Choice action enumeration exceeds combination limit; submit a selection directly')
            return (*result, *tuple(SelectChoice(choice.player_id, choice.id, ids)
                         for n in range(choice.min_count, choice.max_count + 1)
                         for ids in combinations(tuple(o.id for o in choice.options), n)))
        player = state.players[state.active_player]
        enemy = state.players[3 - player.id]
        from .player_api import context_factory
        context = context_factory(self, player.id)

        # These candidates have just run their typed constructors in this
        # query. Public validate/apply and custom hosts retain strict decoding.
        def validate_candidate(candidate):
            if type(self) is not Game or self.runtime_audits:
                return self.validate(candidate)
            definition = None
            if type(candidate) is PlayCard:
                from .hand_admission import root_target_contract
                definition = root_target_contract(self, candidate)
            return self._check_action_rules(candidate, play_target_definition=definition, context=context)

        for entity_id in player.hand:
            source = state.entities[entity_id]
            for spec in specifications(self.registry, source):
                candidate = UseHandAction(player.id, entity_id, spec.id)
                try:
                    validate_candidate(candidate)
                except IllegalAction:
                    continue
                result.append(candidate)
            from .hand_admission import hand_plays
            result.extend(hand_plays(self, source, validator=validate_candidate, context=context))
        for entity_id in player.hero_power_ids:
            source = state.entities[entity_id]
            from .choose_one import branches, effective
            definition = self.registry.card(source.card_id)
            for branch_id in branches(state,definition,player.id,entity=state.entities[entity_id]):
                for target in target_choices(state, self.registry, source, effective(definition,branch_id), context_factory=context):
                    candidate = UseHeroPower(player.id, source.id, target, branch_id)
                    try:
                        validate_candidate(candidate)
                    except IllegalAction:
                        continue
                    result.append(candidate)
        for entity_id in player.board:
            source = state.entities[entity_id]
            if source.kind != CardType.LOCATION:
                continue
            for target in target_choices(state, self.registry, source, self.registry.card(source.card_id), context_factory=context):
                candidate = UseLocation(player.id, source.id, target)
                try:
                    validate_candidate(candidate)
                except IllegalAction:
                    continue
                result.append(candidate)
        for entity_id in player.board:
            source = state.entities[entity_id]
            for ability in remaining_abilities(source):
                spec = ability.activation
                for target in target_choices(state, self.registry, source,
                        ability_definition(self.registry, source, spec), context_factory=context):
                    candidate = UseMinionAbility(player.id, source.id, spec.id, target)
                    try:
                        validate_candidate(candidate)
                    except IllegalAction:
                        continue
                    result.append(candidate)
        for entity_id in player.board:
            if not state.entities[entity_id].interactable_object:
                continue
            for card_entity_id in player.hand:
                candidate = UseInteractable(player.id, entity_id, card_entity_id)
                try:
                    validate_candidate(candidate)
                except IllegalAction:
                    continue
                result.append(candidate)
        ship = construction(state, player.id)
        if ship is not None and launch_error(state, player.id, ship.id) is None:
            result.append(LaunchStarship(player.id, ship.id))
        for attacker in [player.hero_id, *player.board]:
            for defender in [enemy.hero_id, *enemy.board]:
                candidate = Attack(player.id, attacker, defender)
                try:
                    validate_candidate(candidate)
                except IllegalAction:
                    continue
                result.append(candidate)
        from .body_player_commands import independent_play_actions
        result.extend(independent_play_actions(self))
        result.append(EndTurn(player.id))
        return tuple(result)

    def _resolve_action(self, action: Action):
        """Execute one already validated input without cloning or external history."""
        self._require_boundary()
        working = self
        trace = working._debug_trace
        if trace is not None: trace.stage('resolve')
        working._resolving = True
        if type(action) is not AdvanceTurnTime:
            working._state.action_number += 1
        if type(action) is AdvanceTurnTime:
            effect = None
        elif isinstance(action, PlayCard):
            effect = PlayFromHand(action)
        elif isinstance(action, Attack):
            effect = BeginAttack(action)
        elif isinstance(action, UseHeroPower):
            effect = ActivateHeroPower(action)
        elif isinstance(action, UseMinionAbility):
            effect = ActivateMinionAbility(action)
        elif isinstance(action, UseLocation):
            effect = ActivateLocation(action)
        elif isinstance(action, LaunchStarship):
            effect = ActivateStarship(action)
        elif isinstance(action, UseHandAction):
            effect = ActivateHandAction(action)
        elif isinstance(action, UseInteractable):
            effect = ActivateInteractable(action)
        else:
            effect = EndTurnPhase(action.player_id)
        try:
            resolution = Resolution(working)
            if type(action) is AdvanceTurnTime:
                from .turn_clocks import advance
                advance(resolution, action)
            elif type(action) is Concede:
                from .concession import concede
                concede(resolution, action.player_id)
            elif isinstance(action, SelectChoice):
                resume_choice(resolution, action)
            elif isinstance(action, (PlayCard, UseHeroPower)):
                from .rewind import start as start_rewind
                resolution.run(start_rewind(working, action, _resolution=resolution))
            else:
                resolution.run([effect])
            from .turn_clocks import settle_expired
            settle_expired(resolution)
            if trace is not None: trace.stage('information_sync')
            working._information.sync(working)
            if working.runtime_audits:
                if trace is not None: trace.stage('audit')
                working._assert_stable()
            elif working._frame is not None:
                from .continuations import validate_live_frame_work
                validate_live_frame_work(working)
            working._resolving = False
        except Exception as exc:
            # The transaction copy is discarded even for a broken trusted plugin.
            if isinstance(exc, ResolutionError):
                raise
            raise ResolutionError(f'Action resolution failed and was rolled back: {exc}') from exc

    def apply(self, action: Action) -> ActionResult:
        if self.runtime_audits:
            from .runtime import ActionTrace
            trace = ActionTrace(self, action)
            try:
                result = self._apply(action, trace)
            except Exception as exc:
                self._record_debug(trace, error=exc)
                raise
            self._record_debug(trace, result=result)
            return result
        return self._apply(action)

    def _record_debug(self, trace, *, result=None, error=None):
        from collections import deque
        from .runtime import DEBUG_RECORD_LIMIT, publish
        try:
            record = trace.finish(self, result=result, error=error)
            if self._debug_records is None:
                self._debug_records = deque(maxlen=DEBUG_RECORD_LIMIT)
            self._debug_records.append(record)
            publish(record)
        except Exception:
            # Diagnostic collection/output must not turn a committed action into failure.
            self.debug_log_failures += 1
        finally:
            if trace.working is not None:
                trace.working._debug_trace = None
                trace.working = None

    def _apply(self, action: Action, trace=None) -> ActionResult:
        self.validate(action)
        from .controlled_turns import validate_external,drive
        validate_external(self,action)
        if trace is not None: trace.stage('clone')
        # Diagnostic proof states are private read-only captures. The working
        # transaction owns every writable state; public clone stays detached.
        working=self._clone(transfer_proofs=True) if type(self) is Game else self.clone()
        if trace is not None:
            trace.working = working
            working._debug_trace = trace
        start=len(working._events)
        from .frame_materials import action_frame_materials
        from .runtime_queries import query_materials
        try:
            with action_frame_materials(working.registry, deferred=True), query_materials(working):
                working._resolve_action(action)
                if trace is not None: trace.stage('controlled_turns')
                drive(working)
                events = tuple(working._events[start:])
                digest = None
                if working.runtime_audits:
                    if trace is not None: trace.stage('state_hash')
                    digest = working.state_hash()
        except Exception as exc:
            if isinstance(exc,ResolutionError):raise
            raise ResolutionError(f'Native turn failed and was rolled back: {exc}') from exc
        if trace is not None: trace.stage('history')
        working._history.append({'action': history_action_to_dict(action), 'state_hash': digest,
                                 'events_hash': (canonical_hash([event_to_dict(e) for e in events])
                                                 if working.runtime_audits else None)})
        self._state, self._rng = working._state, working._rng
        self._events, self._history = working._events, working._history
        self._frame = working._frame
        self._frame_encoding = working._frame_encoding
        self._information = working._information
        self._rewind = working._rewind
        if trace is not None: trace.stage('result_copy')
        return ActionResult(deepcopy(events), digest)
