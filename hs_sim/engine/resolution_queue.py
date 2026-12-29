"""Queue controls that preserve a callback window and terminal cleanup.

Loaded by Resolution.run after the effect and handler modules are available.
The ordered hooks read the live queue, including changes by preceding hooks.
"""
from dataclasses import replace

from . import (assemble_health_prefixes, assemble_reveals, battlecry_repeats,
               choose_policies, combo_acceptance, controlled_turns,
               deathrattle_acceptance, deathrattles, discovery_summons, end_turn_acceptance,
               end_turns, hand_choice_followups, hero_attack_history, hero_lethal_windows,
               hero_power_acceptance, historical_body_targets, indirect_body_targets,
               kindred, natural_turn_end, ordered_group_batches, owner_turns,
               paid_hand_acceptance, pool_summons, power_payloads, random_split_damage,
               recruit_stat_groups, recruit_summons, resource_operations, resurrection_summons,
               spell_acceptance, spell_casts, summon_quantities, whole_card_replay_state,
               whole_card_replays)
from .character_attacks import interrupt as interrupt_character_attacks
from .model import Zone
from .play_history import update_play
from .source_stat_summons import SummonBySourceStats


# These controls continue an existing callback without opening a new checkpoint.
TRANSPARENT = (
    *assemble_reveals.CONTROL, *assemble_health_prefixes.CONTROL,
    *recruit_stat_groups.CONTROL, *hand_choice_followups.CONTROL,
    *historical_body_targets.CONTROL, *indirect_body_targets.CONTROL,
    *whole_card_replays.DIAGNOSTIC_CONTROL, *discovery_summons.TRANSPARENT_CONTROL,
    *pool_summons.CONTROL, *ordered_group_batches.CONTROL,
    SummonBySourceStats, summon_quantities.SummonByCard, summon_quantities.FinishCardSummon,
    deathrattles.InvokeDeathrattle, deathrattles.FinishDeathrattle, deathrattles.FinishDeathrattleBatch,
    battlecry_repeats.FinishBattlecryAcceptance, spell_acceptance.FinishSpellAcceptance,
    combo_acceptance.FinishComboAcceptance, paid_hand_acceptance.FinishPaidHandAcceptance,
    power_payloads.InvokeHeroPowerPayload, power_payloads.FinishHeroPowerPayload,
    end_turns.InvokeEndTurn, end_turns.FinishEndTurn, end_turns.FinishEndTurnBatch,
    resource_operations.InvokeResourcePayload, resource_operations.FinishResourceConsumption,
    random_split_damage.FinishSplitPacket, random_split_damage.FinishRandomSplitRoot,
    natural_turn_end.RequestNaturalTurnEnd, controlled_turns.RequestControlledTurn,
    *hero_lethal_windows.CONTROL,
)


def transparent(work):
    if type(work) is end_turns.CheckActiveEndTurn:
        return work.context.end_turn.subject.ability.kind != 'limited_trigger'
    return type(work) in TRANSPARENT


def validate_control_work(r, work, audits):
    whole_card_replays.validate_control_work(r, work)
    if audits:
        paid_hand_acceptance.validate_control_work(r, work)
    owner_turns.validate_control_work(r, work)
    deathrattle_acceptance.validate_control_work(r, work)
    hero_power_acceptance.validate_control_work(r, work)
    if audits or r._immutable_records is None:
        end_turn_acceptance.validate_control_work(r, work)
    if audits:
        spell_acceptance.validate_control_work(r, work)


def interrupt(r, queue):
    """Close outstanding work in settlement order after a terminal result."""
    natural_turn_end.interrupt(r)
    controlled_turns.interrupt(r)
    kindred.interrupt(r, queue)
    choose_policies.interrupt(r, queue)
    spell_casts.validate_target_queue(r.state, r.registry, tuple(queue))
    for group in (whole_card_replay_state, summon_quantities, pool_summons,
                  ordered_group_batches, discovery_summons, recruit_summons, resurrection_summons):
        group.interrupt(r)
    random_split_damage.interrupt(r, queue)
    owner_turns.interrupt_owner_start(r, queue)
    for work in queue:
        owner_turns.validate_control_work(r, work)
    for group in (combo_acceptance, deathrattle_acceptance, hero_power_acceptance, end_turn_acceptance,
                  spell_acceptance, paid_hand_acceptance, indirect_body_targets, historical_body_targets):
        group.validate_terminal_queue(r, queue)
    resource_operations.interrupt(r, queue)
    deathrattles.interrupt(r.state)
    power_payloads.interrupt(r.state)
    end_turns.interrupt(r.state)
    r.game._rewind = None
    for player in r.state.players.values():
        for source_id in tuple(player.pending_plays):
            r.move(r.state.entities[source_id], Zone.GRAVEYARD)
    hero_attack_history.interrupt(r, queue)
    interrupt_character_attacks(r, queue)
    r.state.action_windows.clear()
    _interrupt_histories(r.state)


def _interrupt_histories(state):
    def records(rows):
        return [replace(row, interrupted=True) if not row.completed and not row.interrupted
                else row for row in rows]

    def batches(rows):
        return [replace(row, running=False, interrupted=True) if not row.finished and not row.interrupted
                else row for row in rows]

    state.draw_history = records(state.draw_history)
    state.hero_power_history = records(state.hero_power_history)
    state.battlecry_batches = batches(state.battlecry_batches)
    state.combo_batches = batches(state.combo_batches)
    state.combo_history = records(state.combo_history)
    state.battlecry_history = records(state.battlecry_history)
    indirect_body_targets.interrupt(state)
    historical_body_targets.interrupt(state)
    state.cast_history = records(state.cast_history)
    state.spell_repeats = batches(state.spell_repeats)
    state.rewind_outcomes = batches(state.rewind_outcomes)
    state.colossal_history = [replace(row, completed=True, canceled=True) if not row.completed else row
                              for row in state.colossal_history]
    for record in tuple(state.play_history):
        if not record.completed and not record.interrupted:
            update_play(state, record.id, interrupted=True)
