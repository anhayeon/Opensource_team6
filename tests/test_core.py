
import numpy as np
import pytest

from seeallcolors.core import preserve_details


# 1. 원본 이미지의 밝기가 반영되는지 테스트
def test_preserve_details_brightness():
    original = np.full((2, 2, 3), 120, dtype=np.uint8)
    corrected = np.full((2, 2, 3), 60, dtype=np.uint8)

    result = preserve_details(original, corrected)

    assert result.shape == original.shape
    assert result.dtype == np.uint8
    np.testing.assert_array_equal(result, original)


# 2. 이미지 크기가 다를 때 오류 발생 테스트
def test_preserve_details_invalid_shape():
    original = np.zeros((2, 2, 3), dtype=np.uint8)
    corrected = np.zeros((3, 3, 3), dtype=np.uint8)

    with pytest.raises(ValueError):
        preserve_details(original, corrected)


# 3. RGB가 아닌 이미지 입력 테스트
def test_preserve_details_invalid_channels():
    original = np.zeros((2, 2), dtype=np.uint8)
    corrected = np.zeros((2, 2), dtype=np.uint8)

    with pytest.raises(ValueError):
        preserve_details(original, corrected)
