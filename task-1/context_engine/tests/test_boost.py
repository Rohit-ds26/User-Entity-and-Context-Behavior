import sys, os
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from context_engine.context_boost import compute_boost_map, KNOWN_PRODUCTS
from context_engine.tests.test_data import CASES


@pytest.mark.parametrize("name,ctx,expected", CASES)
def test_boost_cases(name, ctx, expected):
    result = compute_boost_map(ctx)["boost_map"]
    for key, val in expected.items():
        assert result[key] == pytest.approx(val, abs=1e-4), f"[{name}] {key}"


def test_output_has_all_products():
    result = compute_boost_map({})["boost_map"]
    for p in KNOWN_PRODUCTS:
        assert f"product:{p}" in result


def test_stacked_boost():
    ctx = {"active_product": "insurance",
           "recent_queries": ["insurance premium", "life insurance", "term insurance"]}
    assert compute_boost_map(ctx)["boost_map"]["product:insurance"] == pytest.approx(1.2)


def test_invalid_context_type():
    with pytest.raises(TypeError):
        compute_boost_map("bad input")


def test_invalid_recent_queries():
    with pytest.raises(ValueError):
        compute_boost_map({"recent_queries": "check balance"})
