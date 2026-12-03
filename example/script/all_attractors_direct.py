from biodivine_aeon import *

# Shows how to enumerate all networks for which it holds that
# every attractor is contained in the `TARGET_SUBSPACE`.
# This accounts for both fixed-points and complex attractors.

# This is done purely by "set operations" on the admissible networks
# and their attractors.

model = BooleanNetwork.from_aeon("""
a -?? a
a -?? b
b -?? a
b -?? b
""")

TARGET_SUBSPACE = { "a": False }

stg = AsynchronousGraph(model)
all_attractors = Attractors.attractors(stg)

invalid_networks = stg.mk_empty_colors()
for attr in all_attractors:
	outside = attr.minus(stg.mk_subspace(TARGET_SUBSPACE))
	invalid_networks = invalid_networks.union(outside.colors())

valid_networks = stg.mk_unit_colors().minus(invalid_networks)

i = 0
for item in valid_networks:
	i += 1
	# This should build a fully specified network corresponding to the solution
	bn = item.instantiate(model, infer_regulations=True)
	print(f"=== Solution {i} ===")
	print(bn.to_bnet())
	bn_stg = AsynchronousGraph(bn)
	attractor_sets = Attractors.attractors(bn_stg)
	print([ x.vertices().enclosing_named_subspace() for x in attractor_sets ])
	for attr in attractor_sets:
		for v in attr.vertices():
			assert v['a'] == False