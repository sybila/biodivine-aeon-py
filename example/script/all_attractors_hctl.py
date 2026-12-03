from biodivine_aeon import *

# Shows how to enumerate all networks for which it holds that
# every attractor is contained in the `TARGET_SUBSPACE`.
# This accounts for both fixed-points and complex attractors.

# This is done using HCTL. In terms of performance, it should be
# comparable to just computing all attractors across all network
# admissible by the influence graph.

model = BooleanNetwork.from_aeon("""
a -?? a
a -?? b
b -?? a
b -?? b
""")

# Target subspace is `{ "a": False }`, so we require `a` to be false, and leave
# `b` unconstrained.
formula = HctlFormula("V{x}: (@{x}: (AG EF {x} => ~a))")

stg = AsynchronousGraph.mk_for_model_checking(model, formula)
valid_networks = ModelChecking.verify(stg, formula).colors()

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