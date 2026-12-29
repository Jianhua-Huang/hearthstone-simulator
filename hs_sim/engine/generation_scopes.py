"""Exact source/view coverage for a finite local generation inventory.

An incomplete global domain can expose a complete, explicitly known local view.
Unknown requests are rejected before candidate selection, never returned empty.
Unscoped existing pools retain their original behavior and fingerprints.
"""
from dataclasses import asdict,dataclass
import hashlib
import json

from .model import CardClass,CardType
from .pools import GenerationContext,GenerationPolicy,PoolDefinition,PoolQuery


FIVE_COST_MINIONS = PoolQuery(kinds=(CardType.MINION,), collectible=True, min_cost=5, max_cost=5)
DEMON_MINIONS = PoolQuery(kinds=(CardType.MINION,), collectible=True, tribes_any=('demon',))


def pool_digest(pool):
    return hashlib.sha256(json.dumps(asdict(pool),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf8')).hexdigest()


@dataclass(frozen=True)
class GenerationScope:
    id: str
    pool_id: str
    target_id: str
    mode: str
    source_card_id: str
    current_class: CardClass | None
    query: PoolQuery
    inventory_sha256: str
    policy: GenerationPolicy = GenerationPolicy()
    definition_validation: str = 'all_candidates'

    def __post_init__(self):
        from .construction import name
        for n in ('id','pool_id','source_card_id'):name(getattr(self,n),'generation scope '+n)
        GenerationContext(self.target_id,self.mode)
        if type(self.query)is not PoolQuery or type(self.policy)is not GenerationPolicy:
            raise ValueError('Generation coverage requires its exact original query and policy')
        self.query.__post_init__();self.policy.__post_init__()
        if type(self.definition_validation)is not str or self.definition_validation not in (
                'all_candidates', 'selected_summon', 'selected_hand', 'selected_transform'):
            raise ValueError('Unknown generation definition validation policy')
        if self.definition_validation == 'selected_transform':
            from .cross_zone import LEGENDARY_BOARD_QUERY
            if (self.query != LEGENDARY_BOARD_QUERY or self.current_class is not None or
                    self.policy != GenerationPolicy() or self.mode != 'experimental'):
                raise ValueError('Selected transformation requires the local Legendary board view')
        if self.definition_validation == 'selected_hand' and (
                self.query not in (FIVE_COST_MINIONS, DEMON_MINIONS) or self.current_class is not None or
                self.policy != GenerationPolicy() or self.mode != 'experimental'):
            raise ValueError('Selected hand delivery requires a reviewed local minion view')
        if self.definition_validation=='selected_summon' and (
                self.query!=PoolQuery(kinds=(CardType.MINION,),collectible=True) or
                self.current_class is not None or self.policy!=GenerationPolicy()):
            raise ValueError('Selected definition validation requires a plain class-independent minion view')
        if self.current_class is None:
            # A fixed specified-class query does not read the recipient's hero.
            # Current/other-class requests and unreviewed disjunctions still
            # require their explicit finite recipient view.
            if self.query.class_mode not in ('any','specified') or self.query.any_of:
                raise ValueError('Any-recipient generation scope requires its original class-independent query')
        elif type(self.current_class)is not CardClass or self.current_class==CardClass.NEUTRAL:
            raise ValueError('Generation coverage requires its actual playable class view')
        if (type(self.inventory_sha256)is not str or len(self.inventory_sha256)!=64 or
                any(c not in '0123456789abcdef'for c in self.inventory_sha256)):
            raise ValueError('Generation scope requires its full original inventory digest')

    @property
    def pool_key(self):return self.pool_id,self.target_id,self.mode


def validate_scope(registry,scope):
    if type(scope)is not GenerationScope:raise ValueError('Typed generation coverage required')
    scope.__post_init__();pool=registry.pool(scope.pool_id,GenerationContext(scope.target_id,scope.mode))
    if type(pool)is not PoolDefinition or not pool.complete or pool_digest(pool)!=scope.inventory_sha256:
        raise ValueError('Generation coverage borrowed or changed its complete original inventory')
    kind = registry.card(scope.source_card_id).kind
    if kind == CardType.WEAPON:
        if scope.query != DEMON_MINIONS or scope.definition_validation != 'selected_hand':
            raise ValueError('Weapon generation coverage requires the reviewed past Demon hand query')
    elif kind not in (CardType.MINION,CardType.SPELL):
        raise ValueError('Generation coverage requires its actual native source identity')
    if any(s.pool_key==scope.pool_key and s.definition_validation!=scope.definition_validation
           for s in registry.generation_scopes.values()):
        raise ValueError('One inventory cannot mix definition validation policies')


def coverage_source(registry,source_card_id):
    """Review a recipe's actual suffix donor without replacing its physical source."""
    from .assemble_faces import PREFIX,recipe_from_id
    if type(source_card_id)is not str or not source_card_id.startswith(PREFIX):return source_card_id
    recipe=recipe_from_id(source_card_id)
    registry.card(source_card_id)  # Complete registered projection and restrictions.
    return recipe.primary_card_id if recipe.half=='top' else recipe.secondary_card_id


def selected_summon_pool(registry,pool):
    return any(s.pool_key==pool.key and s.definition_validation=='selected_summon'
               for s in registry.generation_scopes.values())


def require_scope(registry,pool,query,*,current_class,source_card_id,policy,exclude_source_by_rule):
    scopes=tuple(s for s in registry.generation_scopes.values()if s.pool_key==pool.key)
    if not scopes:return
    coverage=coverage_source(registry,source_card_id)
    # Trusted pure inventory inspection may omit a source; actual generation
    # always sets exclude_source_by_rule=True and requires its native producer.
    for scope in scopes:
        if (scope.query==query and (scope.current_class is None or scope.current_class==current_class) and scope.policy==policy and
                (scope.source_card_id==coverage or source_card_id is None and not exclude_source_by_rule)):
            return scope
    from .registry import UnsupportedDefinitionError
    raise UnsupportedDefinitionError('Unreviewed generation scope: '+pool.id+'; source='+str(source_card_id)+'; class='+str(current_class))


def accepted_source_card(r,effect,current_card_id):
    """Typed accepted teaching keeps its original creator through transformation.

    The original memory target already binds the native Battlecry, physical
    student and recipient. Do not infer provenance from a similarly named card
    or borrow any unrelated historical Battlecry belonging to this entity.
    """
    if not r.registry.generation_scopes or type(r.game._generation_context)is not GenerationContext:return current_card_id
    key=(effect.pool_id,r.game._generation_context.target_id,r.game._generation_context.mode)
    if not any(s.pool_key==key for s in r.registry.generation_scopes.values()):return current_card_id
    from .student_teaching import StudentTeachingTarget,validate_target
    if type(getattr(effect,'memory_target',None))is StudentTeachingTarget:
        return validate_target(r.state,r.registry,effect,active=False).payload.card_id
    return current_card_id
