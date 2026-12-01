import numpy as np
import pytest
from PIL import Image

from seeallcolors.core import save_corrected_image


def test_save_png_returns_true_and_creates_file(tmp_path):
    img = np.zeros((10, 10, 3), dtype=np.uint8)
    out = tmp_path / "result.png"

    assert save_corrected_image(img, str(out)) is True
    assert out.exists()


def test_saved_image_keeps_size_and_color(tmp_path):
    img = np.full((4, 6, 3), [255, 0, 0], dtype=np.uint8)
    out = tmp_path / "red.png"

    save_corrected_image(img, str(out))
    saved = np.asarray(Image.open(out))

    assert saved.shape == (4, 6, 3)
    assert (saved == [255, 0, 0]).all()


def test_save_1x1_image(tmp_path):
    img = np.zeros((1, 1, 3), dtype=np.uint8)
    out = tmp_path / "tiny.jpg"

    assert save_corrected_image(img, str(out)) is True


def test_unsupported_extension_raises_value_error(tmp_path):
    img = np.zeros((2, 2, 3), dtype=np.uint8)

    with pytest.raises(ValueError):
        save_corrected_image(img, str(tmp_path / "result.gif"))