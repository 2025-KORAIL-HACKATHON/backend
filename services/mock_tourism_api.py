# services/mock_tourism_api.py
"""
Mock 관광 API - 실제 API 연동 전까지 더미 데이터 사용
실제 API 연동 후에는 이 함수를 대체
"""

# Mock 관광 API 데이터 (강원도)
MOCK_RESTAURANTS = [
    {
        "name": "감성 카페 & 베이커리",
        "type": "카페",
        "region": "강원도",
        "keywords": "카페, 감성",
        "description": "강릉의 감성적인 카페, SNS 핫플"
    },
    {
        "name": "트렌디 핫플 카페",
        "type": "카페",
        "region": "강원도",
        "keywords": "SNS, 핫플",
        "description": "인생샷으로 유명한 핫플 카페"
    },
    {
        "name": "강원 산장 한정식",
        "type": "한정식",
        "region": "강원도",
        "keywords": "자연, 전통음식",
        "description": "자연 속에서 즐기는 전통 한정식"
    },
    {
        "name": "강릉 해변 해산물",
        "type": "해산물",
        "region": "강원도",
        "keywords": "해산물, 바다",
        "description": "신선한 해산물 전문점"
    },
    {
        "name": "강원도 향토음식점",
        "type": "향토음식",
        "region": "강원도",
        "keywords": "문화, 전통",
        "description": "강원도 전통 향토음식"
    },
    {
        "name": "옥계폭포 맛집",
        "type": "식당",
        "region": "강원도",
        "keywords": "자연, 경치",
        "description": "폭포 옆에서 즐기는 음식"
    },
    {
        "name": "스포츠 바",
        "type": "바",
        "region": "강원도",
        "keywords": "액티비티",
        "description": "활동적인 분위기의 스포츠 바"
    }
]

MOCK_TOURISM_SPOTS = [
    {
        "name": "강릉 카페 거리",
        "type": "관광지",
        "region": "강원도",
        "description": "감성적인 카페들이 모여있는 핫플 거리, SNS 인생샷 명소"
    },
    {
        "name": "강릉 정동진",
        "type": "해변",
        "region": "강원도",
        "description": "인생샷 명소로 유명한 해변, 일출 명소"
    },
    {
        "name": "설악산 국립공원",
        "type": "산/트레킹",
        "region": "강원도",
        "description": "자연경관이 아름다운 등산로, 래프팅 명소"
    },
    {
        "name": "소금강",
        "type": "계곡",
        "region": "강원도",
        "description": "경치가 좋은 계곡으로 자연 애호가들이 선호"
    },
    {
        "name": "오죽헌",
        "type": "문화유산",
        "region": "강원도",
        "description": "강릉의 전통 문화유산, 역사 학습 명소"
    },
    {
        "name": "강릉 경포대",
        "type": "관광지",
        "region": "강원도",
        "description": "해변의 경포대, 경치와 문화가 어우러진 명소"
    },
    {
        "name": "대관령 양떼목장",
        "type": "관광지",
        "region": "강원도",
        "description": "자연 속 양떼와 함께하는 힐링 명소"
    },
    {
        "name": "강원도 박물관",
        "type": "박물관",
        "region": "강원도",
        "description": "강원도의 역사와 문화를 배우는 박물관"
    },
    {
        "name": "용평 스키장",
        "type": "스키장",
        "region": "강원도",
        "description": "겨울 스포츠 액티비티 명소"
    },
    {
        "name": "청청원",
        "type": "카페",
        "region": "강원도",
        "description": "바다 전망이 있는 감성 카페"
    }
]


def get_mock_tourism_data(region):
    """Mock 관광 API 데이터 반환"""
    if region.lower() == "강원도":
        return {
            "restaurants": MOCK_RESTAURANTS,
            "tourism_spots": MOCK_TOURISM_SPOTS
        }
    else:
        # 다른 지역은 빈 데이터 반환
        return {
            "restaurants": [],
            "tourism_spots": []
        }


# ============================================================
# product_service.py에서 이 함수를 사용하도록 수정
# ============================================================
"""
product_service.py의 fetch_tourism_data_from_api 함수를 다음과 같이 수정:

def fetch_tourism_data_from_api(region):
    global TOURISM_API_CACHE
    
    if region in TOURISM_API_CACHE:
        print(f"✅ 캐시에서 {region} 관광 데이터 반환")
        return TOURISM_API_CACHE[region]
    
    try:
        # Mock API 사용 (실제 API 연동 전까지)
        from services.mock_tourism_api import get_mock_tourism_data
        result = get_mock_tourism_data(region)
        
        # 또는 실제 API 호출:
        # api_url = "http://apis.data.go.kr/B551011/TarRlteTarService1/areaBasedList1"
        # params = {
        #     "serviceKey": os.environ.get("TOURISM_API_KEY"),
        #     "areaCode": get_area_code(region),
        #     "numOfRows": 100,
        #     "_type": "json"
        # }
        # response = requests.get(api_url, params=params, timeout=10)
        # ...
        
        TOURISM_API_CACHE[region] = result
        print(f"✅ {region} 데이터 로드: 음식점 {len(result['restaurants'])}개, 관광지 {len(result['tourism_spots'])}개")
        return result
        
    except Exception as e:
        print(f"❌ 관광 데이터 처리 오류: {e}")
        return {"restaurants": [], "tourism_spots": []}
"""