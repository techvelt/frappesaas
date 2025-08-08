"""
AI Session model for tracking AI interactions and customizations
"""

from sqlalchemy import Column, String, Text, Integer, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class AISession(BaseModel):
    """AI Session model for tracking AI interactions"""
    __tablename__ = "ai_sessions"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    app_id = Column(Integer, ForeignKey("apps.id"), nullable=True)
    
    # Session details
    session_type = Column(String, nullable=False)  # customize, generate, optimize
    prompt = Column(Text, nullable=False)
    response = Column(Text, nullable=False)
    
    # AI model and configuration
    ai_model = Column(String, nullable=False)
    ai_provider = Column(String, nullable=False)  # openai, anthropic
    
    # Generated code and changes
    generated_code = Column(Text)
    file_changes = Column(JSON, default=[])  # List of file modifications
    applied_changes = Column(Boolean, default=False)
    
    # Performance metrics
    tokens_used = Column(Integer)
    response_time = Column(Integer)  # in milliseconds
    cost = Column(Integer)  # in cents
    
    # Relationships
    user = relationship("User", back_populates="ai_sessions")
    
    def __repr__(self):
        return f"<AISession(id={self.id}, user_id={self.user_id}, type={self.session_type})>"
