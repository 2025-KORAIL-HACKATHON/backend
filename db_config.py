# db_config.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os


# DB_PATH를 단순화하여 현재 실행 디렉토리에 DB를 생성하도록 설정합니다. 
DB_PATH = "korail_traction.db" 

# SQLite 엔진 생성
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})

# 세션 생성
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 모든 모델이 상속받을 기본 클래스
Base = declarative_base()