import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

load_dotenv()

DATABASE_URI = os.getenv('DATABASE_URI', '')
ENGINE = create_engine(DATABASE_URI)
SESSION = sessionmaker(bind=ENGINE, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Application(Base):
    __tablename__ = 'applications'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(nullable=False)
    start_date: Mapped[str] = mapped_column(nullable=False)
    end_date: Mapped[str] = mapped_column(nullable=False)
    reasons_and_pages: Mapped[str] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(nullable=False)


def create_application(
    user_id, start_date, end_date, reasons_and_pages
):
    application = Application(
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
        reasons_and_pages=reasons_and_pages,
        status='отправлено'
    )
    with SESSION() as session:
        session.add(application)
        session.commit()
        return application


def get_application_by_user_id(user_id):
    with SESSION() as session:
        statement = select(Application).where(
            Application.user_id == user_id
        ).order_by(
            Application.id.desc()
        )
        return session.scalars(statement).first()


def get_application_by_application_id(application_id):
    with SESSION() as session:
        statement = select(Application).where(
            Application.id == application_id
        )
        return session.scalars(statement).first()


def get_all_applications():
    with SESSION() as session:
        statement = select(Application).order_by(Application.id)
        return session.scalars(statement).all()


def update_application_status(application_id, new_status):
    with SESSION() as session:
        application = session.get(Application, application_id)
        if application:
            application.status = new_status
            session.commit()
        return application
