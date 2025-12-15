# models/user_profile.py

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from db_config import Base
from datetime import datetime

class UserProfile(Base):
    """사용자 프로필 모델 (여행 취향 정보)"""
    
    __tablename__ = "user_profiles"
    
    # 기본 정보
    profile_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), unique=True, nullable=False, index=True)
    
    # 여행 취향 정보
    my_preference_keywords = Column(String(255), nullable=True)  # 예: "SNS 핫플, 카페"
    my_duration_type = Column(String(50), nullable=True)  # 예: "2박 3일"
    my_region = Column(String(100), nullable=True)  # 예: "강원도"
    my_schedule_intensity = Column(String(50), nullable=True)  # 예: "보통", "활동적", "여유로운"
    my_travel_personnel = Column(String(50), nullable=True)  # 예: "2명", "가족"
    my_food_preference = Column(String(255), nullable=True)  # 예: "다양한 음식", "건강식"
    my_mbti_type = Column(String(10), nullable=True)  # 예: "ENFP"
    is_package = Column(Boolean, nullable=False)
    # 시간 정보
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 관계 설정
    user = relationship("User", back_populates="profile", uselist=False)
    
    def __repr__(self):
        return f"<UserProfile(user_id={self.user_id}, region={self.my_region})>"
    
    # ============================================================
    # 유틸리티 메서드
    # ============================================================
    
    def to_dict(self):
        """프로필 정보를 딕셔너리로 변환"""
        return {
            "profile_id": self.profile_id,
            "user_id": self.user_id,
            "preference_keywords": self.my_preference_keywords,
            "duration_type": self.my_duration_type,
            "region": self.my_region,
            "schedule_intensity": self.my_schedule_intensity,
            "travel_personnel": self.my_travel_personnel,
            "food_preference": self.my_food_preference,
            "mbti_type": self.my_mbti_type,
            "is_package" : self.is_package,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
    
    def update_profile(self, **kwargs):
        """프로필 업데이트"""
        allowed_fields = [
            "my_preference_keywords",
            "my_duration_type",
            "my_region",
            "my_schedule_intensity",
            "my_travel_personnel",
            "my_food_preference",
            "my_mbti_type"
        ]
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                setattr(self, key, value)