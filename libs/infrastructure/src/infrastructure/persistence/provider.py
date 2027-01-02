"""Persistence dependency injection provider."""

from collections.abc import AsyncIterator

from application.common.unit_of_work import UnitOfWork
from dishka import Provider, Scope, provide
from domain.directory.repositories import (
    CatechistRepository,
    ParentGuardianRepository,
    StudentCodeCounterRepository,
    StudentRepository,
)
from domain.master_data.repositories import (
    CatechistTitleRepository,
    ContactTypeRepository,
    ParentGuardianRelationRepository,
    ScheduleActivityTypeRepository,
    StudyYearRepository,
)
from domain.study_year.repositories import (
    GeneralScheduleRepository,
    GradeRepository,
    GradeScheduleRepository,
    UnitRepository,
)
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
)

from infrastructure.persistence.directory.parent_guardian_repository import (
    SqlAlchemyParentGuardianRepository,
)
from infrastructure.persistence.directory.repository import (
    SqlAlchemyCatechistRepository,
)
from infrastructure.persistence.directory.student_code_counter_repository import (
    SqlAlchemyStudentCodeCounterRepository,
)
from infrastructure.persistence.directory.student_repository import (
    SqlAlchemyStudentRepository,
)
from infrastructure.persistence.engine import build_engine, build_session_factory
from infrastructure.persistence.master_data.catechist_title_repository import (
    SqlAlchemyCatechistTitleRepository,
)
from infrastructure.persistence.master_data.contact_type_repository import (
    SqlAlchemyContactTypeRepository,
)
from infrastructure.persistence.master_data.parent_guardian_relation_repository import (
    SqlAlchemyParentGuardianRelationRepository,
)
from infrastructure.persistence.master_data.repository import (
    SqlAlchemyScheduleActivityTypeRepository,
)
from infrastructure.persistence.master_data.study_year_repository import (
    SqlAlchemyStudyYearRepository,
)
from infrastructure.persistence.settings import DatabaseSettings
from infrastructure.persistence.study_year.general_schedule_repository import (
    SqlAlchemyGeneralScheduleRepository,
)
from infrastructure.persistence.study_year.grade_repository import (
    SqlAlchemyGradeRepository,
)
from infrastructure.persistence.study_year.grade_schedule_repository import (
    SqlAlchemyGradeScheduleRepository,
)
from infrastructure.persistence.study_year.unit_repository import (
    SqlAlchemyUnitRepository,
)
from infrastructure.persistence.unit_of_work import SqlAlchemyUnitOfWork


class PersistenceProvider(Provider):
    """Provide database engines, sessions and repositories."""

    @provide(scope=Scope.APP)
    def settings(self) -> DatabaseSettings:
        """Build database settings from the environment."""
        return DatabaseSettings()

    @provide(scope=Scope.APP)
    async def engine(
        self,
        settings: DatabaseSettings,
    ) -> AsyncIterator[AsyncEngine]:
        """Provide the shared database engine."""
        engine = build_engine(settings)
        try:
            yield engine
        finally:
            await engine.dispose()

    @provide(scope=Scope.APP)
    def session_factory(
        self,
        engine: AsyncEngine,
    ) -> async_sessionmaker[AsyncSession]:
        """Provide the session factory bound to the shared engine."""
        return build_session_factory(engine)

    @provide(scope=Scope.REQUEST)
    async def session(
        self,
        factory: async_sessionmaker[AsyncSession],
    ) -> AsyncIterator[AsyncSession]:
        """Provide a request-scoped database session."""
        async with factory() as session:
            try:
                yield session
            except Exception:
                await session.rollback()
                raise

    @provide(scope=Scope.REQUEST)
    def catechist_repository(
        self,
        session: AsyncSession,
    ) -> CatechistRepository:
        """Provide the catechist repository backed by the request session."""
        return SqlAlchemyCatechistRepository(session)

    @provide(scope=Scope.REQUEST)
    def catechist_title_repository(
        self,
        session: AsyncSession,
    ) -> CatechistTitleRepository:
        """Provide the catechist title repository for the session."""
        return SqlAlchemyCatechistTitleRepository(session)

    @provide(scope=Scope.REQUEST)
    def parent_guardian_repository(
        self,
        session: AsyncSession,
    ) -> ParentGuardianRepository:
        """Provide the parent guardian repository for the session."""
        return SqlAlchemyParentGuardianRepository(session)

    @provide(scope=Scope.REQUEST)
    def parent_guardian_relation_repository(
        self,
        session: AsyncSession,
    ) -> ParentGuardianRelationRepository:
        """Provide the parent guardian relation repository for the session."""
        return SqlAlchemyParentGuardianRelationRepository(session)

    @provide(scope=Scope.REQUEST)
    def student_repository(
        self,
        session: AsyncSession,
    ) -> StudentRepository:
        """Provide the student repository for the session."""
        return SqlAlchemyStudentRepository(session)

    @provide(scope=Scope.REQUEST)
    def student_code_counter_repository(
        self,
        session: AsyncSession,
    ) -> StudentCodeCounterRepository:
        """Provide the student code counter repository for the session."""
        return SqlAlchemyStudentCodeCounterRepository(session)

    @provide(scope=Scope.REQUEST)
    def contact_type_repository(
        self,
        session: AsyncSession,
    ) -> ContactTypeRepository:
        """Provide the contact type repository for the session."""
        return SqlAlchemyContactTypeRepository(session)

    @provide(scope=Scope.REQUEST)
    def schedule_activity_type_repository(
        self,
        session: AsyncSession,
    ) -> ScheduleActivityTypeRepository:
        """Provide the schedule activity type repository for the session."""
        return SqlAlchemyScheduleActivityTypeRepository(session)

    @provide(scope=Scope.REQUEST)
    def study_year_repository(
        self,
        session: AsyncSession,
    ) -> StudyYearRepository:
        """Provide the study year repository for the session."""
        return SqlAlchemyStudyYearRepository(session)

    @provide(scope=Scope.REQUEST)
    def general_schedule_repository(
        self,
        session: AsyncSession,
    ) -> GeneralScheduleRepository:
        """Provide the general schedule repository for the session."""
        return SqlAlchemyGeneralScheduleRepository(session)

    @provide(scope=Scope.REQUEST)
    def grade_repository(
        self,
        session: AsyncSession,
    ) -> GradeRepository:
        """Provide the grade repository for the session."""
        return SqlAlchemyGradeRepository(session)

    @provide(scope=Scope.REQUEST)
    def grade_schedule_repository(
        self,
        session: AsyncSession,
    ) -> GradeScheduleRepository:
        """Provide the grade schedule repository for the session."""
        return SqlAlchemyGradeScheduleRepository(session)

    @provide(scope=Scope.REQUEST)
    def unit_repository(
        self,
        session: AsyncSession,
    ) -> UnitRepository:
        """Provide the unit repository for the session."""
        return SqlAlchemyUnitRepository(session)

    @provide(scope=Scope.REQUEST)
    def unit_of_work(self, session: AsyncSession) -> UnitOfWork:
        """Provide the unit of work for the request session."""
        return SqlAlchemyUnitOfWork(session)
