from biodivine_aeon import *
import json

def test_bma_model_loading():
    model = BooleanNetwork.from_file("./tests/small-bma-model.json", repair_graph=True, binarize=True)

    assert model.variable_count() == 3 + 4 + 1
    assert model.explicit_parameter_count() == 0
    assert model.implicit_parameter_count() == 0
    for var in model.variables():
        assert model.get_update_function(var) is not None

def test_aeon_to_bma_round_trip():
    model = BooleanNetwork.from_file("./tests/model-myeloid-witness.aeon")

    print(model.to_bma_xml())

    model_json = BooleanNetwork.from_bma_json(model.to_bma_json())
    model_xml = BooleanNetwork.from_bma_xml(model.to_bma_xml())

    assert model_json.variable_count() == model.variable_count()
    assert model_json.regulation_count() == model.regulation_count()

    assert model_xml.variable_count() == model.variable_count()
    assert model_xml.regulation_count() == model.regulation_count()

    assert model_xml == model_json

def test_bma_dual_regulation_round_trip():
    """
    BMA has no dedicated "dual" relationship type, so a dual (non-monotonic) regulation
    is exported as a regular activation relationship (same as a regulation with an
    unspecified monotonicity). However, since the update function itself is preserved,
    the dual regulation is still recovered when the model is imported back.
    """
    bn = BooleanNetwork.from_aeon("""
        a -> a
        c -> c
        a -* b
        c -* b
        $b: (a & c) | (!a & !c)
        $a: a
        $c: c
    """)

    model = json.loads(bn.to_bma_json())
    relationships = [
        (r["FromVariable"], r["ToVariable"], r["Type"])
        for r in model["Model"]["Relationships"]
    ]
    assert relationships == [
        (0, 0, "Activator"),
        (0, 1, "Activator"),
        (2, 1, "Activator"),
        (2, 2, "Activator"),
    ]

    # The dual regulations are recovered from the update functions.
    assert BooleanNetwork.from_bma_json(bn.to_bma_json()).to_graph().regulation_strings() == [
        "v0_a_b1 -> v0_a_b1",
        "v0_a_b1 -* v1_b_b1",
        "v2_c_b1 -* v1_b_b1",
        "v2_c_b1 -> v2_c_b1",
    ]
    assert BooleanNetwork.from_bma_xml(bn.to_bma_xml()).to_graph().regulation_strings() == [
        "v0_a_b1 -> v0_a_b1",
        "v0_a_b1 -* v1_b_b1",
        "v2_c_b1 -* v1_b_b1",
        "v2_c_b1 -> v2_c_b1",
    ]
