"""HTTP controllers."""

from admin_dashboard_api.controllers.auth_controller import router as auth_router
from admin_dashboard_api.controllers.catechist_controller import (
    router as catechist_router,
)
from admin_dashboard_api.controllers.contact_type_controller import (
    router as contact_type_router,
)
from admin_dashboard_api.controllers.general_schedule_controller import (
    router as general_schedule_router,
)
from admin_dashboard_api.controllers.grade_controller import router as grade_router
from admin_dashboard_api.controllers.grade_schedule_controller import (
    router as grade_schedule_router,
)
from admin_dashboard_api.controllers.health_controller import router as health_router
from admin_dashboard_api.controllers.master_data_controller import (
    router as master_data_router,
)
from admin_dashboard_api.controllers.parent_guardian_controller import (
    router as parent_guardian_router,
)
from admin_dashboard_api.controllers.student_controller import (
    router as student_router,
)
from admin_dashboard_api.controllers.unit_controller import router as unit_router

__all__ = (
    "auth_router",
    "catechist_router",
    "contact_type_router",
    "general_schedule_router",
    "grade_router",
    "grade_schedule_router",
    "health_router",
    "master_data_router",
    "parent_guardian_router",
    "student_router",
    "unit_router",
)
