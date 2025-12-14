"""SQLAlchemy models for database tables."""
from datetime import date, datetime
from uuid import uuid4

from sqlalchemy import Column, Date, DateTime, Integer, Numeric, String, Text
from sqlalchemy.dialects.mysql import CHAR

from src.infrastructure.database import Base


class FileModel(Base):
    """File metadata database model."""
    
    __tablename__ = "files"
    
    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid4()))
    filename = Column(String(255), nullable=False)
    size = Column(Integer, nullable=False)
    upload_time = Column(DateTime, nullable=False, default=datetime.now)
    file_path = Column(Text, nullable=False)


class TransactionModel(Base):
    """Transaction database model."""
    
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_id = Column(String(100), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)
    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), nullable=False)
    file_id = Column(CHAR(36), nullable=False, index=True)

