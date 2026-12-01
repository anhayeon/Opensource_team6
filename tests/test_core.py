feat/preserve-details-ycbcr

import numpy as np
import pytest
from PIL import Image

from seeallcolors import simulate_colorblindness
from seeallcolors.core import preserve_details


# ========================================
# 팀원 2: 색각 이상 시뮬레이션 테스트
# ========================================

def test_simulate_colorblindness_protanopia():
    """영문('protanopia') 및 한글('적색맹') 입력 모두 동일하게 적색맹 시뮬레이션 결과를 반환하는지 검증합니다."""
    red_img = np.zeros((10, 10, 3), dtype=np.uint8)
    red_img[:, :, 0] = 255

    res_en = simulate_colorblindness(red_img, "protanopia")
    res_ko = simulate_colorblindness(red_img, "적색맹")

    assert res_en.shape == (10, 10, 3)
    assert res_en.dtype == np.uint8
    assert np.array_equal(res_en, res_ko)
    assert res_en[0, 0, 0] == 144
    assert res_en[0, 0, 1] == 142
    assert res_en[0, 0, 2] == 0


def test_simulate_colorblindness_pil_image():
    """PIL.Image 객체 입력 시 PIL.Image 객체로 정상 반환되는지 검증합니다."""
    pil_img = Image.new("RGB", (8, 8), color=(0, 255, 0))
    result = simulate_colorblindness(pil_img, "녹색맹")

    assert isinstance(result, Image.Image)
    assert result.size == (8, 8)


def test_simulate_colorblindness_invalid_type():
    """지원하지 않는 색각 이상 유형 입력 시 ValueError가 발생하는지 검증합니다."""
    dummy_img = np.zeros((10, 10, 3), dtype=np.uint8)
    with pytest.raises(ValueError):
        simulate_colorblindness(dummy_img, "잘못된유형")


# ========================================
# 팀원 4: 원본 디테일 및 명암 합성 테스트
# ========================================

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

