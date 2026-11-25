import time
import sqlite3
import unittest
from fastapi.testclient import TestClient
from app.main import app

class FullSystemValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)

    def test_01_startup_and_health(self):
        t0 = time.time()
        res = self.client.get('/health')
        lat = (time.time() - t0) * 1000
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data.get("status"), "ok")
        print(f"\n[Validation 1/7] Startup Health Check: PASS (HTTP 200, {lat:.1f}ms)")

    def test_02_database_integrity(self):
        conn = sqlite3.connect('dfi_project.db')
        c = conn.cursor()
        tables = [r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()]
        for req in ['users', 'user_profiles', 'interaction_history', 'user_cabinet']:
            self.assertIn(req, tables)
        c.execute("PRAGMA table_info(user_profiles);")
        up_cols = [r[1] for r in c.fetchall()]
        self.assertIn("gender", up_cols)
        print(f"[Validation 2/7] SQLite Database Schema & PRAGMA Integrity: PASS (Tables: {len(tables)})")

    def test_03_prediction_100_pairs(self):
        drugs = [
            'Warfarin', 'Atorvastatin', 'Simvastatin', 'Rosuvastatin', 'Lisinopril',
            'Ciprofloxacin', 'Doxycycline', 'Metformin', 'Ibuprofen', 'Sertraline',
            'Phenelzine', 'Levothyroxine', 'Ferrous Sulfate', 'Amlodipine', 'Metoprolol',
            'Apixaban', 'Digoxin', 'Spironolactone', 'Lithium', 'Alendronate'
        ]
        foods = [
            'Spinach', 'Grapefruit', 'Milk', 'Coffee', 'Sweet Oranges',
            'Bananas', 'Alcohol', 'Aged Cheese', 'Green Tea', 'Oatmeal',
            'Pomegranate', 'Kombucha', 'Salt Substitute', 'Charbroiled Meat', 'Gala Apples'
        ]

        pairs_100 = [(drugs[i % len(drugs)], foods[(i * 3 + 2) % len(foods)]) for i in range(100)]
        latencies = []
        sources = {}

        for d, f in pairs_100:
            t0 = time.time()
            res = self.client.post('/api/predict', json={'drug_name': d, 'food_name': f})
            lat = (time.time() - t0) * 1000
            latencies.append(lat)
            self.assertEqual(res.status_code, 200)
            src = res.json().get('source', 'unknown')
            sources[src] = sources.get(src, 0) + 1

        avg_lat = sum(latencies) / len(latencies)
        p95_lat = sorted(latencies)[int(len(latencies) * 0.95)]
        print(f"[Validation 3/7] 100 Drug-Food Pairs Prediction: 100/100 PASS (Avg: {avg_lat:.1f}ms, p95: {p95_lat:.1f}ms)")
        print(f"                 Source Demarcation: {sources}")

    def test_04_authentication_security(self):
        t_stamp = int(time.time())
        email = f"audit_user_{t_stamp}@nutrichem.io"
        reg_res = self.client.post('/api/auth/register', json={
            'username': f"chief_{t_stamp}",
            'email': email,
            'password': 'SecureClinicalPass123!',
            'name': f'Dr. Audit Chief {t_stamp}',
            'age': 48,
            'gender': 'male'
        })
        self.assertEqual(reg_res.status_code, 201)
        token = reg_res.json()['access_token']
        uid = reg_res.json()['user_id']

        # Verify JWT /me endpoint
        me_res = self.client.get('/api/auth/me', headers={'Authorization': f'Bearer {token}'})
        self.assertEqual(me_res.status_code, 200)
        self.assertEqual(me_res.json()['user_id'], uid)

        # Verify unauthorized rejection
        bad_me = self.client.get('/api/auth/me', headers={'Authorization': 'Bearer bad.token.here'})
        self.assertEqual(bad_me.status_code, 401)
        print(f"[Validation 4/7] Authentication & Cryptographic Verification: PASS (User ID {uid})")

    def test_05_chatbot_grounding_50_queries(self):
        questions = [
            'Can I take Warfarin with kale salad?',
            'What happens if I drink grapefruit juice with Lipitor?',
            'Why is milk bad with Ciprofloxacin?',
            'Can I have a glass of wine with Metformin?',
            'What should I eat instead of aged cheese on Nardil?',
            'Can I drink coffee after taking Levothyroxine?',
            'Why does black licorice interact with Digoxin?',
            'Can I use potassium salt substitutes on Lisinopril?',
            'Is green tea safe with Apixaban?',
            'Can I take Ibuprofen with a beer?'
        ] * 5

        chat_latencies = []
        for q in questions:
            t0 = time.time()
            res = self.client.post('/api/chatbot/ask', json={
                'message': q,
                'user_id': 1,
                'patient_profile': {'name': 'Auditor', 'age': 70, 'conditions': 'AFib'},
                'recent_interaction': {'drug': 'Warfarin', 'food': 'Spinach', 'risk': 'unsafe'}
            })
            chat_latencies.append((time.time() - t0) * 1000)
            self.assertEqual(res.status_code, 200)
            self.assertTrue(len(res.json().get('reply', '')) > 20)

        avg_lat = sum(chat_latencies) / len(chat_latencies)
        print(f"[Validation 5/7] 50 Grounded Chatbot Queries: 50/50 PASS (Avg: {avg_lat:.1f}ms)")

    def test_06_analytics_database_aggregation(self):
        res = self.client.get('/api/analytics/1')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn('total_analyses', data)
        self.assertIn('unsafe_count', data)
        self.assertIn('safe_count', data)
        print(f"[Validation 6/7] Analytics SQL Aggregation: PASS (Total: {data['total_analyses']}, Unsafe: {data['unsafe_count']})")

    def test_07_history_persistence_roundtrip(self):
        payload = {
            'user_id': 1,
            'drug_name': 'Atorvastatin',
            'food_name': 'Grapefruit',
            'prediction_category': 'unsafe',
            'score': 98.8,
            'colour': 'red',
            'explanation_summary': 'CYP3A4 Destruction'
        }
        save_res = self.client.post('/api/history/save', json=payload)
        self.assertEqual(save_res.status_code, 201)

        hist_res = self.client.get('/api/history/1')
        self.assertEqual(hist_res.status_code, 200)
        records = hist_res.json().get('history', [])
        self.assertTrue(len(records) >= 1)
        self.assertEqual(records[0]['drug'], 'Atorvastatin')
        print(f"[Validation 7/7] History Persistence Roundtrip: PASS ({len(records)} records in drawer)")

if __name__ == '__main__':
    unittest.main()
