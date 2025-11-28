from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    name = Column(String, nullable=True)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    position = Column(String, nullable=True)

    # связь обратно с компанией
    company = relationship("Company", back_populates="contacts")
from sqlalchemy.orm import relationship
...
class Company(Base):
    __tablename__ = "companies"

    # твои поля id, name и т.д.

    contacts = relationship(
        "Contact",
        back_populates="company",
        cascade="all, delete-orphan",
    )
