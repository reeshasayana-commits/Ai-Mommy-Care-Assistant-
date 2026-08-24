import unittest
import json
import io
from PIL import Image
from app import app

class TestAppFeatures(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_01_health(self):
        resp = self.app.get('/health')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        print("✅ Health Check:", data)

    def test_02_calculate_trimester(self):
        resp = self.app.post('/calculate_trimester', json={'conception_date': '2025-01-01'})
        self.assertEqual(resp.status_code, 200)
        print("✅ Calculate Trimester:", resp.get_json())

    def test_03_baby_message(self):
        resp = self.app.get('/baby_message?week=8')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        print("✅ Baby Message (Growth Pictures):", data)

    def test_04_diet_planner(self):
        resp = self.app.get('/diet_planner?trimester=First Trimester')
        self.assertEqual(resp.status_code, 200)
        print("✅ Diet Planner keys:", list(resp.get_json().keys()))

    def test_05_exercises(self):
        resp = self.app.get('/get_exercises?trimester=First Trimester')
        self.assertEqual(resp.status_code, 200)
        print("✅ Exercises items:", len(resp.get_json()))

    def test_06_health_snapshot_pdf(self):
        resp = self.app.get('/health_snapshot_pdf')
        print("✅ Health Snapshot PDF status:", resp.status_code)
        if resp.status_code != 200:
            print("❌ Health Snapshot PDF Error:", resp.get_data(as_text=True))

if __name__ == '__main__':
    unittest.main(verbosity=2)
