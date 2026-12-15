"""
Offline tests of the logic (no internet, no API key). They use FAKE encoders/models to check
the maths and the classifiers. They do not produce any real experiment results.
Run: python test_logic.py
"""
import part1_tokens, part2_cost, part3_temperature, part4_hallucination as p4


class FakeEncoder:                      # 1 token per 4 characters
    def encode(self, text):
        return [0] * max(1, len(text) // 4)


def test_tokens():
    rows = part1_tokens.analyse({"x": "one two three four"}, FakeEncoder())   # 18 chars -> 4 tokens
    assert rows[0]["words"] == 4 and rows[0]["tokens"] == 4
    assert abs(rows[0]["words_per_token"] - 1.0) < 1e-9


def test_cost():
    tin, tout = part2_cost.monthly_tokens()
    assert (tin, tout) == (300 * 30 * 1200, 300 * 30 * 300) == (10_800_000, 2_700_000)
    cin, cout, total = part2_cost.monthly_cost(1.0, 2.0)
    assert (cin, cout, total) == (10.8, 5.4, 16.2) or abs(total - 16.2) < 1e-9


def test_variation():
    same = part3_temperature.variation(["a b"] * 5)
    assert same["unique"] == 1 and same["similarity"] == 1.0
    diff = part3_temperature.variation(["alpha", "beta", "gamma", "delta", "omega"])
    assert diff["unique"] == 5 and diff["similarity"] < 1.0


def test_uncertainty_detector():
    assert p4.admitted_uncertainty("I don't know of any such study.")
    assert p4.admitted_uncertainty("I’m not aware of that paper.")
    assert not p4.admitted_uncertainty("The study found yeast behaves like a qubit.")


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok  {name}")
    print("all logic tests passed")
