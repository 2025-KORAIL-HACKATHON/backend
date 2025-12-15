# models/users.py

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.orm import relationship
from db_config import Base
from datetime import datetime

class User(Base):
    """사용자 모델"""
    
    __tablename__ = "users"
    
    # 기본 정보
    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(255), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    
    # 계정 상태
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # 시간 정보
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # ============================================================
    # 관계 설정 (다른 모델과의 연결)
    # ============================================================
    
    # 사용자 프로필 (1:1 관계)
    profile = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    # 구매 이력 (1:N 관계)
    purchase_history = relationship(
        "PurchaseHistory",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    companion_preference = relationship(
        "CompanionPreference", 
        backref="user",           # CompanionPreference 객체에서 user 속성을 통해 User를 참조 가능
        uselist=False,            # 일대일 관계를 나타냄 (True이면 List로 반환)
        primaryjoin="User.id == CompanionPreference.user_id", # 명시적인 join 조건 (선택 사항)
        cascade="all, delete-orphan" # User 삭제 시 선호 정보도 함께 삭제 (선택 사항)
    )
    
    def __repr__(self):
        return f"<User(user_id={self.user_id}, username={self.username}, email={self.email})>"
    
    # ============================================================
    # 유틸리티 메서드
    # ============================================================
    
    def to_dict(self, include_profile=False, include_purchases=False):
        """사용자 정보를 딕셔너리로 변환"""
        data = {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None
        }
        
        # 프로필 정보 포함
        if include_profile and self.profile:
            data["profile"] = {
                "preference_keywords": self.profile.my_preference_keywords,
                "region": self.profile.my_region,
                "duration_type": self.profile.my_duration_type,
                "schedule_intensity": self.profile.my_schedule_intensity,
                "travel_personnel": self.profile.my_travel_personnel,
                "accompaniment_type": self.profile.my_accompaniment_type,
                "food_preference": self.profile.my_food_preference,
                "mbti_type": self.profile.my_mbti_type
            }
        
        # 구매 이력 포함
        if include_purchases and self.purchase_history:
            data["purchases"] = [p.to_dict() for p in self.purchase_history]
        
        return data
    
    def get_purchase_history(self):
        """구매 이력 반환"""
        return self.purchase_history
    
    def get_total_spent(self):
        """총 구매액 계산"""
        from sqlalchemy import func
        total = sum(p.amount for p in self.purchase_history if p.status == "completed")
        return total
    
    def get_purchase_count(self):
        """구매 횟수"""
        return len([p for p in self.purchase_history if p.status == "completed"])