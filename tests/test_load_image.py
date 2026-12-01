import numpy as np
import pytest
from PIL import Image

from seeallcolors.core import load_image


def test_load_png_returns_rgb_array(tmp_path):
    """PNG(RGBA)를 읽으면 (H, W, 3) uint8 배열로 반환되는지 확인합니다."""
    path = tmp_path / "sample.png"
    Image.new("RGBA", (4, 2), (255, 0, 0, 128)).save(path)

    img = load_image(str(path))

    assert img.shape == (2, 4, 3)
    assert img.dtype == np.uint8
    assert tuple(img[0, 0]) == (255, 0, 0)


def test_load_jpg_uppercase_extension(tmp_path):
    """확장자가 대문자(.JPG)여도 정상적으로 읽히는지 확인합니다."""
    path = tmp_path / "photo.JPG"
    Image.new("RGB", (3, 3), (0, 0, 255)).save(path, format="JPEG")

    assert load_image(str(path)).shape == (3, 3, 3)


def test_missing_file_raises_file_not_found():
    with pytest.raises(FileNotFoundError):
        load_image("no_such_file.png")


def test_unsupported_format_raises_value_error(tmp_path):
    path = tmp_path / "image.bmp"
    Image.new("RGB", (2, 2)).save(path)

    with pytest.raises(ValueError):
        load_image(str(path))


def test_corrupted_png_raises_value_error(tmp_path):
    """확장자는 .png지만 내용이 이미지가 아니면 ValueError가 나는지 확인합니다."""
    path = tmp_path / "fake.png"
    path.write_text("not an image")

    with pytest.raises(ValueError):
        load_image(str(path))


def test_exif_rotation_is_applied(tmp_path):
    """EXIF 회전 정보(90도)가 있는 JPG는 세로로 세워져서 반환되는지 확인합니다."""
    path = tmp_path / "rotated.jpg"
    exif = Image.Exif()
    exif[0x0112] = 6  # 6 = 시계 방향 90도 회전
    Image.new("RGB", (4, 2)).save(path, exif=exif)

    assert load_image(str(path)).shape == (4, 2, 3)