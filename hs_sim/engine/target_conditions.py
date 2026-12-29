"""Finite native target activation over original accepted play conditions."""
from collections.abc import Mapping


def source_drawn_this_turn(context):
    """Match the current hand entry, or its original entry after payment."""
    from .draw_casts import drawn_cards
    entry = context.source.hand_entry_id
    if context.play is not None and context.play.source_id == context.source_id:
        entry = context.play.hand_entry_id
    if entry is None:
        return False
    return any(row.entity_id == context.source_id and row.hand_entry_id == entry
               for row in drawn_cards(context.state, context.player_id, outcome='hand',
                                      turn=context.state.turn, completed=True))


def no_three_cost_cards(context):
    from .costs import local_cost
    state = context.state
    return not any(local_cost(state.entities[i])[0] == 3
                   for i in state.players[context.player_id].deck)


def source_not_drawn_this_turn(context):
    return not source_drawn_this_turn(context)


TARGET_CONDITIONS = ('combo','outcast','finale','quickdraw','manathirst','unless_quickdraw')


def target_condition_keyword(condition):
    """The inverse native declaration still requires printed Quickdraw."""
    if type(condition) is not str or condition not in TARGET_CONDITIONS:
        raise ValueError('Unsupported native target condition')
    return 'quickdraw' if condition == 'unless_quickdraw' else condition


def target_condition_active(condition, conditions):
    """No derived saved flag: invert the same original Quickdraw boolean."""
    if condition is None:return True
    key = target_condition_keyword(condition)
    try:
        value = conditions[key] if isinstance(conditions,Mapping) else getattr(conditions,key)
    except (KeyError,AttributeError) as error:
        raise ValueError('Target activation lost its original '+key+' fact') from error
    if type(value) is not bool:raise ValueError('Target activation requires an original boolean')
    return not value if condition == 'unless_quickdraw' else value
