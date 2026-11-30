
import numpy as np
import pytest

from seeallcolors import simulate_colorblindness
from seeallcolors.core import preserve_details


# 팀원 2: 색각 이상 시뮬레이션 테스트
def test_simulate_colorblindness_import():
    assert callable(simulate_colorblindness)


def test_simulate_colorblindness_not_implemented_yet():
    dummy_img = np.zeros((10, 10, 3), dtype=np.uint8)

    with pytest.raises((ValueError, NotImplementedError)):
        simulate_colorblindness(dummy_img, "protanopia")


# 팀원 4: 원본 이미지 밝기 보존 테스트
def test_preserve_details_brightness():
    original = np.full((2, 2, 3), 120, dtype=np.uint8)
    corrected = np.full((2, 2, 3), 60, dtype=np.uint8)

    result = preserve_details(original, corrected)

    assert result.shape == original.shape
    assert result.dtype == np.uint8
    np.testing.assert_array_equal(result, original)


# 팀원 4: 이미지 크기 검사 테스트
def test_preserve_details_invalid_shape():
    original = np.zeros((2, 2, 3), dtype=np.uint8)
    corrected = np.zeros((3, 3, 3), dtype=np.uint8)

    with pytest.raises(ValueError):
        preserve_details(original, corrected)


# 팀원 4: RGB 채널 검사 테스트
def test_preserve_details_invalid_channels():
    original = np.zeros((2, 2), dtype=np.uint8)
    corrected = np.zeros((2, 2), dtype=np.uint8)

    with pytest.raises(ValueError):
        preserve_details(original, corrected)
