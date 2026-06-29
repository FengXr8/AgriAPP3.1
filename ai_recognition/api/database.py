# 数据库模型 - 存储识别记录、病虫害数据、防治方案

from datetime import datetime
from typing import Optional, List
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from pydantic import BaseModel
import os

Base = declarative_base()


class Disease(Base):
    """病虫害表"""
    __tablename__ = "diseases"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, index=True, nullable=False)  # 病害代码
    name = Column(String(100), nullable=False)  # 英文名
    name_cn = Column(String(100), nullable=False)  # 中文名
    description = Column(Text)  # 描述
    severity = Column(String(20))  # 严重程度: low, medium, high
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    records = relationship("RecognitionRecord", back_populates="disease")
    prevention = relationship("PreventionAdvice", back_populates="disease", uselist=False)


class PreventionAdvice(Base):
    """防治建议表"""
    __tablename__ = "prevention_advices"

    id = Column(Integer, primary_key=True, index=True)
    disease_id = Column(Integer, ForeignKey("diseases.id"), unique=True)
    
    # 农业防治
    agricultural_control = Column(Text)  # 农业防治措施
    # 生物防治
    biological_control = Column(Text)  # 生物防治措施
    # 化学防治（农药）
    chemical_control = Column(Text)  # 化学农药
    # 推荐农药
    recommended_pesticides = Column(Text)  # JSON格式存储农药列表
    # 注意事项
    precautions = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    disease = relationship("Disease", back_populates="prevention")


class RecognitionRecord(Base):
    """识别记录表"""
    __tablename__ = "recognition_records"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String(50), unique=True, index=True)  # 请求ID
    
    # 用户信息（可选）
    user_id = Column(String(50), index=True)
    
    # 原始图片
    original_image_path = Column(String(500))
    original_image_hash = Column(String(64))  # 图片hash用于去重
    
    # 识别结果
    disease_id = Column(Integer, ForeignKey("diseases.id"))
    confidence = Column(Float)  # 置信度
    
    # 病斑检测结果 (JSON格式)
    detections = Column(Text)  # JSON存储检测框坐标
    
    # 状态
    status = Column(String(20), default="completed")  # pending, processing, completed, failed
    error_message = Column(Text)
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    completed_at = Column(DateTime)
    
    # 关系
    disease = relationship("Disease", back_populates="records")


class Feedback(Base):
    """用户反馈表"""
    __tablename__ = "feedbacks"

    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(Integer, ForeignKey("recognition_records.id"))
    
    # 反馈内容
    is_correct = Column(Boolean)  # 识别是否正确
    actual_disease_id = Column(Integer, ForeignKey("diseases.id"), nullable=True)
    comment = Column(Text)
    rating = Column(Integer)  # 1-5星评分
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    record = relationship("RecognitionRecord")


def init_db(db_url: str = None):
    """初始化数据库"""
    if db_url is None:
        db_url = os.environ.get("DATABASE_URL", "sqlite:///./pest_disease.db")
    
    engine = create_engine(db_url, echo=False)
    Base.metadata.create_all(engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal


def get_session():
    """获取数据库会话"""
    Session = init_db()
    return Session()


# Pydantic模型用于API
class DiseaseBase(BaseModel):
    code: str
    name: str
    name_cn: str
    description: Optional[str] = None
    severity: Optional[str] = "medium"


class DiseaseCreate(DiseaseBase):
    pass


class DiseaseResponse(DiseaseBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class PreventionAdviceResponse(BaseModel):
    agricultural_control: Optional[str]
    biological_control: Optional[str]
    chemical_control: Optional[str]
    recommended_pesticides: Optional[str]
    precautions: Optional[str]

    class Config:
        from_attributes = True


class RecognitionRecordResponse(BaseModel):
    id: int
    request_id: str
    user_id: Optional[str]
    original_image_path: Optional[str]
    confidence: Optional[float]
    detections: Optional[str]
    status: str
    created_at: datetime
    completed_at: Optional[datetime]
    disease: Optional[DiseaseResponse]

    class Config:
        from_attributes = True


if __name__ == "__main__":
    # 测试数据库初始化
    db_path = "test.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    
    Session = init_db(f"sqlite:///{db_path}")
    session = Session()
    
    # 插入示例数据
    from datetime import datetime
    
    disease = Disease(
        code="leaf_spot",
        name="leaf_spot",
        name_cn="叶斑病",
        description="叶片出现褐色或黑色斑点",
        severity="medium"
    )
    session.add(disease)
    session.commit()
    
    prevention = PreventionAdvice(
        disease_id=disease.id,
        agricultural_control="及时清除病叶，合理密植通风，避免过度浇水",
        biological_control="可使用枯草芽孢杆菌等生物制剂",
        chemical_control="发病初期喷施多菌灵或代森锰锌",
        recommended_pesticides='["多菌灵", "代森锰锌", "甲基托布津"]',
        precautions="注意轮换用药，避免抗药性"
    )
    session.add(prevention)
    session.commit()
    
    print("数据库初始化完成")
