from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class Input(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)


class Login(Input):
    username: str = Field(min_length=3, max_length=40, pattern=r'^[a-zA-Z0-9_]+$')
    password: str = Field(min_length=8, max_length=128)


class Profile(Input):
    nombre: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)


class Account(Profile, Login):
    pass


class Organization(Account):
    nombre_organizacion: str = Field(min_length=1, max_length=150)
    descripcion: str = Field(min_length=1, max_length=3000)


class Active(Input):
    activo: bool


class OrgState(Input):
    estado: Literal['aprobada', 'rechazada', 'suspendida']


class Attendance(Input):
    asistio: bool


class Activity(Input):
    titulo: str = Field(min_length=1, max_length=150)
    descripcion: str = Field(min_length=1, max_length=5000)
    id_categoria: int = Field(gt=0)
    lugar: str = Field(min_length=1, max_length=250)
    fecha_inicio: datetime
    fecha_fin: datetime
    cupo_maximo: int = Field(gt=0, le=10000)
    aire_libre: bool = False

    @field_validator('fecha_inicio', 'fecha_fin')
    @classmethod
    def aware(cls, value):
        if value.tzinfo is None:
            raise ValueError('Debe incluir zona horaria')
        return value

    @model_validator(mode='after')
    def dates(self):
        if self.fecha_fin <= self.fecha_inicio:
            raise ValueError('Fin debe ser posterior al inicio')
        return self
