import unittest
import server

class RoomBrowserTests(unittest.TestCase):
    def test_serializable_photon_keys_and_nested_values(self):
        self.assertEqual(server._serializable({253: {'mp': 2}, 'xs': [1, True]}), {'253': {'mp': 2}, 'xs': [1, True]})
    def test_serializable_unknown_photon_scalar(self):
        class ByteLike:
            def __int__(self): return 7
        self.assertEqual(server._serializable(ByteLike()), 7)
if __name__ == '__main__': unittest.main()
