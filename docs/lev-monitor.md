# XAUUSD and BTCUSD in-app alerts

1. Use the existing private tva1-relay project with its PROJECT_ID and UID script property.
   Add tools/lev-monitor.gs as a separate file. Keep existing web deployments unchanged.
   With explicit OAuth scopes retain existing scopes and include datastore, script.external_request
   and script.scriptapp under https://www.googleapis.com/auth/. Confirm the owner-only
   digest/{doc} rules in TVA1-setup.md before activation. Do not open public access.
2. Run checkLevMonitor to test reads and quote availability. A false flag means no fresh
   validated quote. Check market hours, provider response and Apps Script execution logs.
3. After rolling out the updated client, run installLevMonitor once as the owner. Open the
   updated, signed-in Dashboard online until both books and satellite plans sync. Verify
   target count and advancing checkedAt via checkLevMonitor after two trigger intervals.
   Repeat after changing targets. Offline edits only apply once published.
4. Run stopLevMonitor to disable the monitor and remove its trigger. The private document
   stays in place. Foreground checks continue. No new web endpoint or broker access.

The shared users/{UID}/digest/levMonitor document contains plan keys, thresholds, last
observations, latest event and acknowledgement per active target. Only public symbol
requests go to Coinbase and Gold API. The monitor samples about once per minute, so
brief touches, outages and delayed runs can be missed. Quotes older than 90 seconds
are ignored. A crossing between fresh samples is labelled separately. Trigger runtime
and network quotas apply. With both feeds active expect about 1,440 document reads,
1,440 writes and 5,760 URL fetches per day plus client activity and retries.

A saved hit rises in Do now even after price leaves. Fresh hits can show an in-app
popup. There is no system push while closed. Acknowledgement does not place or fill
an order. Two fresh outside samples re-arm the target. Test using mock data with
node tests/lev_monitor_test.js and node tests/lev_live_test.js.
