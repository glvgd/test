import unittest
from main import Calculator
class TestCalculator(unittest.TestCase):
    def setUp(self):
        self.calculator = Calculator()
        
    def test_add(self):
        self.assertEqual(self.calculator.add(4,7), 11)
        
    def test_subtract(self):
        self.assertEqual(self.calculator.subtract(10,5), 5)
        
    def test_multiply(self):
        self.assertEqual(self.calculator.multiply(3,7), 21)
        
    def test_divide(self):
        self.assertEqual(self.calculator.divide(10,2), 5)
        
    def test_multiply_zero(self):
        self.assertEqual(self.calculator.multiply(10,0), 0)
    
    def test_drivide_zero(self):
        self.assertIsNone(self.calculator.divide(10, 0))
    
    #отрицательные числа
    def test_negative_numbers(self):
        
        self.assertEqual(self.calculator.add(-5, -3), -8)
       
        self.assertEqual(self.calculator.add(10, -4), 6)
        
        self.assertEqual(self.calculator.multiply(-4, -5), 20)
       
        self.assertEqual(self.calculator.multiply(6, -3), -18)
        
        self.assertEqual(self.calculator.subtract(-8, -3), -5)
     
        self.assertEqual(self.calculator.divide(-15, -3), 5)
        
        self.assertEqual(self.calculator.divide(20, -4), -5)

    
if __name__ == "__main__":
  unittest.main()