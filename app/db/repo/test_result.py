
from app.db.repo.base import BaseDAO
from app.db.models.test import TestResult

class TestResultDAO(BaseDAO):

    model = TestResult