from datetime import datetime

from humps import camelize
from pydantic import BaseModel
# from pydantic import BaseModel, ConfigDict
# from pydantic.alias_generators import to_camel


def to_camel(string):
    return camelize(string)


class CamelModel(BaseModel):
    class Config:
        allow_arbitrary_types = True
        alias_generator = to_camel
        allow_population_by_field_name = True
        orm_mode = True


class DatapointAPISchema(CamelModel):
    # model_config = ConfigDict(alias_generator=to_camel)
    id: str
    name: str
    datetime: datetime
    value: float | None


class DatapointSchema(CamelModel):
    # model_config = ConfigDict(alias_generator=to_camel)
    pk: int
    id: str
    name: str
    datetime: datetime
    value: float | None


class DatapointSchemaCreate(CamelModel):
    # model_config = ConfigDict(alias_generator=to_camel)
    id: str
    name: str
    datetime: datetime
    value: float | None
