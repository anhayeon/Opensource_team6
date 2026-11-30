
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


    
# 팀원 4: 원본 이미지 밝기 및 보정 색상 유지 테스트
def test_preserve_details_brightness():
    original = np.full((2, 2, 3), 120, dtype=np.uint8)

    corrected = np.zeros((2, 2, 3), dtype=np.uint8)
    corrected[:] = [40, 90, 160]

    result = preserve_details(original, corrected)

    # 1. 이미지 크기와 자료형 검사
    assert result.shape == original.shape
    assert result.dtype == np.uint8

    # 2. 원본 밝기가 유지되는지 검사
    from PIL import Image

    original_y = np.asarray(
        Image.fromarray(original).convert("YCbCr")
    )[:, :, 0].astype(int)

    result_y = np.asarray(
        Image.fromarray(result).convert("YCbCr")
    )[:, :, 0].astype(int)

    np.testing.assert_allclose(result_y, original_y, atol=2)

    # 3. 보정 이미지의 색상 차이가 유지되는지 검사
    assert result[0, 0, 2] > result[0, 0, 0]

   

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
