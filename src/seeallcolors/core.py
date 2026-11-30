import numpy as np
from PIL import Image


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
    """원본 이미지의 밝기와 세부 정보를 보정 이미지에 반영합니다.

    Args:
        original_data (object): 보정 전 원본 이미지 데이터.
        corrected_data (object): 색상 보정이 적용된 이미지 데이터.

    Returns:
        object: 원본의 밝기 차이를 반영한 RGB 이미지 배열.
    Examples:
        >>> final_img = preserve_details(original_img, corrected_img)
    """
    original = np.asarray(original_data)
    corrected = np.asarray(corrected_data)

    if original.shape != corrected.shape:
        raise ValueError("원본과 보정 이미지의 크기가 같아야 합니다.")

    if original.ndim != 3 or original.shape[2] != 3:
        raise ValueError("RGB 이미지 데이터가 필요합니다.")

    original = original.astype(np.float32)
    corrected = corrected.astype(np.float32)

    weights = np.array([0.2126, 0.7152, 0.0722])

    original_luma = np.sum(original * weights, axis=2, keepdims=True)
    corrected_luma = np.sum(corrected * weights, axis=2, keepdims=True)

    result = corrected + (original_luma - corrected_luma)

    return np.clip(np.rint(result), 0, 255).astype(np.uint8)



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
    raise NotImplementedError


def save_corrected_image(image_data: object, output_path: str) -> bool:
    """색상 보정이 끝난 최종 이미지 데이터를 지정한 파일 경로에 저장합니다.

    Args:
        image_data (object): 저장할 최종 이미지 데이터.
        output_path (str): 저장할 파일 경로 및 파일명 (예: 'result.png').

    Returns:
        bool: 파일 저장 성공 여부 (성공 시 True).

    Raises:
        PermissionError: 저장 경로에 쓰기 권한이 없을 때 발생.

    Examples:
        >>> save_corrected_image(final_data, "output.png")
        True
    """
    raise NotImplementedError


def correct_colors(simulated_data: object, colorblind_type: str) -> object:
    """구분하기 어려운 색 차이를 해당 유형이 인식할 수 있는 색 영역으로 이동 및 재배치합니다.

    Args:
        simulated_data (object): 시뮬레이션 또는 원본 이미지 데이터 객체.
        colorblind_type (str): 보정 목표가 되는 색각 이상 종류 ('protanopia', 'deuteranopia', 'tritanopia').

    Returns:
        object: 색상 정보 구분이 개선되고 보정이 완료된 새 이미지 데이터 객체.

    Raises:
        ValueError: 지원하지 않는 색각 이상 종류가 입력되었을 때 발생.

    Examples:
        >>> corrected_img = correct_colors(sim_img, "protanopia")
        >>> corrected_img is not None
        True
    """
    raise NotImplementedError
