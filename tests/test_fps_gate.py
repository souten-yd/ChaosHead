import importlib.util
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('check_fps', Path(__file__).resolve().parents[1] / 'tools/device/check_fps.py')
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class FpsGateTests(unittest.TestCase):
    def capture(self):
        return dict(fps=30.1, since_ms=30000, frames=903, peak_units=60,
                    launcher=1, battle=1, interval_ms=dict(p95=32, p99=33),
                    work_ms=dict(p99=32), battle_image_sd_reads=0,
                    blocked_image_reads=0, audio_errors=0, audio_gaps=0,
                    mute=0, psram=dict(min_since_reset=100000),
                    internal=dict(min_since_reset=20000))

    def test_complete_deadline_capture_passes(self):
        self.assertTrue(gate.audit(self.capture())['passed'])

    def test_average_hides_stalls(self):
        r = self.capture()
        r['interval_ms']['p99'] = 70
        self.assertFalse(gate.audit(r)['passed'])

    def test_incomplete_short_muted_or_light_capture_fails(self):
        for key, value in [('mute', 1), ('since_ms', 15000), ('peak_units', 20), ('audio_errors', 1), ('battle_image_sd_reads', 1), ('fps', float('nan'))]:
            with self.subTest(key=key):
                r = self.capture()
                r[key] = value
                self.assertFalse(gate.audit(r)['passed'])
        r = self.capture()
        del r['mute']
        self.assertFalse(gate.audit(r)['passed'])

    def test_log_and_matrix_reading(self):
        r = self.capture()
        self.assertEqual(len(gate.load_records('OK bench\nBENCH ' + json.dumps(r) + '\n')), 1)
        self.assertEqual(len(gate.load_records(json.dumps({'full': r, 'diff': r}))), 2)
        self.assertEqual(gate.load_records('OK pong\nBENCH {broken'), [])


if __name__ == '__main__':
    unittest.main()
