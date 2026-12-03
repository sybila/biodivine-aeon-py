from biodivine_aeon import *

# Shows how to enumerate all networks for which it holds that
# every minimal trap space is a subspace of the `TARGET_SUBSPACE`.

# This is done purely by "set operations" on the admissible networks
# and their percolated trap spaces. The general idea is to produce 
# the set of all trap spaces that are fully inside the target and are 
# thus "allowed". Then, any trap space that does not contain one of
# these "allowed" trap spaces is found, and eliminated (together with
# the network where it occurs).

TARGET_SUBSPACE = { "a": False }

model = BooleanNetwork.from_aeon("""
a -?? a
a -?? b
b -?? a
b -?? b
""")

ctx = SymbolicSpaceContext(model)
stg = AsynchronousGraph(model, ctx)
all_networks = stg.mk_unit_colors()

# All percolated trap spaces allowed in any candidate network.
all_percolated_trap_spaces = TrapSpaces.essential_symbolic(ctx, stg)

# The "target space", plus all of its subspaces.
target = ctx.mk_singleton(TARGET_SUBSPACE)
target_and_subspaces = ctx.mk_sub_spaces(target)

# Trap spaces inside target together with network candidates that enable them.
trap_spaces_in_target = all_percolated_trap_spaces.intersect_spaces(target_and_subspaces)

# Any subspace that contains a trap space inside target.
# All of these trap spaces are "ok", because they are either fully inside
# target (some of them minimal), or they contain a trap space inside target
# are thus not minimal.
contains_allowed_minimal_trap = ctx.mk_super_spaces(trap_spaces_in_target)

# Any subspace that does not contain an allowed minimal trap space.
# (in particular, this covers all minimal trap spaces that are fully outside 
# target, or intersecting target but not contained in it)
violating_trap_spaces = all_percolated_trap_spaces.minus(contains_allowed_minimal_trap)

violating_networks = violating_trap_spaces.colors()
valid_networks = all_networks.minus(violating_networks)

i = 0
for item in valid_networks:
	i += 1
	# This should build a fully specified network corresponding to the solution
	bn = item.instantiate(model, infer_regulations=True)
	print(f"=== Solution {i} ===")
	print(bn.to_bnet())
	bn_ctx = SymbolicSpaceContext(bn)
	bn_stg = AsynchronousGraph(bn, bn_ctx)
	minimal_traps = TrapSpaces.minimal_symbolic(bn_ctx, bn_stg).spaces()
	print([ x.to_named_dict() for x in minimal_traps ])
	for trap in minimal_traps:
		assert trap['a'] == False