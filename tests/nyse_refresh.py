"""Offline contract tests for the NYSE relay and both consumers."""
import datetime as dt
import io
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'scripts'))
import us_sessions as us
import rrg_bars
import build_fundflow

# Synthetic closures added to the standard calendar.
rows = {'2027': {'checked': '2026-01-01', 'closed': '01-01 01-05 01-18 02-15 03-26 05-31 06-18 07-05 09-06 11-25 12-24'.split(),
                 'early': ['01-06', '11-26']}}
today = dt.date(2026, 12, 29)
reply = io.BytesIO(json.dumps(rows).encode())
reply.geturl = lambda: us.CALENDAR_URL
with patch('urllib.request.urlopen', return_value=reply) as fetch:
    us.refresh_calendar()
    fetch.assert_called_once_with(us.CALENDAR_URL, timeout=6)
assert not us.is_session(dt.date(2027, 1, 5))
for change in [{'checked':'2025-12-31'}, {'early':[]}, {'closed':[]}, {'early':['01-05','11-26']}, {'early':['02-31','11-26']}]:
    assert not us.install_calendar({'2027':{**rows['2027'], **change}}, today)
with patch('urllib.request.urlopen', side_effect=TimeoutError()):
    us.refresh_calendar()
times = ['2027-01-05T22:00Z','2027-01-06T18:14Z','2027-01-06T18:15Z','2029-07-03T17:15Z']
stamps = [dt.datetime.fromisoformat(t.replace('Z','+00:00')) for t in times]
expected = ['2027-01-04','2027-01-04','2027-01-06','2029-07-03']
assert [us.last_completed_session(t).isoformat() for t in stamps] == expected
for t, keep in zip(stamps, [False, False, True, True]):
    assert bool(rrg_bars.drop_partial([(t.date().isoformat(),1)],t)) == keep
    assert bool(build_fundflow.drop_partial({t.date():1},t)) == keep
js = """
const html = require('fs').readFileSync('index.html','utf8');
const f = new Function('rows','times',html.slice(html.indexOf('const UX3_CLOSE_MIN'),html.indexOf('function ux3DataAsOf('))+
  "installNyse(rows,'2026-12-29');return times.map(t=>ux3LastDone(Date.parse(t)))");
console.log(JSON.stringify(f(...JSON.parse(require('fs').readFileSync(0,'utf8')))));
"""
assert json.loads(subprocess.check_output(['node','-e',js], cwd=root, input=json.dumps([rows,times]).encode())) == expected
print('PASS NYSE relay, stale/invalid input, JS/Python session parity, RRG and Fundflow')
