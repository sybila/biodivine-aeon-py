from biodivine_aeon import *

# Shows how to enumerate all networks for which it holds that
# every fixed point is contained in the `TARGET_SUBSPACE`.
# Complex attractor or non-trivial trap spaces are unconstrained.
# In particular, any network with no fixed points satisfies this
# requirement.

# This is done purely by "set operations" on the admissible networks
# and their fixed points.

model = BooleanNetwork.from_aeon("""
a -?? a
a -?? b
b -?? a
b -?? b
""")

TARGET_SUBSPACE = { "a": False }

stg = AsynchronousGraph(model)

all_fixed_points = FixedPoints.symbolic(stg)
forbidden_fixed_points = all_fixed_points.minus(stg.mk_subspace(TARGET_SUBSPACE))

valid_networks = stg.mk_unit_colors().minus(forbidden_fixed_points.colors())

i = 0
for item in valid_networks:
	i += 1
	# This should build a fully specified network corresponding to the solution
	bn = item.instantiate(model, infer_regulations=True)
	print(f"=== Solution {i} ===")
	print(bn.to_bnet())
	bn_stg = AsynchronousGraph(bn)
	fixed_points = FixedPoints.symbolic(bn_stg).vertices()
	print([ x.to_named_dict() for x in fixed_points ])
	for v in fixed_points:
		assert v['a'] == False