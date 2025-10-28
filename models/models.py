
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Float
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    mobile = Column(String)
    address = Column(String)
    aadhaar = Column(String)
    role = Column(String, nullable=False)  # Donar / Adopter

    pets = relationship("Pet", back_populates="owner")
    adoptions = relationship("Adoption", back_populates="buyer")


class Pet(Base):
    __tablename__ = "pets"
    id = Column(Integer, primary_key=True, index=True)
    seller_id = Column(Integer, ForeignKey("users.id"))
    animal = Column(String, nullable=False)
    breed = Column(String)
    age = Column(Integer)
    gender = Column(String)
    colour = Column(String)
    vaccinated = Column(String, default="No")  # Yes/No
    status = Column(Integer, default=1)  # 1=Available, 2=Adopted
    adoption_type = Column(String)  # Free / Paid
    price = Column(Float, default=0)

    owner = relationship("User", back_populates="pets")
    adoption = relationship("Adoption", back_populates="pet")


class Adoption(Base):
    __tablename__ = "adoptions"
    id = Column(Integer, primary_key=True, index=True)
    buyer_id = Column(Integer, ForeignKey("users.id"))
    pet_id = Column(Integer, ForeignKey("pets.id"))
    adoption_date = Column(DateTime, default=func.now())

    buyer = relationship("User", back_populates="adoptions")
    pet = relationship("Pet", back_populates="adoption")
