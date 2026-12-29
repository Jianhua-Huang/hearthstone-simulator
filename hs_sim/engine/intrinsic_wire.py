"""Decode the original operands of a saved intrinsic price.

The same field set is used for hand payments, generated prices and spells.
Nested records are decoded by their own codecs before the stage checks its
payer, quotation window and exclusivity.
"""
from . import model
from .model import (
    BoardMinionCostFact, BoardMinionCostRow, BoardMinionCostSpec, CardClass, CardType,
    CorpseSpendRecord, HeroHealthChangeCostFact, HeroHealthChangeCostSpec, HeroHealthChangeRecord,
    HeroMissingHealthCostFact, HeroMissingHealthCostSpec, IntrinsicCostOperationFact,
    IntrinsicCostStageFact, MinionDeathCostFact, MinionDeathCostSpec, OverloadRecord, PaymentType,
    PlayerArmorCostFact, PlayerArmorCostSpec, PlayerCorpseSpendCostFact, PlayerCorpseSpendCostSpec,
    PlayerDrawCountCostFact, PlayerDrawCountCostSpec, PlayerElementalStreakCostFact,
    PlayerElementalStreakCostSpec, PlayerHeroPowerCountCostFact, PlayerHeroPowerCountCostRow,
    PlayerHeroPowerCountCostSpec, PlayerOverloadCostFact, PlayerOverloadCostSpec,
    PlayerPlayedClassCostFact, PlayerPlayedClassCostSpec, PlayerSpellCountCostFact,
    PlayerSpellCountCostSpec, PlayerSpellManaCostFact, PlayerSpellManaCostRow,
    PlayerSpellManaCostSpec, PlayerSummonCountCostFact, PlayerSummonCountCostSpec,
    PlayerWeaponAttackCostFact, PlayerWeaponAttackCostSpec, SpellSchool, TreantBoardMinionCostSpec,
)
from .serialization import (
    _cost_quote_input_from_dict, _current_deck_count_match_from_dict, _death_from_dict,
    _draw_from_dict, _enchantment_from_dict, _intrinsic_spec_from_dict, _list,
    _owner_turn_from_dict, _played_face_from_dict, _player_spell_count_cost_row_from_dict,
    _previous_owner_match_from_dict, _row, player_effect_from_dict,
)


def _boundary(value):
    row = _row(value, model.OwnerTurnQueryBoundaryFact)
    if row['last_owner_turn'] is not None:
        row['last_owner_turn'] = _owner_turn_from_dict(row['last_owner_turn'])
    return model.OwnerTurnQueryBoundaryFact(**row)


def played_rows(rows, label):
    for item in _list(rows, label):
        row = _row(item, model.PlayerPlayedClassCostRow)
        row['face'] = _played_face_from_dict(row['face'])
        yield model.PlayerPlayedClassCostRow(**row)


def _conditions(row):
    name = row['rules'][0].condition if row['rules'] else None
    from .model import PRESENCE_COST_CONDITIONS
    if name == 'previous_owner_turn_spell_cast':
        from .previous_turn_spell_costs import from_dict as previous_cast_from_dict
        row['condition_facts']=tuple(previous_cast_from_dict(v)for v in _list(row['condition_facts'],'previous own spell-cast conditions'))
    elif name in PRESENCE_COST_CONDITIONS:
        from .cost_presence import from_dict
        row['condition_facts'] = tuple(from_dict(v) for v in _list(row['condition_facts'],'original presence conditions'))
    elif name == 'current_deck_count':
        row['condition_facts'] = tuple(_current_deck_count_match_from_dict(value)
            for value in _list(row['condition_facts'], 'intrinsic current deck conditions'))
    elif name == 'hand_other_class':
        from .model import HandOtherClassMatch, HandOtherClassRow
        conditions = []
        for value in _list(row['condition_facts'], 'intrinsic hand class conditions'):
            condition = _row(value,HandOtherClassMatch)
            condition['hero_class'] = CardClass(condition['hero_class'])
            condition['rows'] = tuple(HandOtherClassRow(**_row(v,HandOtherClassRow)) for v in _list(condition['rows'],'original hand class rows'))
            conditions.append(HandOtherClassMatch(**condition))
        row['condition_facts'] = tuple(conditions)
    elif name == 'permanent_mana_at_least':
        from .model import PermanentManaMatch
        row['condition_facts'] = tuple(PermanentManaMatch(**_row(v,PermanentManaMatch))
            for v in _list(row['condition_facts'],'intrinsic permanent mana conditions'))
    elif name == 'own_location_use_count':
        from .location_uses import match_from_dict
        row['condition_facts']=tuple(match_from_dict(v)for v in _list(row['condition_facts'],'original location-use conditions'))
    elif name == 'own_deck_shuffle_count':
        from .model import DeckShuffleCostMatch
        from .deck_shuffles import row_from_dict
        conditions=[]
        for value in _list(row['condition_facts'],'original shuffle price conditions'):
            condition=_row(value,DeckShuffleCostMatch)
            condition['records']=tuple(row_from_dict(r) for r in _list(condition['records'],'original shuffle operation prefix'))
            condition['selected_ids']=tuple(_list(condition['selected_ids'],'original selected shuffle operations'))
            conditions.append(DeckShuffleCostMatch(**condition))
        row['condition_facts']=tuple(conditions)
    elif name == 'held_opponent_copy':
        from .model import HeldOpponentCopyMatch
        conditions = []
        for value in _list(row['condition_facts'], 'original held copied-play conditions'):
            condition = _row(value, HeldOpponentCopyMatch)
            condition['play_ids'] = tuple(_list(condition['play_ids'], 'original copied-play witnesses'))
            conditions.append(HeldOpponentCopyMatch(**condition))
        row['condition_facts'] = tuple(conditions)
    elif name == 'card_discovered_this_turn':
        from .model import CardDiscoveredTurnMatch
        from .card_discoveries import record_from_dict
        conditions = []
        for value in _list(row['condition_facts'], 'original discovery price conditions'):
            condition = _row(value, CardDiscoveredTurnMatch)
            condition['records'] = tuple(record_from_dict(v)
                for v in _list(condition['records'], 'original discovery price prefix'))
            conditions.append(CardDiscoveredTurnMatch(**condition))
        row['condition_facts'] = tuple(conditions)
    elif name == 'hero_healed_this_turn':
        from .model import HeroHealedTurnMatch
        from .healing_history import record_from_dict
        conditions = []
        for value in _list(row['condition_facts'], 'intrinsic conditions'):
            condition = _row(value, HeroHealedTurnMatch)
            condition['records'] = tuple(record_from_dict(v) for v in _list(condition['records'], 'hero-healed original records'))
            conditions.append(HeroHealedTurnMatch(**condition))
        row['condition_facts'] = tuple(conditions)
    else:
        row['condition_facts'] = tuple(_previous_owner_match_from_dict(v) for v in _list(row['condition_facts'], 'intrinsic conditions'))


def _fact(value, fact_type, spec_type):
    row = _row(value, fact_type)
    row['spec'] = spec_type(**_row(row['spec'], spec_type))
    return row


def _history(value, fact_type, spec_type, record_type, label):
    row = _fact(value, fact_type, spec_type)
    row['records'] = tuple(record_type(**_row(item, record_type)) for item in _list(row['records'], label))
    return fact_type(**row)


def _board_and_hand(row):
    if row['board_minions'] is not None:
        board = _row(row['board_minions'], BoardMinionCostFact)
        if type(board['spec']) is dict and board['spec'].get('profile_id') == 'cost.board-friendly-treants-v1':
            spec = _row(board['spec'], TreantBoardMinionCostSpec)
            spec['card_ids'] = tuple(_list(spec['card_ids'], 'complete original board Treant identities'))
            board['spec'] = TreantBoardMinionCostSpec(**spec)
        else:
            board['spec'] = BoardMinionCostSpec(**_row(board['spec'], BoardMinionCostSpec))
        def board_row(value):
            entry = _row(value,BoardMinionCostRow)
            if entry['tribe_changes'] is not None:
                entry['tribe_changes'] = tuple(_enchantment_from_dict(c) for c in _list(entry['tribe_changes'],'original board tribe attachments'))
            return BoardMinionCostRow(**entry)
        board['boards'] = tuple(tuple(board_row(v) for v in _list(b, 'board price rows'))
            for b in _list(board['boards'], 'board price inventories'))
        row['board_minions'] = BoardMinionCostFact(**board)
    if row['hand_cards'] is not None:
        from .hand_count_costs import fact_from_dict
        row['hand_cards'] = fact_from_dict(row['hand_cards'])
    if row['hero_missing_health'] is not None:
        hero = _fact(row['hero_missing_health'], HeroMissingHealthCostFact, HeroMissingHealthCostSpec)
        row['hero_missing_health'] = HeroMissingHealthCostFact(**hero)


def _cast_and_use_history(row):
    if row['player_spells'] is not None:
        personal = _fact(row['player_spells'], PlayerSpellCountCostFact, PlayerSpellCountCostSpec)
        personal['rows'] = tuple(_player_spell_count_cost_row_from_dict(v)
                                 for v in _list(personal['rows'], 'personal spell price prefix'))
        row['player_spells'] = PlayerSpellCountCostFact(**personal)
    if row['player_hero_powers'] is not None:
        powers = _fact(row['player_hero_powers'], PlayerHeroPowerCountCostFact, PlayerHeroPowerCountCostSpec)
        power_rows = []
        for value in _list(powers['rows'], 'personal power price prefix'):
            power = _row(value, PlayerHeroPowerCountCostRow)
            power['payment'] = None if power['payment'] is None else PaymentType(power['payment'])
            power_rows.append(PlayerHeroPowerCountCostRow(**power))
        powers['rows'] = tuple(power_rows)
        row['player_hero_powers'] = PlayerHeroPowerCountCostFact(**powers)
    if row['player_spell_mana'] is not None:
        mana = _fact(row['player_spell_mana'], PlayerSpellManaCostFact, PlayerSpellManaCostSpec)
        mana_rows = []
        for value in _list(mana['rows'], 'original spell mana price prefix'):
            paid = _row(value, PlayerSpellManaCostRow)
            paid['kind'] = CardType(paid['kind'])
            paid['payment'] = PaymentType(paid['payment'])
            mana_rows.append(PlayerSpellManaCostRow(**paid))
        mana['rows'] = tuple(mana_rows)
        from .resources import mana_consumption_from_dict
        mana['consumption_rows'] = tuple(mana_consumption_from_dict(value)
            for value in _list(mana['consumption_rows'],'original direct mana price prefix'))
        row['player_spell_mana'] = PlayerSpellManaCostFact(**mana)


def _play_history(row):
    if row['minion_deaths'] is not None:
        deaths = _fact(row['minion_deaths'], MinionDeathCostFact, MinionDeathCostSpec)
        deaths['records'] = tuple(_death_from_dict(value) for value in _list(deaths['records'], 'original destruction price prefix'))
        deaths['selected_ids'] = tuple(_list(deaths['selected_ids'], 'selected original death occurrences'))
        row['minion_deaths'] = MinionDeathCostFact(**deaths)
    if row['player_overload'] is not None:
        row['player_overload'] = _history(row['player_overload'], PlayerOverloadCostFact,
            PlayerOverloadCostSpec, OverloadRecord, 'original overload price prefix')
    if row['player_played_class'] is not None:
        played = _row(row['player_played_class'], PlayerPlayedClassCostFact)
        spec = _row(played['spec'], PlayerPlayedClassCostSpec)
        spec['card_class'] = None if spec['card_class'] is None else CardClass(spec['card_class'])
        played['spec'] = PlayerPlayedClassCostSpec(**spec)
        played['rows'] = tuple(played_rows(played['rows'], 'original class price face prefix'))
        played['selected_ids'] = tuple(_list(played['selected_ids'], 'original selected class plays'))
        if played['combo_inputs'] is not None:
            played['combo_inputs'] = tuple(_cost_quote_input_from_dict(value)
                for value in _list(played['combo_inputs'], 'original Combo-card submitted inputs'))
        for key in ('starting_entities', 'starting_cards'):
            if played[key] is not None:
                played[key] = tuple(tuple(_list(group, 'original starting-deck group'))
                                    for group in _list(played[key], 'original starting-deck pair'))
        row['player_played_class'] = PlayerPlayedClassCostFact(**played)
    if row['hero_health_changes'] is not None:
        row['hero_health_changes'] = _history(row['hero_health_changes'], HeroHealthChangeCostFact,
            HeroHealthChangeCostSpec, HeroHealthChangeRecord, 'original hero health-change price prefix')
    if row['player_draws'] is not None:
        draws = _fact(row['player_draws'], PlayerDrawCountCostFact, PlayerDrawCountCostSpec)
        draws['records'] = tuple(_draw_from_dict(v) for v in _list(draws['records'], 'original physical draw price prefix'))
        draws['selected_ids'] = tuple(_list(draws['selected_ids'], 'original selected physical draws'))
        row['player_draws'] = PlayerDrawCountCostFact(**draws)


def _weapons_and_summons(row):
    if row['weapon_attack'] is not None:
        weapon = _fact(row['weapon_attack'], PlayerWeaponAttackCostFact, PlayerWeaponAttackCostSpec)
        if weapon['weapon_allocation'] is not None:
            weapon['weapon_allocation'] = tuple(tuple(_list(v, 'original weapon allocation field'))
                for v in _list(weapon['weapon_allocation'], 'original weapon allocation'))
        row['weapon_attack'] = PlayerWeaponAttackCostFact(**weapon)
    if row['player_armor'] is not None:
        armor = _fact(row['player_armor'], PlayerArmorCostFact, PlayerArmorCostSpec)
        armor['hero_allocation'] = tuple(tuple(_list(v, 'original Armor hero allocation field'))
            for v in _list(armor['hero_allocation'], 'original Armor hero allocation'))
        row['player_armor'] = PlayerArmorCostFact(**armor)
    if row['player_summons'] is not None:
        from .successful_summons import record_from_dict as successful_summon_from_dict
        summons = _row(row['player_summons'], PlayerSummonCountCostFact)
        from .model import TreantSummonCountCostSpec
        if type(summons['spec']) is dict and summons['spec'].get('profile_id')=='cost.player-summoned-treant-count-v1':
            spec = _row(summons['spec'], TreantSummonCountCostSpec)
            spec['card_ids'] = tuple(_list(spec['card_ids'], 'complete original Treant identity group'))
            summons['spec'] = TreantSummonCountCostSpec(**spec)
        else:
            summons['spec'] = PlayerSummonCountCostSpec(**_row(summons['spec'], PlayerSummonCountCostSpec))
        summons['records'] = tuple(successful_summon_from_dict(item)
            for item in _list(summons['records'], 'original successful summon price prefix'))
        summons['selected_ids'] = tuple(_list(summons['selected_ids'], 'original selected successful summons'))
        from .summon_deathrattle_qualifications import from_dict as qualification_from_dict
        summons['deathrattle_qualifications']=tuple(qualification_from_dict(item) for item in
            _list(summons['deathrattle_qualifications'],'original own-entry Deathrattle qualifications'))
        row['player_summons'] = PlayerSummonCountCostFact(**summons)
    if row['player_elemental_streak'] is not None:
        streak = _fact(row['player_elemental_streak'], PlayerElementalStreakCostFact, PlayerElementalStreakCostSpec)
        streak['boundary'] = _boundary(streak['boundary'])
        streak['owner_turns'] = tuple(_owner_turn_from_dict(v)
            for v in _list(streak['owner_turns'], 'original Elemental price owner prefix'))
        streak['rows'] = tuple(played_rows(streak['rows'], 'original Elemental price physical face prefix'))
        streak['selected_interval_ids'] = tuple(_list(streak['selected_interval_ids'], 'original consecutive own intervals'))
        row['player_elemental_streak'] = PlayerElementalStreakCostFact(**streak)
    if row['player_corpses'] is not None:
        row['player_corpses'] = _history(row['player_corpses'], PlayerCorpseSpendCostFact,
            PlayerCorpseSpendCostSpec, CorpseSpendRecord, 'original successful corpse debit price prefix')


def _combat_history(row):
    if row['hero_damage_taken'] is not None:
        from .model import HeroDamageTakenCostSpec, HeroDamageTakenCostFact
        from .damage_history import record_from_dict
        damage = _fact(row['hero_damage_taken'], HeroDamageTakenCostFact, HeroDamageTakenCostSpec)
        damage['records'] = tuple(record_from_dict(item) for item in
            _list(damage['records'], 'complete original received-damage price packets'))
        row['hero_damage_taken'] = HeroDamageTakenCostFact(**damage)
    if row['player_spell_damage'] is not None:
        from .model import PlayerSpellDamageCostSpec, PlayerSpellDamageCostRow, PlayerSpellDamageCostFact
        from .damage_history import record_from_dict
        damage = _fact(row['player_spell_damage'], PlayerSpellDamageCostFact, PlayerSpellDamageCostSpec)
        rows = []
        for item in _list(damage['rows'], 'complete original spell damage price packets'):
            original = _row(item, PlayerSpellDamageCostRow)
            original['record'] = record_from_dict(original['record'])
            if original['source_kind'] is not None:
                original['source_kind'] = CardType(original['source_kind'])
            rows.append(PlayerSpellDamageCostRow(**original))
        damage['rows'] = tuple(rows)
        row['player_spell_damage'] = PlayerSpellDamageCostFact(**damage)
    if row['player_character_attacks'] is not None:
        from .model import PlayerCharacterAttackCostSpec, PlayerCharacterAttackCostFact
        from .character_attacks import record_from_dict
        attacks = _fact(row['player_character_attacks'], PlayerCharacterAttackCostFact, PlayerCharacterAttackCostSpec)
        attacks['records'] = tuple(record_from_dict(item) for item in
            _list(attacks['records'], 'complete original character declarations'))
        row['player_character_attacks'] = PlayerCharacterAttackCostFact(**attacks)


def stage_from_dict(value):
    row = _row(value, IntrinsicCostStageFact)
    row['kindred_sources']=tuple(player_effect_from_dict(x)for x in _list(row['kindred_sources'],'intrinsic Kindred sources'))
    row['kind'] = CardType(row['kind'])
    row['boundary'] = _boundary(row['boundary'])
    row['rules'] = tuple(_intrinsic_spec_from_dict(v) for v in _list(row['rules'], 'intrinsic rules'))
    _conditions(row)
    operations = []
    for item in _list(row['operations'], 'intrinsic operations'):
        operation = _row(item, IntrinsicCostOperationFact)
        operation['spec'] = _intrinsic_spec_from_dict(operation['spec'])
        operations.append(IntrinsicCostOperationFact(**operation))
    row['operations'] = tuple(operations)
    _board_and_hand(row)
    _cast_and_use_history(row)
    _play_history(row)
    _weapons_and_summons(row)
    _combat_history(row)
    return IntrinsicCostStageFact(**row)
