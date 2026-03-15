import unittest
import math
from base_station_calc import BaseStation, District, NetworkCalculator  

class TestBaseStation(unittest.TestCase):
    def test_radius(self):
        bs = BaseStation(area=8.91, handover_min=12, handover_max=18)
        expected_radius = math.sqrt(8.91 / math.pi)
        self.assertAlmostEqual(bs.radius, expected_radius)

    def test_diameter(self):
        bs = BaseStation(area=8.91, handover_min=12, handover_max=18)
        expected_diameter = 2 * math.sqrt(8.91 / math.pi)
        self.assertAlmostEqual(bs.diameter, expected_diameter)

    def test_avg_handover(self):
        bs = BaseStation(area=8.91, handover_min=12, handover_max=18)
        self.assertEqual(bs.avg_handover, (12 + 18) / 2)

class TestDistrict(unittest.TestCase):
    def test_R0(self):
        district = District(area=20, building_factor="СГЗ")
        expected_R0 = math.sqrt(20 / math.pi)
        self.assertAlmostEqual(district.R0, expected_R0)

class TestNetworkCalculator(unittest.TestCase):
    def setUp(self):
        self.district = District(area=20, building_factor="СГЗ")
        self.calc = NetworkCalculator(self.district)

    def test_calculate_L(self):
        L = self.calc.calculate_L()
        self.assertIsInstance(L, float)
        self.assertGreater(L, 0)

    def test_is_handover_bad(self):
        self.assertFalse(self.calc.is_handover_bad())
        #Проверим на станцию с плохим хэндовером
        bad_bs = BaseStation(area=1, handover_min=5, handover_max=9)
        self.calc.stations.append(bad_bs)
        self.assertTrue(self.calc.is_handover_bad())

    def test_calculate_C(self):
        triplet = self.calc.stations[:3]
        C = NetworkCalculator.calculate_C(triplet)
        self.assertIsInstance(C, float)
        self.assertGreater(C, 0)

    def test_find_best_cluster_C(self):
        best_C = self.calc.find_best_cluster_C()
        self.assertIsInstance(best_C, float)
        self.assertGreater(best_C, 0)

    def test_calculate_base_stations(self):
        n_stations = self.calc.calculate_base_stations()
        self.assertIsInstance(n_stations, int)
        self.assertGreater(n_stations, 0)
        # При добавлении плохого хэндовера число должно увеличиться
        bad_bs = BaseStation(area=1, handover_min=5, handover_max=9)
        self.calc.stations.append(bad_bs)
        n_stations_bad = self.calc.calculate_base_stations()
        self.assertGreaterEqual(n_stations_bad, n_stations)

    def test_calculate_coordinates_length(self):
        coords = self.calc.calculate_coordinates()
        n_stations = self.calc.calculate_base_stations()
        self.assertEqual(len(coords), n_stations)
        # Проверяем, что координаты лежат в разумных пределах (около R0)
        R0 = self.district.R0
        for x, y in coords:
            self.assertLessEqual(abs(x), R0)
            self.assertLessEqual(abs(y), R0)

if __name__ == "__main__":
    unittest.main()
