import numpy as np
import pytest

from seeallcolors.core import correct_colors


def _pixel(r, g, b):
    """1x1 RGB 이미지 하나를 만든다."""
    return np.array([[[r, g, b]]], dtype=np.uint8)


def test_invalid_type_raises_value_error():
    img = _pixel(10, 20, 30)
    with pytest.raises(ValueError):
        correct_colors(img, img, "achromatopsia")


def test_shape_mismatch_raises_value_error():
    a = np.zeros((2, 2, 3), dtype=np.uint8)
    b = np.zeros((3, 3, 3), dtype=np.uint8)
    with pytest.raises(ValueError):
        correct_colors(a, b, "protanopia")


def test_non_rgb_raises_value_error():
    gray = np.zeros((2, 2), dtype=np.uint8)
    with pytest.raises(ValueError):
        correct_colors(gray, gray, "protanopia")


def test_output_shape_and_dtype():
    rng = np.random.default_rng(0)
    img = rng.integers(0, 256, size=(4, 5, 3), dtype=np.uint8)
    out = correct_colors(img, img, "deuteranopia")
    assert out.shape == (4, 5, 3)
    assert out.dtype == np.uint8


def test_no_lost_information_means_no_change():
    # 원본 == 시뮬레이션이면 잃은 정보가 0이므로 결과는 원본 그대로
    rng = np.random.default_rng(1)
    img = rng.integers(0, 256, size=(3, 3, 3), dtype=np.uint8)
    for t in ("protanopia", "deuteranopia", "tritanopia"):
        assert np.array_equal(correct_colors(img, img, t), img)


def test_protanopia_moves_red_error_to_blue_yellow_axis():
    # error = (150,50,100) - (110,100,90) = (40,-50,10)
    # R: 150 + 0.7*40 = 178,  G: 50,  B: 100 - 1.0*40 = 60
    out = correct_colors(_pixel(150, 50, 100), _pixel(110, 100, 90), "protanopia")
    assert out.tolist() == [[[178, 50, 60]]]


def test_deuteranopia_moves_green_error_to_blue_yellow_axis():
    # error = (200,100,50) - (170,160,50) = (30,-60,0)
    # R: 200 - 0.5*(-60) = 230,  G: 100,  B: 50 + 0.7*(-60) = 8
    out = correct_colors(_pixel(200, 100, 50), _pixel(170, 160, 50), "deuteranopia")
    assert out.tolist() == [[[230, 100, 8]]]


def test_tritanopia_moves_blue_error_to_red_green_axis():
    # error = (100,150,200) - (100,160,120) = (0,-10,80)
    # R: 100 + 1.0*80 = 180,  G: 150 - 0.7*80 = 94,  B: 200
    out = correct_colors(_pixel(100, 150, 200), _pixel(100, 160, 120), "tritanopia")
    assert out.tolist() == [[[180, 94, 200]]]


def test_result_is_clipped_to_valid_range():
    out = correct_colors(_pixel(255, 250, 250), _pixel(0, 0, 0), "protanopia")
    assert out.max() <= 255 and out.min() >= 0


def test_accepts_same_type_names_as_simulate():
    img = _pixel(150, 50, 100)
    sim = _pixel(110, 100, 90)
    expected = correct_colors(img, sim, "protanopia")
    for name in ("적색맹", "Protanopia", "  protanopia  "):
        assert np.array_equal(correct_colors(img, sim, name), expected)


def test_non_string_type_raises_value_error():
    img = _pixel(1, 2, 3)
    with pytest.raises(ValueError):
        correct_colors(img, img, 1)


def test_rgba_original_uses_first_three_channels():
    rgba = np.array([[[150, 50, 100, 255]]], dtype=np.uint8)
    sim = _pixel(110, 100, 90)
    out = correct_colors(rgba, sim, "protanopia")
    assert out.tolist() == [[[178, 50, 60]]]


def _pipeline(img, t, use_preserve):
    from seeallcolors.core import simulate_colorblindness
    sim = simulate_colorblindness(img, t)
    out = correct_colors(img, sim, t)
    if use_preserve:
        from seeallcolors.core import preserve_details
        out = preserve_details(img, out)
    return simulate_colorblindness(img, t), simulate_colorblindness(out, t)


@pytest.mark.parametrize("use_preserve", [False, True])
def test_pipeline_improves_contrast(use_preserve):
    # 팀원 2(simulate) -> 팀원 3(correct) [-> 팀원 4(preserve)] 연결 시
    # 헷갈리던 두 색이 색각 이상 시점에서 더 멀어져야 한다.
    cases = {
        "protanopia": [[[200, 30, 30], [30, 160, 30]]],    # 빨강 vs 초록
        "deuteranopia": [[[200, 30, 30], [30, 160, 30]]],  # 빨강 vs 초록
        "tritanopia": [[[30, 30, 200], [30, 160, 30]]],    # 파랑 vs 초록
    }
    for t, pixels in cases.items():
        img = np.array(pixels, dtype=np.uint8)
        try:
            before, after = _pipeline(img, t, use_preserve)
        except (ImportError, NotImplementedError):
            pytest.skip("simulate_colorblindness 또는 preserve_details 미구현")
        before, after = before.astype(float), after.astype(float)
        assert (np.linalg.norm(after[0, 0] - after[0, 1])
                > np.linalg.norm(before[0, 0] - before[0, 1]))


def test_inputs_are_not_modified():
    orig = _pixel(150, 50, 100)
    sim = _pixel(110, 100, 90)
    orig_copy, sim_copy = orig.copy(), sim.copy()
    correct_colors(orig, sim, "protanopia")
    assert np.array_equal(orig, orig_copy)
    assert np.array_equal(sim, sim_copy)