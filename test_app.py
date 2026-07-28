import os
import unittest
from app import create_app
from models import db, User, Scenario, SimulationSession

class IncidentResponseTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('dev')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        db.session.remove()
        db.engine.dispose()
        self.app_context.pop()

    def test_database_seeded_scenarios(self):
        """Verify that all 20 cybersecurity scenarios exist in the database."""
        scenarios_count = Scenario.query.count()
        self.assertEqual(scenarios_count, 20, f"Expected 20 scenarios, found {scenarios_count}")

    def test_user_authentication(self):
        """Test login endpoint with admin credentials."""
        response = self.client.post('/auth/login', data={
            'email': 'admin@incidentresponse.io',
            'password': 'Admin@123456'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Global Administrator', response.data)

    def test_simulation_workflow(self):
        """Test starting a simulation for Ransomware scenario."""
        # Log in as analyst
        self.client.post('/auth/login', data={
            'email': 'analyst@incidentresponse.io',
            'password': 'Analyst@123456'
        })

        scenario = Scenario.query.first()
        response = self.client.post(f'/simulation/start/{scenario.id}', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Preparation', response.data)

if __name__ == '__main__':
    unittest.main()
