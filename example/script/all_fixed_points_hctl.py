from biodivine_aeon import *

# Shows how to enumerate all networks for which it holds that
# every fixed point is contained in the `TARGET_SUBSPACE`.
# Complex attractor or non-trivial trap spaces are unconstrained.
# In particular, any network with no fixed points satisfies this
# requirement.

# This is done using HCTL. In terms of performance, it should be
# roughly similar to a direct computation, because the HCTL solver
# uses a similar algorithm internally, but there can be some overhead.

model = BooleanNetwork.from_aeon("""
a -?? a
a -?? b
b -?? a
b -?? b
""")

# Target subspace is `{ "a": False }`, so we require `a` to be false, and leave
# `b` unconstrained.
formula = HctlFormula("V{x}: (@{x}: (AX {x} => ~a))")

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
	fixed_points = FixedPoints.symbolic(bn_stg).vertices()
	print([ x.to_named_dict() for x in fixed_points ])
	for v in fixed_points:
		assert v['a'] == False