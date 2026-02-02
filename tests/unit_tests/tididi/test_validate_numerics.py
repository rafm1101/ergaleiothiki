import numpy as np
import pytest

from ergaleiothiki.tididi.validate_numerics import _validate_broadcastable
from ergaleiothiki.tididi.validate_numerics import _validate_non_negative
from ergaleiothiki.tididi.validate_numerics import _validate_notna_finite
from ergaleiothiki.tididi.validate_numerics import _validate_positive


@pytest.mark.parametrize(
    "array",
    [0.0, np.array([0.0]), np.array([3.141, 0.0]), np.nan, np.inf],
)
def test_validate_non_negative_accepts_zero_and_positive(array):
    _validate_non_negative(array, "`array`")


@pytest.mark.parametrize(
    "array",
    [np.array([-1.0]), np.array([0.0, -3.141]), -np.inf],
)
def test_validate_non_negative_rejects_negative(array):
    with pytest.raises(ValueError, match="contains negative"):
        _validate_non_negative(array, "`array`")


@pytest.mark.parametrize(
    "array",
    [0.001, np.array([0.1]), np.array([3.141, 0.00001]), np.nan, np.inf],
)
def test_validate_positive_accepts_positive(array):
    _validate_positive(array, "`array`")


@pytest.mark.parametrize(
    "array",
    [np.array([-1.0]), np.array([0.0]), np.array([0.0, -3.141]), -np.inf],
)
def test_validate_positive_rejects_zero_and_negative(array):
    with pytest.raises(ValueError, match="contains non-positive"):
        _validate_positive(array, "`array`")


@pytest.mark.parametrize(
    "array",
    [0.0, np.array([0.0]), np.array([-3.141, 0.0]), []],
)
def test_validate_notna_finite_accepts_numerical_array_or_empty(array):
    _validate_notna_finite(array, "`array`")


@pytest.mark.parametrize(
    "array",
    [np.array([-1.0, np.nan]), np.array([0.0, np.inf]), -np.inf],
)
def test_validate_notna_finite_rejects_nan_and_inf(array):
    with pytest.raises(ValueError, match="contains NaN or infinite"):
        _validate_notna_finite(array, "`array`")


@pytest.mark.parametrize(
    "left, right",
    [(np.zeros((3, 1)), np.zeros((1, 4))), (1, np.zeros((1, 4))), (np.zeros((1, 4)), 1), (2, 1)],
)
def test_validate_broadcastable_accepts_compatible_shapes(left, right):
    _validate_broadcastable(left, right, "`array`")


@pytest.mark.parametrize(
    "left, right",
    [(np.zeros((3, 2)), np.zeros((1, 4)))],
)
def test_validate_broadcastable_rejects_incompatible_shapes(left, right):
    with pytest.raises(ValueError, match="broadcast-compatible"):
        _validate_broadcastable(left, right, "`array`")
