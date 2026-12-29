"""Publish committed events and capture reactions in their original order."""

from . import (
    stored_launch_forms,
    hand_mirrors,
    held_battlecry_forms,
    spell_mirrors,
    coin_replacements,
    prison_playback,
    hand_parity,
)
from . import counter_policies, limited_triggers, discovery_trigger_sources, hero_powers
from .errors import ResolutionError
from .lifecycle import ordered_triggers
from .model import Zone


def publish(r, event, end_turn_guard):
    """Publish before updating visible information and synchronized hand forms."""
    kind = event.kind
    r.game._events.append(event)
    from .cost_polarities import started as start_cost_polarities

    start_cost_polarities(r, event)
    from .hand_choice_followups import note_delivery, note_play, synchronize, ended

    note_delivery(r, event)
    hand_followup_work = note_play(r, event)
    synchronize(r)
    if kind == 'game_ended':
        ended(r)
        from .temporary_hands import ended as end_temporary_hands

        end_temporary_hands(r)
        from .future_hand_returns import ended as end_future_hands

        end_future_hands(r)
    if end_turn_guard is not None:
        from .end_turns import pass_guard

        pass_guard(r.state, end_turn_guard, event)
    if r.game._information is not None:
        r.game._information.record(r.game, event)
    stored_launch_forms.synchronize(r, event)
    hand_mirrors.synchronize(r, event)
    held_battlecry_forms.synchronize(r, event)
    spell_mirrors.synchronize(r, event)
    coin_replacements.synchronize(r, event)
    prison_playback.synchronize(r, event)
    hand_parity.synchronize(r)
    return hand_followup_work


def capture_listeners(r, event, *, end_turn, spellburst_candidates):
    from .end_turns import listeners, prepare

    kind, player_id, source_id = event.kind, event.player_id, event.source_id
    end_captures = {}
    if end_turn:
        if kind != 'turn_ended' or not r.ending_turn or player_id != r.state.active_player:
            raise ResolutionError('End-turn subjects require the natural ending boundary')
        end_captures, r._end_turn_finish = prepare(r, event)
    for controller, _, entity_id, player_effect in listeners(r.state):
        if player_effect is not None:
            _player_triggers(r, event, controller, entity_id, player_effect, end_captures, end_turn)
            continue
        entity = r.state.entities[entity_id]
        if entity.zone == Zone.SECRET:
            spec = r.registry.card(entity.card_id).secret
            if kind in spec.events and source_id != entity.id:
                from .secrets import CheckSecret

                r._captured.append(CheckSecret(entity.id, entity.secret_instance_id, event))
            continue
        if entity.zone == Zone.QUEST:
            progress = entity.quest_progress
            stage = r.registry.card(entity.card_id).quest.stages[progress.stage]
            from .quests import state_matches as quest_state_matches

            if (
                not progress.completing
                and (kind in stage.events or quest_state_matches(r, entity, stage))
                and not (source_id == entity.id and kind in ('card_committed', 'card_played'))
            ):
                r._captured.append(r.call(stage.progress_behavior, entity.id, entity.controller, event=event))
            continue
        if kind == 'attack_declared' and r.registry.random_target_cards:
            from .native_attack_targets import capture as capture_native_attack_target

            native = capture_native_attack_target(r, entity, event)
            if native is not None:
                r._captured.append(native)
        _entity_triggers(r, event, entity, entity_id, end_captures, end_turn, spellburst_candidates)


def _player_triggers(r, event, controller, entity_id, player_effect, end_captures, end_turn):
    for index, trigger in enumerate(r.registry.player_effect(player_effect.spec_id).triggers):
        if trigger.event != event.kind:
            continue
        if trigger.end_turn is not None:
            _schedule(r, end_turn, end_captures.get(('player_effect', player_effect.id, index)))
        else:
            r._captured.append(
                r.call(
                    trigger.behavior_id,
                    entity_id,
                    controller,
                    target_id=event.target_id,
                    event=event,
                    player_effect=player_effect,
                )
            )


def _schedule(r, end_turn, capture, *, finite=False):
    from .end_turns import schedule

    if not end_turn:
        if finite:
            raise ResolutionError('Classified finite end-turn body requires a natural boundary')
        raise ResolutionError('Classified end-turn body requires a natural boundary')
    if capture is not None:
        r._captured.extend(schedule(r, capture))


def _entity_triggers(r, event, entity, entity_id, end_captures, end_turn, spellburst_candidates):
    for trigger in ordered_triggers(entity, include_counters=True):
        if trigger.kind == 'counter_policy':
            work = counter_policies.capture(r, entity, trigger, event)
        elif trigger.kind == 'limited_trigger':
            if trigger.end_turn_spec is not None and trigger.limited_trigger.event == event.kind:
                _schedule(r, end_turn, end_captures.get(('ability', entity_id, trigger.id)), finite=True)
                continue
            work = limited_triggers.capture(r, entity, trigger, event, spellburst_candidates)
        else:
            if trigger.event != event.kind:
                continue
            if not discovery_trigger_sources.eligible(r.state, r.registry, event, entity, trigger):
                continue
            if trigger.end_turn_spec is not None:
                _schedule(r, end_turn, end_captures.get(('ability', entity_id, trigger.id)))
                continue
            work = r.call(
                trigger.behavior_id,
                entity_id,
                entity.controller,
                target_id=event.target_id,
                event=event,
                trigger=None,
            )
            if entity.zone == Zone.HERO_POWER:
                work = hero_powers.CheckHeroPowerTrigger(work.behavior_id, work.context, trigger.id)
        if work is not None:
            r._captured.append(work)
