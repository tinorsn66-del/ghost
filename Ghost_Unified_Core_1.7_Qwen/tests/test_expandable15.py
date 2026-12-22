import unittest
from test_semantic140 import FakeWorker
from expandable_bridge import Bridge,encode_address,decode_address,CAPACITY
class Wide(unittest.TestCase):
 def test_address_space(self):
  for n in range(CAPACITY):
   if decode_address(encode_address(n))!=n: self.fail(str(n))
 def test_transfer(self):
  w=FakeWorker();b=Bridge();self.assertTrue(b.calibrate(w)['ready'])
  for n in (0,15,16,4095):self.assertTrue(b.transfer(w,n)['verified'])
  with self.assertRaises(ValueError):b.transfer(w,4096)
  b.expand(CAPACITY);self.assertTrue(b.transfer(w,CAPACITY-1)['verified'])
  w.fail=True;self.assertFalse(b.transfer(w,17)['verified'])
 def test_failed_calibration(self):
  w=FakeWorker();w.fail=True;b=Bridge();self.assertFalse(b.calibrate(w)['ready'])
  with self.assertRaises(RuntimeError):b.transfer(w,0)
 def test_stop(self):
  w=FakeWorker();b=Bridge()
  def stop():raise KeyboardInterrupt
  with self.assertRaises(KeyboardInterrupt):b.calibrate(w,stop)
  self.assertFalse(b.ready)
