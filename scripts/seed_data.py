# seed_data.py
import json
from datetime import date, datetime
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from db_config import Base # Base 임포트 가정
from models.users import User
from models.user_profile import UserProfile
from models.companion_preferences import CompanionPreference # 모든 모델 임포트
from models.purchase_history import PurchaseHistory # PurchaseHistory 임포트

# --- 1. 나잇대 매핑 함수 (이전 논의 반영) ---
def map_age_range(age_group):
    if '10대' in age_group: return 10, 19
    if '20대' in age_group: return 20, 29
    if '30대' in age_group: return 30, 39
    if '40대' in age_group: return 40, 49
    if '50대 이상' in age_of_group: return 50, 99
    return 0, 99

# --- 2. 더미 데이터 정의 (통합) ---
# 기존 JSON 데이터와 PurchaseHistory 데이터를 통합합니다.
DUMMY_DATA = {
    # '10대'는 연령 필터가 없으므로 '20대'로 가정하여 추가
    "USER_PROFILES": {
        "1": {
            "user_id": 1, "my_nick_name": "여행가A", "my_gender": "여성", "my_birth": "1993-05-15", 
            "my_residential_area": "서울", "my_other_note": "금연, 음주 가능", "my_wakeup_type": "아침형", 
            "my_preference_keywords": "자연과 힐링, 미술관", "my_duration_type": "2박", "my_region": "제주",
            "my_schedule_intensity": "느긋하게", "my_travel_personnel": 2, "my_accompaniment_type": "친구",
            "my_mbti_type": "ENFP", "my_food_preference": "한식", "is_verified": True
        },
        "2": {
            "user_id": 2, "my_nick_name": "탐험가B", "my_gender": "남성", "my_birth": "1990-10-20", 
            "my_residential_area": "경기", "my_other_note": "흡연 가능, 금주", "my_wakeup_type": "저녁형", 
            "my_preference_keywords": "액티비티, 맛집 탐방", "my_duration_type": "3박 이상", "my_region": "강원",
            "my_schedule_intensity": "빡빡하게", "my_travel_personnel": 3, "my_accompaniment_type": "가족",
            "my_mbti_type": "ISTP", "my_food_preference": "양식, 중식", "is_verified": True
        },
        "3": {
            "user_id": 3, "my_nick_name": "일상공유C", "my_gender": "여성", "my_birth": "1980-01-01", 
            "my_residential_area": "부산", "my_other_note": "금연, 금주", "my_wakeup_type": "유연함", 
            "my_preference_keywords": "힐링, 조용한 휴식", "my_duration_type": "당일", "my_region": "경남",
            "my_schedule_intensity": "매우 느긋하게", "my_travel_personnel": 1, "my_accompaniment_type": "나홀로",
            "my_mbti_type": "ISFJ", "my_food_preference": "기타 (채식)", "is_verified": True
        }
    },
    "COMPANION_PREFERENCES": {
        "1": { "user_id": 1, "preferred_gender": "남성", "preferred_age_group": "30대", "preferred_region": "지역 무관"
        },
        "2": { "user_id": 2, "preferred_gender": "여성", "preferred_age_group": "20대", "preferred_region": "서울"
               },
        "3": { "user_id": 3, "preferred_gender": "무관", "preferred_age_group": "40대", "preferred_region": "부산, 경남"
               }
    }
}

PURCHASE_DATA = [
    # User 1: 힐링/역사 취향 (고급 빌라, 한옥 구매 이력)
    {'user_id': 1, 'product_id': 101, 'amount': 500000.0, 'purchase_date': datetime(2025, 11, 15)},
    {'user_id': 1, 'product_id': 105, 'amount': 180000.0, 'purchase_date': datetime(2025, 11, 28)},
    # User 2: 액티브/가성비 취향 (캠핑, 오션뷰 구매 이력)
    {'user_id': 2, 'product_id': 103, 'amount': 80000.0, 'purchase_date': datetime(2025, 12, 1)},
    {'user_id': 2, 'product_id': 102, 'amount': 120000.0, 'purchase_date': datetime(2025, 12, 5)},
    # User 3: 고급/낭만 취향 (요트투어 구매 이력)
    {'user_id': 3, 'product_id': 106, 'amount': 250000.0, 'purchase_date': datetime(2025, 11, 20)},
]


# --- 3. 초기화 로직 ---
def init_db_and_seed_data(engine):
    """DB 스키마 생성 및 더미 데이터를 삽입합니다."""
    
    # 1. 스키마 생성
    Base.metadata.create_all(bind=engine)
    print("✅ 모든 테이블 생성 완료.")
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 2. 데이터 삽입
        print("--- 더미 데이터 삽입 시작 ---")
        
        for user_id_str, profile_data in DUMMY_DATA['USER_PROFILES'].items():
            user_id = int(user_id_str)
            prefs_data = DUMMY_DATA['COMPANION_PREFERENCES'].get(user_id_str, {})
            
            # 2-1. User 테이블
            user = User(
                user_id=user_id,
                username=profile_data['my_nick_name'],
                email=f"user{user_id}@example.com"
            )
            db.add(user)
            db.flush()
            
            # 2-2. UserProfile 테이블
            birth_date_obj = date.fromisoformat(profile_data['my_birth'])
            profile = UserProfile(
                user_id=user_id,
                my_nick_name=profile_data['my_nick_name'],
                my_gender=profile_data['my_gender'],
                my_birth=birth_date_obj,
                my_residential_area=profile_data['my_residential_area'],
                my_other_note=profile_data['my_other_note'],
                my_wakeup_type=profile_data['my_wakeup_type'],
                my_preference_keywords=profile_data['my_preference_keywords'],
                my_duration_type=profile_data['my_duration_type'],
                my_region=profile_data['my_region'],
                my_schedule_intensity=profile_data['my_schedule_intensity'],
                my_travel_personnel=profile_data['my_travel_personnel'],
                my_accompaniment_type=profile_data['my_accompaniment_type'],
                my_mbti_type=profile_data['my_mbti_type'],
                my_food_preference=profile_data['my_food_preference'],
                is_verified=profile_data['is_verified']
            )
            db.add(profile)
            
            # 2-3. CompanionPreference 테이블
            min_age, max_age = map_age_range(prefs_data.get('preferred_age_group', '무관'))
            preference = CompanionPreference(
                user_id=user_id,
                preferred_gender=prefs_data.get('preferred_gender', '무관'),
                preferred_min_age=min_age,
                preferred_max_age=max_age,
                preferred_region=prefs_data.get('preferred_region', '지역 무관'),
                preferred_companion_type=prefs_data.get('preferred_companion_type', '자유로운 동행'),
                avoid_companion_type=prefs_data.get('avoid_companion_type', '없음')
            )
            db.add(preference)

        # 2-4. PurchaseHistory 테이블
        for data in PURCHASE_DATA:
             purchase = PurchaseHistory(**data)
             db.add(purchase)
             
        db.commit()
        print(f"✅ 총 {len(DUMMY_DATA['USER_PROFILES'])}명의 사용자 프로필 및 구매 내역 삽입 완료.")

    except Exception as e:
        db.rollback()
        print(f"❌ 데이터베이스 삽입 중 오류 발생: {e}")
    finally:
        db.close()