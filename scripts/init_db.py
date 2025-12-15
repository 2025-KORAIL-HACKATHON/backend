# scripts/init_db.py

import sys
import os

# ----------------------------------------------------------------------
# 1. db_config.py 및 models 파일을 찾기 위해 경로 설정
# 현재 파일의 부모 디렉토리(KORAIL_TRACTION)를 시스템 경로에 추가하여 
# db_config나 models 폴더를 찾을 수 있게 합니다.
# ----------------------------------------------------------------------
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# ----------------------------------------------------------------------
# 2. DB 설정 및 모델 임포트
# Base.metadata.create_all()이 테이블 생성 순서를 알 수 있도록, 
# 부모 테이블(User)을 먼저 임포트하고 자식 테이블들을 임포트합니다.
# ----------------------------------------------------------------------
from db_config import engine, Base 

# 1) 부모 테이블: User (다른 테이블이 참조하는 키를 가집니다)
from models.users import User 

# 2) 자식 테이블: UserProfile 및 PurchaseHistory (User 테이블의 user_id를 참조합니다)
from models.user_profile import UserProfile 
from models.purchase_history import PurchaseHistory 


def init_db():
    """
    정의된 모든 SQLAlchemy 모델을 기반으로 데이터베이스에 테이블을 생성합니다.
    """
    try:
        print("💡 데이터베이스 스키마 생성을 시작합니다...")
        
        # 🚨🚨🚨 임시: 모든 테이블을 강제로 삭제하고 시작합니다. 🚨🚨🚨
        print("💡 기존 테이블 삭제 (DROP ALL) 중...")
        Base.metadata.drop_all(bind=engine) 
        
        # Base에 연결된 모든 모델 정의를 바탕으로 테이블을 생성합니다.
        Base.metadata.create_all(bind=engine)
        
        print("✅ 데이터베이스 스키마(테이블)가 성공적으로 생성되었습니다.")
        
    except Exception as e:
        # 🚨🚨🚨 이 줄이 'except' 다음 줄이며, 4칸 들여쓰기가 되어 있어야 합니다.
        print(f"❌ 데이터베이스 스키마 생성 중 치명적인 오류 발생: {e}") 
        # (원래는 여기에 추가적인 오류 처리 로직이 들어갑니다)
        
# 🚨🚨🚨 이 줄은 함수 밖으로 나와야 하며, 들여쓰기 없이 시작해야 합니다.
if __name__ == '__main__':
    init_db()