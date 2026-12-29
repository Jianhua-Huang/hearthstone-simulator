"""Player-visible board projection. Never return the private match graph."""
from .costs import quote_cost
from .hand_capacity import hand_capacity
from .information import PUBLIC_ZONES, VIEW_VERSION
from .model import CardType, Keyword, Zone


def observation(information, game, viewer):
    state, knowledge = game._state, information.players[viewer]
    players = []
    from .play_history import played_cards, spell_schools_from_plays, quests_from_plays
    from .herald import herald_count, herald_multiplier
    from .excavate import progress as excavation_progress
    from .imbue import progress as imbue_progress
    from .player_effects import public_effect
    from .issued_spell_sets import is_program_spec
    from .named_minion_boons import is_program as is_named_boon_program
    from .coin_replacements import is_program as is_coin_replacement_program
    from .battlecry_modifiers import public_modifier
    from .combo_modifiers import public_modifier as public_combo_modifier
    from .spell_modifiers import public_modifier as public_spell_modifier
    from .choose_policies import public_modifier as public_choose_modifier
    # Reuse only within this projection. The same committed plays determine
    # the counters, combo availability and spell school / quest summaries.
    plays = {pid: played_cards(state, pid) for pid in state.players}
    turn_plays = {pid: tuple(row for row in rows if row.turn == state.turn)
                  for pid, rows in plays.items()}

    def entity_view(entity_id):
        return _entity_view(game, viewer, knowledge, turn_plays, entity_id)

    for player in state.players.values():
        item = {
            'id': player.id, 'hero': entity_view(player.hero_id),
            'hero_power': entity_view(player.hero_power_id), 'weapon': entity_view(player.weapon_id),
            'additional_hero_powers': [entity_view(i) for i in player.additional_hero_power_ids],
            'board': [entity_view(i) for i in player.board],
            'pending_plays': [entity_view(i) for i in player.pending_plays],
            'quests': [entity_view(i) for i in player.quests],
            'secrets': [entity_view(i) for i in player.secrets],
            'player_effects': [public_effect(game.registry, e) for e in player.player_effects
                if not is_program_spec(game.registry.player_effect(e.spec_id)) and (player.id==viewer or not (
                    game.registry.player_effect(e.spec_id).kind=='secret_objective' or
                    is_named_boon_program(game.registry,e.spec_id) or is_coin_replacement_program(game.registry,e.spec_id)))],
            'battlecry_modifiers': [public_modifier(m) for m in player.battlecry_modifiers],
            'combo_modifiers': [public_combo_modifier(m) for m in player.combo_modifiers],
            'spell_modifiers': [public_spell_modifier(m) for m in player.spell_modifiers],
            'choose_both_modifiers': [public_choose_modifier(m) for m in player.choose_both_modifiers],
            'hand': [entity_view(i) for i in player.hand], 'hand_cap': hand_capacity(player, game.ruleset), 'deck_count': len(player.deck),
            # Hidden discards/removed entities must not leak through a full
            # graveyard count or through global death/attachment records.
            'known_graveyard': [knowledge.identity(i) for i in player.graveyard if str(i) in knowledge.known],
            'mana': player.mana, 'max_mana': player.max_mana, 'mana_cap': player.mana_cap,
            'temporary_mana': player.temporary_mana, 'overload_owed': player.overload_owed,
            'overload_locked': player.overload_locked,
            'hero_power_uses_this_turn': player.hero_power_uses_this_turn,
            'hero_class': player.hero_class.value if player.hero_class is not None else None,
            'cards_played_this_turn': len(turn_plays[player.id]),
            'cards_played_total': len(plays[player.id]),
            'herald_count': herald_count(state, player.id),
            'excavation': excavation_progress(state, player.id),
            'imbue': imbue_progress(state, player.id),
            'herald_multiplier': herald_multiplier(state, player.id),
            'starships_launched': sum(record.player_id == player.id for record in state.starship_history),
            'resources': {r.value: count for r, count in player.resources.items()},
        }
        if player.id == viewer:
            item['spells_played_this_turn'] = sum(
                row.kind == CardType.SPELL for row in turn_plays[player.id])
            item['spell_schools_played_this_turn'] = [school.value for school in
                spell_schools_from_plays(turn_plays[player.id])]
            item['quests_played_total'] = len(quests_from_plays(plays[player.id], game.registry))
            from .hero_attack_history import hero_attack_count
            from .model import HeroAttackQuery
            item['hero_attacked_this_turn'] = hero_attack_count(
                state, player.id, HeroAttackQuery(window='owner_turn')) > 0
        if game.registry.invoke_profile is not None and player.id == viewer:
            from .invoke import invoke_count
            item['invoke_count'] = invoke_count(state, player.id)
        if game.registry.jade_families and player.id == viewer:
            from .jade import jade_count
            item['jade_count'] = jade_count(state, player.id)
        if game.registry.cthun_profile is not None and player.id == viewer:
            from .cthun import cthun_ritual_stats
            attack, health = cthun_ritual_stats(state, game.registry, player.id)
            item['cthun_ritual'] = {'attack': attack, 'health': health}
        players.append(item)
    result = {'version': VIEW_VERSION, 'viewer': viewer, 'turn': state.turn,
            'board_id': state.board_id,
            'limits': {'max_board': game.ruleset.max_board, 'max_hand': game.ruleset.max_hand,
                       'max_quests': game.ruleset.max_quests, 'max_ongoing_effects': game.ruleset.max_ongoing_effects,
                       'max_secret_zone': game.ruleset.max_secret_zone},
            'active_player': state.active_player, 'status': state.status, 'winner': state.winner,
            'opening_stage': state.opening.stage if state.opening is not None else None,
            'players': players, 'pending_choice': information.choice_view(game, viewer),
            'event_cursor': len(knowledge.events)}
    from .turn_clocks import public_view as turn_clock_view
    clock = turn_clock_view(game)
    if clock is not None: result['turn_clock'] = clock
    return result


def _entity_view(game, viewer, knowledge, turn_plays, entity_id):
    state = game._state
    if entity_id is None:
        return None
    entity = state.entities[entity_id]
    result = knowledge.identity(entity_id)
    if result is None:
        raise ValueError('Visible entity has no observation handle')
    if entity.zone == Zone.HAND:
        from .hand_deadlines import public_countdowns
        countdowns = public_countdowns(state, entity)
        if countdowns:
            result['hand_deadlines'] = countdowns
    # A remembered enemy hand identity is not permission to inspect
    # later hidden modifications to its cost, health or attachments.
    if entity.zone == Zone.HAND and entity.controller != viewer:
        return result
    result.update(controller=entity.controller, zone=entity.zone.value)
    if entity.zone == Zone.SECRET:
        metadata = game.registry.card(entity.card_id).metadata
        result['classes'] = [c.value for c in metadata.classes] if metadata else []
        return result
    if entity.zone not in PUBLIC_ZONES and entity.zone != Zone.HAND:
        return result
    # A hidden opposing hand must return above, before resolving its live face.
    definition = game.registry.card(entity.card_id)
    if entity.display_name is not None: result['display_name'] = entity.display_name
    if entity.interactable_object:
        from .model import PassiveBoardObjectSpec
        if type(definition.interactable) is PassiveBoardObjectSpec:
            from .passive_objects import units
            result.update(kind=CardType.MINION.value, passive_object={'upgrades': units(game.registry, entity)})
            return result
        from .interactables import used_in_latest_owner_turn
        result.update(kind=CardType.MINION.value,
            interactable={'used': used_in_latest_owner_turn(state, entity), 'uses_per_turn': 1})
        return result
    _character_and_card(game, entity, definition, result)
    _visible_effects(game, viewer, entity, definition, result)
    _zone_details(game, entity, result)
    _play_details(game, viewer, entity, definition, turn_plays, result)
    return result


def _character_and_card(game, entity, definition, result):
    state = game._state
    result.update(attack=entity.attack, health=entity.health, max_health=entity.max_health,
                  kind=definition.kind.value,
                  summoned_this_turn=entity.zone == Zone.BOARD and entity.summoned_turn == state.turn,
                  armor=entity.armor, keywords=sorted(k.value for k in entity.keywords),
                  frozen=entity.frozen, silenced=entity.silenced,
                  attacks_this_turn=entity.attacks_this_turn,
                  durability=entity.durability, uses_this_turn=entity.uses_this_turn,
                  use_limit=entity.use_limit)
    from .timed_keywords import public_durations
    result['keyword_durations'] = public_durations(entity)
    if entity.zone in (Zone.HERO,Zone.BOARD) and entity.kind in (CardType.HERO,CardType.MINION):
        from .shield_durability import public_shield
        result['divine_shield']=public_shield(state,game.registry,entity)
    from .body_views import public_bodies
    result['bodies'] = public_bodies(entity, game.registry)
    from .carved_spells import weapon_material
    weapon_spell=weapon_material(entity)
    if weapon_spell is not None:result['cast_card_id']=weapon_spell[1]
    if entity.kind == CardType.MINION:
        from .lifecycle import active_abilities
        result['has_deathrattle']=bool(active_abilities(entity,'deathrattle'))
        from .native_trigger_values import public_damage
        trigger_damage = public_damage(game.registry, entity)
        if trigger_damage is not None: result['end_turn_damage'] = trigger_damage
        from .dark_gifts import public_gifts
        gifts = public_gifts(entity)
        if gifts:
            result['dark_gifts'] = gifts
        from .tribes import tribe_state
        current_tribes = tribe_state(game.registry, entity)
        result['tribes'] = None if current_tribes is None else list(current_tribes.members)
        result['tribes_excluded'] = [] if current_tribes is None else list(current_tribes.excluded)
    if entity.kind == CardType.HERO_POWER:
        result['passive']=definition.passive_hero_power
        if entity.zone == Zone.HERO_POWER:
            from .hero_powers import effective_use_limit
            result['use_limit'] = effective_use_limit(state,entity)


def _visible_effects(game, viewer, entity, definition, result):
    state = game._state
    from .limited_triggers import public_triggers
    from .magnetic import public_magnetic
    result['magnetic_upgrades']=public_magnetic(entity,state)
    if definition.herald_scaling:
        result['herald_rank'] = entity.herald_rank
    if entity.galakrond_invocations is not None and (
            entity.zone == Zone.HERO or entity.zone == Zone.HAND and entity.controller == viewer):
        result['invoke_progress'] = entity.galakrond_invocations
    result['colossal_appendages']=[{'card_id':s.card_id,'side':s.side} for s in definition.colossal] if Keyword.COLOSSAL in entity.keywords else []
    result['limited_triggers'] = public_triggers(entity)
    from .counter_policies import private_policies
    result['counter_policies'] = private_policies(entity) if entity.controller == viewer else None
    from .hand_progress import public_progress
    result['hand_progress'] = public_progress(entity)
    from .rotating_discovery_classes import public_class
    discover_class=public_class(entity)
    if discover_class is not None:result['discover_class']=discover_class
    from .cost_polarities import public_polarity
    polarity=public_polarity(entity)
    if polarity is not None:result['cost_polarity']=polarity
    from .held_battlecry_forms import public_form
    battlecry_form=public_form(game.registry,entity)
    if battlecry_form is not None:result['battlecry_form']=battlecry_form
    from .named_minion_boons import public_cost as public_boon_cost
    boon_cost=public_boon_cost(state,game.registry,entity)
    if boon_cost is not None:result['boon_summon_cost']=boon_cost
    from .composed_spells import public_recipe as public_potion_recipe
    potion=public_potion_recipe(entity.card_id)
    if potion is not None:result['spell_recipe']=potion
    from .sham_trials import public_recipe as public_trial_recipe
    trial = public_trial_recipe(entity.card_id)
    if trial is not None: result['trial_recipe'] = trial
    from .composed_locations import public_recipe as public_location_recipe
    location_recipe = public_location_recipe(entity.card_id)
    if location_recipe is not None: result['location_recipe'] = location_recipe
    from .colossal_reserves import public_remaining
    remaining=public_remaining(entity)
    if remaining is not None:result['colossal_remaining']=remaining
    from .deathrattle_memory import public_summons, public_damages
    summon_memory=public_summons(entity)
    if summon_memory:result['deathrattle_summons']=summon_memory
    damage_memory=public_damages(entity)
    if damage_memory:result['deathrattle_damages']=damage_memory
    from .deathrattle_memory import public_copies
    copy_memory=public_copies(entity)
    if copy_memory:result['deathrattle_copies']=copy_memory


def _zone_details(game, entity, result):
    state = game._state
    if entity.kind==CardType.SPELL:
        from .card_spell_repeats import public_repeats
        result['card_spell_repeats']=public_repeats(entity)
        from .native_spell_values import public_value
        value=public_value(entity)
        if value is not None:result['base_damage']=value
        from .destruction_spell_values import public_bonus
        bonus = public_bonus(entity)
        if bonus is not None: result['stat_bonus'] = bonus
    if entity.zone == Zone.QUEST:
        from .quests import public_progress
        result['quest'] = public_progress(game.registry, entity)
    if entity.zone == Zone.BOARD and entity.kind == CardType.MINION:
        result['dormancy'] = ({'remaining_turns': entity.dormancy.remaining_turns}
                               if entity.dormancy is not None else None)
        from .minion_ability_power import public_value as public_ability_value
        abilities = []
        for ability in entity.abilities:
            if ability.kind != 'activated':
                continue
            row = {'ability_id': ability.activation.id, 'card_id': ability.activation.card_id,
                   'used': ability.consumed}
            power = public_ability_value(game.registry, entity, ability)
            if power is not None:
                row['power'] = power
            abilities.append(row)
        result['minion_abilities'] = abilities
    if entity.kind == CardType.LOCATION:
        from .location_rune_locks import is_locked
        result['location'] = {'cooldown_remaining': entity.location_cooldown,
            'open': entity.zone == Zone.BOARD and entity.location_cooldown == 0 and entity.durability > 0 and not entity.doomed and not is_locked(entity)}
    from .crafted_faces import public_recipe
    crafted=public_recipe(entity.card_id)
    if crafted is not None:result['crafted']=crafted
    elif entity.components:
        from .starships import launch_quote
        result['starship'] = {'building': entity.starship_building,
                              'components': list(entity.components),
                              'launch_cost': launch_quote(state, entity).amount if entity.starship_building else None}


def _play_details(game, viewer, entity, definition, turn_plays, result):
    state = game._state
    if entity.zone in (Zone.HAND, Zone.HERO_POWER):
        quote = quote_cost(state, game.registry, entity)
        result['cost'] = {'amount': quote.amount, 'payment': quote.payment.value}
    choose = definition.choose_one
    if choose is not None:
        result['choose_one'] = [{'id':b.id,'label':b.label} for b in (*choose.branches,choose.combined)]
        # A minion can carry a secret Deathrattle chosen before hand play.
        # Its visible face never grants access to the opponent's saved choice.
        preset = entity.choose_branch if entity.controller == viewer or entity.kind != CardType.MINION else None
        result['choose_selection'] = None if preset is None else {
            'branch': preset.branch_id, 'origins': list(preset.origins), 'combination': preset.combination}
        if entity.zone == Zone.BOARD and entity.controller == viewer:
            # A choice that granted itself as a Deathrattle is private to its
            # controller. Report only the branch, never an internal callback.
            from .lifecycle import active_abilities
            rattles = {a.behavior_id for a in active_abilities(entity, 'deathrattle')}
            for branch in (*choose.branches, choose.combined):
                if branch.behavior_id in rattles:
                    result['deathrattle_branch'] = branch.id
                    break
    if entity.zone == Zone.HAND:
        from .hand_choice_followups import public_followups
        followups = public_followups(state, game.registry, entity)
        if followups:
            result['play_followups'] = followups
        lifetime = entity.hand_lifetime
        result['temporary'] = ({'expires_turn': lifetime.expires_turn,
                                'minimum_cost': lifetime.minimum_cost} if lifetime is not None else None)
        result['magnetic_tribes']=list(definition.magnetic_tribes)
        from .play_history import preplay_conditions
        result['play_conditions'] = preplay_conditions(
            state, entity, game.registry, quote=quote, turn_plays=turn_plays[entity.controller])
        from .kindred_targets import matched, profile_for_definition
        if profile_for_definition(game.registry, definition) is not None:
            result['play_conditions']['kindred'] = matched(state, game.registry, entity, definition)
        from .hand_actions import quote_hand_action, specifications
        result['hand_actions'] = [
            {'id': spec.id, 'kind': spec.kind, 'cost': {
                'amount': quote_hand_action(state, game.registry, entity, spec).amount, 'payment': 'mana'}}
            for spec in specifications(game.registry, entity)]
        from .prepare import public_state
        result['preparation'] = public_state(state, entity)
    if definition.disguised:
        result['disguised'] = True
        if entity.zone == Zone.PLAY:
            from .play_history import play_record
            from .disguised import play_destination
            window = next(w for w in state.action_windows
                if w.kind == 'minion' and w.source_id == entity.id)
            destination = play_destination(game.registry, play_record(state, window.play_id))
            result['play_side'] = 'friendly' if destination == viewer else 'enemy'
