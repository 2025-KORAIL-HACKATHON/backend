# 동행자 프로필 테이블


from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from db_config import Base # Base 임포트 가정

class CompanionPreference(Base):
    __tablename__ = "companion_preferences" # 테이블 이름: 동행자 희망 조건
    
    pref_id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), unique=True) # User와 1:1 관계
    
    # 🚨 희망 동행자 조건 필드 (매칭 필터 및 LLM 입력) 🚨
    preferred_gender = Column(String)
    preferred_age = Column(Integer)
    preferred_mbti_type = Column(String) 
    preferred_wakeup_type = Column(String)
    preferred_food_type = Column(String)
    other_note = Column(String)
    
    # User와 관계 설정
    user = relationship("User", back_populates="companion_preference")
