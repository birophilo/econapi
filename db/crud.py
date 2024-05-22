import traceback

from sqlalchemy.exc import IntegrityError, NoResultFound
from sqlalchemy.orm import Session

from db.models import Datapoint
from db.schemas import DatapointSchema, DatapointSchemaCreate


def get_one_or_create(
    session, model, create_method="", create_method_kwargs=None, **kwargs
):
    try:
        return session.query(model).filter_by(**kwargs).one(), False

    except NoResultFound:
        kwargs.update(create_method_kwargs or {})
        created = getattr(model, create_method, model)(**kwargs)

        try:
            session.add(created)
            session.commit()
            session.refresh(created)
            return created, True

        except IntegrityError:
            session.rollback()
            return session.query(model).filter_by(**kwargs).one(), False


class ModelCRUD:
    def __init__(
        self, session: Session, sqla_model, pydantic_schema, pydantic_schema_create
    ):
        self.session = session
        self.sqla_model = sqla_model  # Datapoint
        self.model_name = self.sqla_model.__name__  # 'Datapoint'
        self.pydantic_schema = pydantic_schema  # DatapointSchema
        self.pydantic_schema_create = (
            pydantic_schema_create  # DatapointSchemaCreate
        )

    def get(self, **kwargs):
        try:
            items = self.session.query(self.sqla_model).filter_by(**kwargs)

            if items.count() > 1:
                raise Exception(
                    f"Expected one {self.model_name}, but found {items.count()} matching items."
                )

            item = items.one()
            return self.pydantic_schema.from_orm(item)

        except NoResultFound:
            raise Exception(
                f"No matching {self.model_name} item was found with values: {kwargs}"
            )

    def get_first(self, **kwargs):
        try:
            items = self.session.query(self.sqla_model).filter_by(**kwargs)
            item = items.first()
            if item:
                return self.pydantic_schema.from_orm(item)
            else:
                return None

        except Exception as err:
            raise Exception(
                f"Error: {err}. There was an error trying to retrieve a {self.model_name} "
                f"item using these values: {kwargs}"
            )

    def list(self, **kwargs):
        try:
            items = self.session.query(self.sqla_model).filter_by(**kwargs)
            return [self.pydantic_schema.from_orm(item) for item in items]

        except Exception as err:
            raise Exception(
                f"Error: {err}. There was an error trying to retrieve {self.model_name} items "
                f"using these values: {kwargs}"
            )

    def create(self, **kwargs):
        try:
            duplicate_exists = self.get_first(**kwargs)
            if duplicate_exists:
                raise ValueError(
                    f"{self.model_name} already exists with values: {kwargs}"
                )

            schema_object = self.pydantic_schema_create(**kwargs)
            new_item = self.sqla_model(**schema_object.dict())
            self.session.add(new_item)
            self.session.commit()
            self.session.refresh(new_item)

            return self.get(**kwargs)

        except Exception as err:
            self.session.rollback()
            raise Exception(
                f"{''.join(traceback.TracebackException.from_exception(err).format())}"
                f"There was an error trying to create {self.model_name} with these values: {kwargs}."
            )

    def update(self, obj):
        """
        Args:
        - obj: a Pydantic model schema (e.g. in db.schemas) relating to a SQLAlchemy model
        """
        try:
            item = self.session.query(self.sqla_model).filter_by(id=obj.id).first()
            for key, val in obj.dict().items():
                setattr(item, key, val)
            self.session.add(item)
            self.session.commit()
            self.session.refresh(item)
            return self.pydantic_schema.from_orm(item)

        except Exception as err:
            self.session.rollback()
            raise Exception(
                f"Error: {err}. There was an error trying to update {self.model_name} "
                f"with these values: {obj}."
            )

    def delete(self, obj):
        try:
            item = self.session.query(self.sqla_model).filter_by(id=obj.id).first()

            if not item:
                raise ValueError(
                    f"There is no existing {self.model_name} matching these values: {obj}."
                )

            self.session.delete(item)
            self.session.commit()
            return None

        except Exception as err:
            self.session.rollback()
            raise Exception(
                f"Error: {err}. There was an error trying to delete {self.model_name} "
                f"with these values: {obj}."
            )


class CRUD:
    """
    General helper class to do CRUD operations with SQLAlchemy and return Pydantic objects
    TODO: Integrate the new SQLModel library if it is mature enough (relatively new library by
    FastAPI creator that integrates SQLAlchemy and Pydantic object classes into a single class).

    Usage:
    crud = CRUD(session=session)
    crud.datapoint.get(name="myname", id="id", ...)
    crud.datapoint.get_first(...)
    crud.datapoint.list(...)  # get multiple items
    crud.datapoint.create(...)
    crud.datapoint.delete(...)
    # etc.
    crud.other_model.get...
    """

    def __init__(self, session):
        self.session = session
        self.datapoint = ModelCRUD(
            session=session,
            sqla_model=Datapoint,
            pydantic_schema=DatapointSchema,
            pydantic_schema_create=DatapointSchemaCreate,
        )

