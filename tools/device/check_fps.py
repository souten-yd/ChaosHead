#!/usr/bin/env python3
"""Audit captured CoreS3 statistics without opening or operating a device.

Input is bench.py JSON or a bridge log containing JSON/BENCH JSON lines.
A passing report describes the captured workload only, not all stages or soak tests.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path


def load_records(text):
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        records = []
        for index, line in enumerate(text.splitlines(), 1):
            if line.startswith('BENCH '):
                line = line[6:]
            if not line.startswith('{'):
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(value, dict) and 'fps' in value:
                records.append((str(index), value))
        return records
    if isinstance(value, dict) and 'fps' in value:
        return [('capture', value)]
    if isinstance(value, dict):
        return [(str(key), item) for key, item in value.items()
                if isinstance(item, dict) and 'fps' in item]
    return []


def audit(record, target=30.0, seconds=30.0, units=60):
    failures = []

    def number(path):
        value = record
        for key in path.split('.'):
            if not isinstance(value, dict) or key not in value:
                failures.append('missing ' + path)
                return None
            value = value[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            failures.append('invalid ' + path)
            return None
        return value

    def minimum(path, threshold):
        value = number(path)
        if value is not None and value < threshold:
            failures.append(f'{path}={value} < {threshold}')

    def maximum(path, threshold):
        value = number(path)
        if value is not None and (value < 0 or value > threshold):
            failures.append(f'{path}={value} outside 0..{threshold}')

    minimum('fps', target)
    minimum('since_ms', seconds * 1000)
    minimum('frames', seconds * target)
    minimum('peak_units', units)
    minimum('launcher', 1)
    minimum('battle', 1)
    # Strict frame deadline, not a claim based on average FPS alone.
    budget = 1000 / target
    maximum('interval_ms.p95', budget)
    maximum('interval_ms.p99', budget)
    maximum('work_ms.p99', budget)
    maximum('battle_image_sd_reads', 0)
    maximum('blocked_image_reads', 0)
    maximum('audio_errors', 0)
    maximum('audio_gaps', 0)
    maximum('mute', 0)
    minimum('psram.min_since_reset', 1)
    minimum('internal.min_since_reset', 1)
    return {'passed': not failures, 'failures': failures,
            'fps': record.get('fps'), 'stage': record.get('stage'),
            'firmware': record.get('fw'), 'present': record.get('present')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture', type=Path)
    parser.add_argument('--target', type=float, default=30)
    parser.add_argument('--seconds', type=float, default=30)
    parser.add_argument('--units', type=int, default=60)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not math.isfinite(args.target) or args.target <= 0 or not math.isfinite(args.seconds) or args.seconds <= 0 or not 1 <= args.units <= 64:
        parser.error('target/seconds must be finite and positive; units must be 1..64')
    raw = args.capture.read_bytes()
    records = load_records(raw.decode(errors='replace'))
    result = {'source': str(args.capture), 'sourceSha256': hashlib.sha256(raw).hexdigest(),
              'targetFps': args.target, 'minimumSeconds': args.seconds,
              'minimumPeakUnits': args.units, 'deadlineMs': 1000 / args.target,
              'scope': 'Captured workload only; hardware identity, visual quality and long-term stability require separate evidence.',
              'records': {key: audit(item, args.target, args.seconds, args.units)
                          for key, item in records}}
    result['passed'] = bool(records) and all(item['passed'] for item in result['records'].values())
    if not records:
        result['error'] = 'No device statistics found; no performance claim can be made.'
    output = json.dumps(result, indent=2, ensure_ascii=False) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output)
    print(output, end='')
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
