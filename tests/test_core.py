import numpy as np
import pytest
<<<<<<< HEAD
from PIL import Image
from seeallcolors import simulate_colorblindness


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
=======
from seeallcolors import simulate_colorblindness


def test_simulate_colorblindness_import():
    assert callable(simulate_colorblindness)


def test_simulate_colorblindness_not_implemented_yet():
    dummy_img = np.zeros((10, 10, 3), dtype=np.uint8)
    with pytest.raises((ValueError, NotImplementedError)):
        simulate_colorblindness(dummy_img, "protanopia")
>>>>>>> origin/main
