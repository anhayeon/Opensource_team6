import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

def simulate_colorblindness(image_data: object, colorblind_type: str) -> object:
    """선택한 색각 이상 유형(적색맹, 녹색맹, 청색맹)에서 어떻게 보이는지 시뮬레이션합니다.

    Args:
        image_data (object): 원본 이미지 데이터 객체.
        colorblind_type (str): 색각 이상 종류 ('protanopia', 'deuteranopia', 'tritanopia').

    Returns:
        object: 선택한 색각 이상 시각 조건으로 렌더링된 시뮬레이션 이미지 데이터.

    Raises:
        ValueError: 올바르지 않은 색각 이상 종류가 입력되었을 때 발생.

    Examples:
        >>> sim_img = simulate_colorblindness(img, "protanopia")
    """
    type_aliases = {
        "protanopia": "protanopia",
        "적색맹": "protanopia",
        "deuteranopia": "deuteranopia",
        "녹색맹": "deuteranopia",
        "tritanopia": "tritanopia",
        "청색맹": "tritanopia",
    }

    matrices = {
        "protanopia": np.array([
            [0.567, 0.433, 0.000],
            [0.558, 0.442, 0.000],
            [0.000, 0.242, 0.758],
        ], dtype=np.float32),
        "deuteranopia": np.array([
            [0.625, 0.375, 0.000],
            [0.700, 0.300, 0.000],
            [0.000, 0.300, 0.700],
        ], dtype=np.float32),
        "tritanopia": np.array([
            [0.950, 0.050, 0.000],
            [0.000, 0.433, 0.567],
            [0.000, 0.475, 0.525],
        ], dtype=np.float32),
    }

    if not isinstance(colorblind_type, str):
        raise ValueError("colorblind_type은 문자열이어야 합니다.")

    normalized_type = type_aliases.get(colorblind_type.strip().lower())
    if normalized_type is None:
        raise ValueError(
            f"지원하지 않는 색각 이상 유형입니다: '{colorblind_type}'. "
            "'protanopia'(적색맹), 'deuteranopia'(녹색맹), 'tritanopia'(청색맹) 중 하나를 입력하세요."
        )

    is_pil = isinstance(image_data, Image.Image)
    arr = np.asarray(image_data.convert("RGB") if is_pil else image_data, dtype=np.float32)

    if arr.ndim != 3 or arr.shape[2] < 3:
        raise ValueError("입력 이미지는 3채널 RGB 형식(H, W, 3)이어야 합니다.")

    rgb = arr[..., :3]
    simulated = np.clip(rgb @ matrices[normalized_type].T, 0, 255).astype(np.uint8)

    if is_pil:
        return Image.fromarray(simulated)
    return simulated




def preserve_details(original_data: object, corrected_data: object) -> object:
    """원본 이미지의 명암, 윤곽선, 질감 정보를 보정 이미지에 합성합니다.

    Args:
        original_data (object): 보정 전 원본 RGB 이미지 데이터.
        corrected_data (object): 색상 보정이 적용된 RGB 이미지 데이터.

    Returns:
        object: 원본의 밝기 및 명암 디테일과 보정된 색상 정보를
            결합한 RGB 이미지 데이터 (NumPy Array, uint8).

    Raises:
        ValueError: 두 이미지의 크기가 다르거나 RGB 형식이 아닐 때 발생.
        TypeError: 이미지 데이터가 uint8 형식이 아닐 때 발생.

    Examples:
        >>> final_img = preserve_details(original_img, corrected_img)
    """

    # 1. 원본과 보정 이미지를 NumPy 배열로 변환
    original = np.asarray(original_data)
    corrected = np.asarray(corrected_data)

    # 2. 두 이미지의 크기가 동일한지 검사
    if original.shape != corrected.shape:
        raise ValueError("원본과 보정 이미지의 크기가 같아야 합니다.")

    # 3. RGB 이미지 형식인지 검사
    if original.ndim != 3 or original.shape[2] != 3:
        raise ValueError("RGB 이미지 데이터가 필요합니다.")

    # 4. 데이터 형식 검사
    if original.dtype != np.uint8 or corrected.dtype != np.uint8:
        raise TypeError("이미지 데이터는 uint8 형식이어야 합니다.")

    # 5. RGB 이미지를 YCbCr 색 공간으로 변환
    original_ycbcr = Image.fromarray(original).convert("YCbCr")
    corrected_ycbcr = Image.fromarray(corrected).convert("YCbCr")

    # 6. 원본 이미지에서 밝기 채널 추출
    y, _, _ = original_ycbcr.split()

    # 7. 보정 이미지에서 색차 채널 추출
    _, cb, cr = corrected_ycbcr.split()

    # 8. 원본 밝기와 보정 색상 합성
    merged = Image.merge("YCbCr", (y, cb, cr))

    # 9. 최종 RGB 이미지 배열 반환
    result = merged.convert("RGB")

    return np.array(result, dtype=np.uint8)




def load_image(image_path: str):
    """입력 이미지 파일(JPG, PNG)을 읽어 색상 처리용 배열 데이터로 변환합니다.

    Args:
        image_path (str): 읽어올 이미지 파일의 경로.

    Returns:
        object: RGB 색상 정보가 포함된 이미지 데이터 객체 (NumPy Array 등).

    Raises:
        FileNotFoundError: 지정한 경로에 이미지 파일이 없을 때 발생.
        ValueError: 지원하지 않는 파일 형식(JPG, PNG 외)일 때 발생.

    Examples:
        >>> img = load_image("sample.png")
        >>> img is not None
        True
    """
    # 1. 파일이 실제로 있는지 확인
    if not os.path.isfile(image_path):
        raise FileNotFoundError(f"이미지 파일을 찾을 수 없습니다: {image_path}")

    # 2. 확장자 검사 (대소문자 구분 없이 .jpg, .jpeg, .png만 허용)
    ext = os.path.splitext(image_path)[1].lower()
    if ext not in (".jpg", ".jpeg", ".png"):
        raise ValueError(f"지원하지 않는 파일 형식입니다: {ext} (JPG, PNG만 가능)")

    # 3. Pillow로 열기 (확장자만 png/jpg이고 내용이 이미지가 아니면 ValueError)
    try:
        img = Image.open(image_path)
    except UnidentifiedImageError:
        raise ValueError(f"이미지 파일을 읽을 수 없습니다: {image_path}")

    with img:
        # 4. 휴대폰 사진의 회전 정보(EXIF)를 반영해 똑바로 세우기
        img = ImageOps.exif_transpose(img)
        # 5. RGB로 통일한 뒤 NumPy 배열(H, W, 3), uint8로 변환
        return np.array(img.convert("RGB"), dtype=np.uint8)


def save_corrected_image(image_data: object, output_path: str) -> bool:
    """색상 보정이 끝난 최종 이미지 데이터를 지정한 파일 경로에 저장합니다.

    Args:
        image_data (object): 저장할 최종 이미지 데이터 (H x W x 3 RGB NumPy 배열).
        output_path (str): 저장할 파일 경로 및 파일명 (예: 'result.png').

    Returns:
        bool: 파일 저장 성공 여부 (성공 시 True).

    Raises:
        ValueError: 지원하지 않는 파일 형식(PNG, JPG 외)일 때 발생.
        PermissionError: 저장 경로에 쓰기 권한이 없을 때 발생.

    Examples:
        >>> save_corrected_image(final_data, "output.png")
        True
    """
    path = Path(output_path)
    if path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        raise ValueError(f"지원하지 않는 파일 형식입니다: {path.suffix}")

    array = np.asarray(image_data)
    if array.dtype != np.uint8:
        array = np.clip(array, 0, 255).astype(np.uint8)

    Image.fromarray(array).save(path)
    return True


import numpy as np

# 색각 이상 사용자가 잃는 채널의 오차(error)를, 그 사용자가 볼 수 있는 색 축으로 옮기는 행렬.
#   적색맹: 빨강 오차 -> 빨강 +0.7배, 파랑 -1.0배   (파랑-노랑 축으로 이동)
#   녹색맹: 초록 오차 -> 빨강 -0.5배, 파랑 +0.7배   (파랑-노랑 축으로 이동)
#   적·녹색맹 모두 빨간 쪽 색은 더 노랗게, 초록 쪽 색은 더 푸르게 바뀐다.
#   청색맹: 파랑 오차 -> 빨강 +1.0배, 초록 -0.7배   (빨강-초록 축으로 이동)
# 한 채널은 올리고 다른 채널은 내려서 밝기 변화를 줄였다. 그래서 다음 단계인
# preserve_details(원본 밝기 Y 유지, 색차 Cb·Cr만 사용)를 거쳐도 보정 효과가 남는다.
# 행렬 M의 행 = 출력 채널(R, G, B), 열 = 오차 채널(R, G, B).
_SHIFT_MATRICES = {
    "protanopia": np.array([[0.7, 0.0, 0.0],
                            [0.0, 0.0, 0.0],
                            [-1.0, 0.0, 0.0]]),
    "deuteranopia": np.array([[0.0, -0.5, 0.0],
                              [0.0, 0.0, 0.0],
                              [0.0, 0.7, 0.0]]),
    "tritanopia": np.array([[0.0, 0.0, 1.0],
                            [0.0, 0.0, -0.7],
                            [0.0, 0.0, 0.0]]),
}

# simulate_colorblindness 와 같은 이름을 받도록 맞춘 별칭 표
_CORRECTION_TYPE_ALIASES = {
    "protanopia": "protanopia", "적색맹": "protanopia",
    "deuteranopia": "deuteranopia", "녹색맹": "deuteranopia",
    "tritanopia": "tritanopia", "청색맹": "tritanopia",
}


def correct_colors(original_data: np.ndarray, simulated_data: np.ndarray,
                   colorblind_type: str) -> np.ndarray:
    """구분하기 어려운 색 차이를 해당 유형이 인식할 수 있는 색 영역으로 옮깁니다.

    원본과 시뮬레이션 이미지의 차이(색각 이상 사용자가 잃는 색 정보)를 구한 뒤,
    그 차이를 해당 유형이 볼 수 있는 색 축으로 옮겨 원본에 더합니다(Daltonization).

    Args:
        original_data (numpy.ndarray): 원본 RGB 이미지. 모양 (H, W, 3), 값 0~255.
        simulated_data (numpy.ndarray): ``simulate_colorblindness`` 의 결과.
            ``original_data`` 와 모양이 같아야 합니다.
        colorblind_type (str): 색각 이상 종류
            ('protanopia', 'deuteranopia', 'tritanopia').
            '적색맹', '녹색맹', '청색맹'도 허용하며 대소문자·앞뒤 공백은 무시합니다.

    Returns:
        numpy.ndarray: 보정된 RGB 이미지. 모양 (H, W, 3), dtype uint8.
        입력이 RGBA이면 앞 3채널만 사용합니다. 입력 배열은 수정하지 않습니다.

    Raises:
        ValueError: 지원하지 않는 색각 이상 종류이거나, 두 이미지의 크기가
            다르거나, 3채널 이상의 (H, W, C) 배열이 아닐 때 발생.

    Examples:
        >>> import numpy as np
        >>> gray = np.full((1, 1, 3), 128, dtype=np.uint8)
        >>> correct_colors(gray, gray, "protanopia").tolist()
        [[[128, 128, 128]]]
    """
    if not isinstance(colorblind_type, str):
        raise ValueError("colorblind_type은 문자열이어야 합니다.")
    cvd_type = _CORRECTION_TYPE_ALIASES.get(colorblind_type.strip().lower())
    if cvd_type is None:
        raise ValueError(
            f"지원하지 않는 색각 이상 유형입니다: '{colorblind_type}'. "
            "'protanopia'(적색맹), 'deuteranopia'(녹색맹), "
            "'tritanopia'(청색맹) 중 하나를 입력하세요."
        )

    original = np.asarray(original_data)
    simulated = np.asarray(simulated_data)

    for arr in (original, simulated):
        if arr.ndim != 3 or arr.shape[2] < 3:
            raise ValueError("입력 이미지는 3채널 RGB 형식(H, W, 3)이어야 합니다.")

    # RGBA 등은 simulate_colorblindness 와 같이 앞 3채널(RGB)만 사용
    original = original[..., :3].astype(np.float64)
    simulated = simulated[..., :3].astype(np.float64)

    if original.shape != simulated.shape:
        raise ValueError("원본과 시뮬레이션 이미지의 크기가 같아야 합니다.")

    error = original - simulated                    # 잃어버린 색 정보
    shifted = error @ _SHIFT_MATRICES[cvd_type].T   # 픽셀마다 M @ error
    result = original + shifted

    return np.clip(np.rint(result), 0, 255).astype(np.uint8)