"""Kiểm tra các mô hình bằng số liệu mẫu trong bài giảng (Bai 4.pdf).
Chạy: python -m unittest discover tests
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from forecast.data_loader import load_series
from forecast.metrics import mae, mape, mse
from forecast.models import arithmetic_average, moving_average, naive, weighted_moving_average

WEEKS = [650, 678, 720, 785, 895, 920, 850, 758, 892, 920, 789]           # slide 15-16
MONTHS = [34, 44, 42, 30, 46, 44, 56, 50, 38, 44, 36, 46,                  # slide 20
          42, 30, 52, 48, 58, 54, 46, 48, 40, 50, 58, 60]


class TestModels(unittest.TestCase):
    def test_ma3_slide16(self):
        F = moving_average(WEEKS, 3)
        self.assertAlmostEqual(F[3], 682.67, places=2)   # tuần 4
        self.assertAlmostEqual(F[11], 867.00, places=2)  # tuần 12

    def test_ma6_slide16(self):
        F = moving_average(WEEKS, 6)
        self.assertAlmostEqual(F[7], 808.00, places=2)   # tuần 8
        self.assertAlmostEqual(F[11], 854.83, places=2)  # tuần 12

    def test_wma_slide18(self):
        F = weighted_moving_average([650, 678, 720], (0.5, 0.3, 0.2))
        self.assertAlmostEqual(F[3], 693.4, places=6)

    def test_wma_rejects_bad_weights(self):
        with self.assertRaises(ValueError):
            weighted_moving_average(WEEKS, (0.5, 0.5, 0.5))

    def test_ma_slide14(self):
        F = moving_average([20, 24, 22, 26, 25], 3)
        self.assertAlmostEqual(F[3], 22)
        self.assertAlmostEqual(F[4], 24)
        self.assertAlmostEqual(F[5], 24.333, places=3)

    def test_arithmetic_average(self):
        F = arithmetic_average(MONTHS)
        self.assertEqual(F[0], None)
        self.assertAlmostEqual(F[2], 39)    # tháng 3
        self.assertAlmostEqual(F[3], 40)    # tháng 4

    def test_mad_slide21(self):
        # Thô: tổng 190, MAD 8.26 ; MA(2): tổng 160, MAD 7.27
        self.assertAlmostEqual(mae(MONTHS, naive(MONTHS)), 190 / 23, places=6)
        self.assertAlmostEqual(mae(MONTHS, moving_average(MONTHS, 2)), 160 / 22, places=6)

    def test_metrics(self):
        A = [10, 20]
        F = [8, 25]
        self.assertAlmostEqual(mse(A, F), (4 + 25) / 2)
        self.assertAlmostEqual(mae(A, F), 3.5)
        self.assertAlmostEqual(mape(A, F), (20 + 25) / 2)
        self.assertAlmostEqual(mae(A, [None, 25]), 5)  # bỏ qua kỳ không có dự báo


class TestLoader(unittest.TestCase):
    DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

    def test_files(self):
        for fname, n, has_range in (("alabama.csv", 22, False), ("car-belgium.txt", 31, True),
                                    ("taifex.txt", 47, True)):
            labels, values, yr = load_series(os.path.join(self.DATA, fname))
            self.assertEqual(len(values), n)
            self.assertEqual(yr is not None, has_range)


if __name__ == "__main__":
    unittest.main()
