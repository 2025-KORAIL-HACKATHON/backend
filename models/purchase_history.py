# models/purchase_history.py

from sqlalchemy import Column, Integer, DateTime, ForeignKey, Float, String
from sqlalchemy.orm import relationship
from db_config import Base
from datetime import datetime

class PurchaseHistory(Base):
    """구매 이력 모델"""
    
    __tablename__ = "purchase_history"
    
    # 기본 정보
    purchase_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    product_id = Column(Integer, nullable=False, index=True)  # 상품 ID
    product_name = Column(String(255), nullable=True)  # 상품명 (참고용)
    
    # 결제 정보
    amount = Column(Float, nullable=False)  # 결제 금액
    currency = Column(String(10), default="KRW")  # 통화 (기본값: 원화)
    
    # 시간 정보
    purchase_date = Column(DateTime, default=datetime.utcnow, index=True)  # 구매 날짜
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 상태 정보
    status = Column(String(50), default="completed")  # completed, cancelled, refunded
    
    # 관계 설정
    user = relationship("User", back_populates="purchase_history")
    
    def __repr__(self):
        return f"<PurchaseHistory(purchase_id={self.purchase_id}, user_id={self.user_id}, amount={self.amount})>"
    
    # 유틸리티 메서드
    def to_dict(self):
        """구매 이력을 딕셔너리로 변환"""
        return {
            "purchase_id": self.purchase_id,
            "user_id": self.user_id,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "amount": self.amount,
            "currency": self.currency,
            "purchase_date": self.purchase_date.isoformat() if self.purchase_date else None,
            "status": self.status
        }