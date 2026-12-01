from datetime import datetime
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator
from .images import validate_image_url


class Input(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)


class Login(Input):
    username: str = Field(min_length=3, max_length=40, pattern=r'^[a-zA-Z0-9_]+$')
    password: Annotated[str, StringConstraints(strip_whitespace=False)] = Field(min_length=8, max_length=128, repr=False)


class Profile(Input):
    nombre: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=100)


class Account(Profile, Login):
    pass


class Organization(Account):
    nombre_organizacion: str = Field(min_length=1, max_length=150)
    descripcion: str = Field(min_length=1, max_length=3000)


class NewAccount(Account):
    username: str = Field(min_length=4, max_length=40, pattern=r'^[a-zA-Z0-9_]+$')
    password: Annotated[str, StringConstraints(strip_whitespace=False)] = Field(min_length=12, max_length=128, repr=False)
    password_confirmation: Annotated[str, StringConstraints(strip_whitespace=False)] = Field(min_length=12, max_length=128, repr=False)

    @model_validator(mode='after')
    def passwords_match(self):
        if self.password != self.password_confirmation:
            raise ValueError('Las contraseñas no coinciden')
        return self


class Skills(Input):
    descripcion: str = Field(default='', max_length=300)
    habilidades: list[int] = Field(default_factory=list, max_length=5)

    @field_validator('habilidades')
    @classmethod
    def unique_skills(cls, values):
        if len(set(values)) != len(values) or any(value <= 0 for value in values):
            raise ValueError('Seleccione hasta cinco habilidades diferentes del catálogo')
        return values


class AdminVolunteer(NewAccount, Skills):
    dni: Annotated[str, StringConstraints(strip_whitespace=False)] = Field(pattern=r'^[0-9]{8}$', min_length=8, max_length=8, repr=False)


class VolunteerRegistration(AdminVolunteer):
    acepta_privacidad: Literal[True]


class OrganizationRegistration(NewAccount):
    nombre_organizacion: str = Field(min_length=1, max_length=150)
    descripcion: str = Field(min_length=1, max_length=3000)


class ProfileUpdate(Profile, Skills):
    pass


class CompleteProfile(Input):
    dni: Annotated[str, StringConstraints(strip_whitespace=False)] | None = Field(default=None, pattern=r'^[0-9]{8}$', min_length=8, max_length=8, repr=False)
    acepta_privacidad: Literal[True]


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
    imagen_url: str | None = Field(default=None, max_length=2048)

    @field_validator('imagen_url')
    @classmethod
    def image(cls, value):
        return validate_image_url(value)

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
