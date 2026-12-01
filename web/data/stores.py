import sqlalchemy
from sqlalchemy_serializer import SerializerMixin

from .db_session import SqlAlchemyBase


class Store(SqlAlchemyBase, SerializerMixin):
    __tablename__ = 'stores'

    id = sqlalchemy.Column(sqlalchemy.Integer,
                           primary_key=True, autoincrement=True)
    address = sqlalchemy.Column(sqlalchemy.String, default='None', nullable=True)
    update = sqlalchemy.Column(sqlalchemy.String, default='None', nullable=True)
    sity = sqlalchemy.Column(sqlalchemy.String, default='None', nullable=True)

    