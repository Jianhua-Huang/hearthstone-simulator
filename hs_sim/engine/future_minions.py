"""Return original board entities at the second subsequent turn start."""
from dataclasses import dataclass

from .effects import Effect, _integer, _player
from .errors import ResolutionError
from .model import CardType, Zone
from .nondeath_removal import RemoveFromGame, remove_from_game
from .sacrifice import MinionReference
from .temporary_deck_hands import start_window


@dataclass(frozen=True)
class SendOtherMinionsFuture(Effect):
    player_id: int
    source_id: int

    def __post_init__(self):
        _player(self.player_id)
        _integer(self.source_id, 'time travel source', 1)


@dataclass(frozen=True)
class FutureMinion:
    entity_id: int
    card_id: str
    controller: int
    zone_epoch: int
    due_turn: int
    source_id: int

    def __post_init__(self):
        _player(self.controller)
        for value in (self.entity_id, self.zone_epoch, self.source_id):
            _integer(value, 'time travel allocation', 1)
        _integer(self.due_turn, 'time travel due turn', 3)
        if self.entity_id == self.source_id or type(self.card_id) is not str or not self.card_id:
            raise ValueError('Expected a different original minion for time travel')

    def receipt(self):
        return (self.entity_id, self.card_id, self.controller, self.zone_epoch, self.due_turn, self.source_id)


@dataclass(frozen=True)
class ReturnFutureMinions(Effect):
    pass


def send(r, effect):
    effect.__post_init__()
    source = r.state.entities.get(effect.source_id)
    if source is None or source.kind != CardType.MINION:
        raise ResolutionError('Time travel requires a minion source')
    targets = tuple(MinionReference.capture(e) for pid in (effect.player_id, 3-effect.player_id)
                    for i in r.player(pid).board for e in (r.state.entities[i],)
                    if i != source.id and e.kind == CardType.MINION and e.active and not e.doomed and e.health > 0)
    if not targets:
        return ()
    remove_from_game(r, RemoveFromGame(targets, source.id))
    group = tuple(FutureMinion(t.entity_id, t.card_id, t.player_id, t.zone_epoch + 1, r.state.turn + 2, source.id)
                  for t in targets)
    r.state.future_minions.extend(group)
    r.emit('minions_sent_forward', source_id=source.id, player_id=effect.player_id,
           entries=tuple(row.receipt() for row in group), _capture=False)
    return ()


def due(state):
    return bool(state.future_minions and state.future_minions[0].due_turn == state.turn and start_window(state))


def restore(r, effect):
    if not due(r.state):
        raise ResolutionError('No time-travelling minion is due at this turn start')
    row = r.state.future_minions.pop(0)
    entity = original(r.state, row)
    room = len(r.player(row.controller).board) < r.rules.max_board
    r.emit('minion_time_resolved', target_id=entity.id, player_id=row.controller,
           source_id=row.source_id, returned=room, _capture=False)
    work = []
    if room:
        r.move(entity, Zone.BOARD)
        entity.attacks_this_turn = 0
        entity.old_god_free_used = False
        r.refresh_auras()
        from .colossal import enter_minion
        work.extend(enter_minion(r, entity, 'summon'))
    if due(r.state):
        work.append(ReturnFutureMinions())
    return tuple(work)


def original(state, row):
    entity = state.entities.get(row.entity_id)
    if (entity is None or entity.kind != CardType.MINION or entity.zone != Zone.SETASIDE or
            (entity.card_id, entity.controller, entity.zone_epoch) != (row.card_id, row.controller, row.zone_epoch)):
        raise ValueError('Time travel lost the original set-aside minion')
    return entity


def validate_boundary(game):
    from .hero_health_history import effective_events
    from .nondeath_removal import removal_result

    state = game._state
    pending = state.future_minions
    if not pending and not any(e.kind in ('minions_sent_forward', 'minion_time_resolved') for e in game._events):
        return
    expected = []
    for event in effective_events(game._events):
        if event.kind not in ('minions_sent_forward', 'minion_time_resolved'):
            continue
        turn = next((t.turn for t in reversed(state.owner_turn_history) if t.start_event < event.sequence), None)
        if turn is None:
            raise ValueError('Time travel must belong to an actual turn')
        if event.kind == 'minions_sent_forward':
            if event.sequence < 2:
                raise ValueError('Time travel requires the original removal')
            removal = game._events[event.sequence - 2]
            rows = tuple(FutureMinion(*entry) for entry in dict(event.data)['entries'])
            removed = tuple((x.entity_id, x.controller, Zone.BOARD.value, x.card_id) for x in rows)
            if (not rows or removal.source_id != event.source_id or removal.action != event.action
                    or removal_result(removal) != (removed, False) or event.source_id not in state.entities
                    or any(x.source_id != event.source_id or x.due_turn != turn + 2 for x in rows)):
                raise ValueError('Time travel lost its original removal or return turn')
            expected.extend(rows)
        else:
            if not expected:
                raise ValueError('Time travel returned an unrecorded minion')
            row = expected.pop(0)
            if (row.entity_id, row.source_id, row.controller, row.due_turn) != (
                    event.target_id, event.source_id, event.player_id, turn):
                raise ValueError('Time travel returns must follow the original order and turn')
    if expected != pending or len({x.entity_id for x in pending}) != len(pending):
        raise ValueError('Time travel changed its pending group')
    for row in pending:
        original(state, row)
        if row.due_turn < state.turn or (
                row.due_turn == state.turn and state.status == 'playing' and not start_window(state)):
            raise ValueError('Time travel lost its return window')


def register(mechanics):
    mechanics.register(SendOtherMinionsFuture, send)
    mechanics.register(ReturnFutureMinions, restore)
