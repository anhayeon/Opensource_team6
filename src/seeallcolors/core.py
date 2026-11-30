import numpy as np
from PIL import Image

def simulate_colorblindness(image_data: object, colorblind_type: str) -> object:
    """선택한 색각 이상 유형(적색맹, 녹색맹, 청색맹)에서 어떻게 보이는지 시뮬레이션합니다.

    Args:
        image_data (object): 원본 이미지 데이터 객체.
        colorblind_type (str): 색각 이상 종류 ('protanopia', 'deuteranopia','tritanopia').

    Returns:
        object: 선택한 색각 이상 시각조건으로 렌더링된 시뮬레이션 이미지 데이터.

    Raises:
        ValueError: 올바르지 않은 색각이상 종류가 입력되었을 때 발생.

    Examples:
        >>> sim_img = simulate_colorblindness(img, "protanopia")
    """
    raise NotImplementedError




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
