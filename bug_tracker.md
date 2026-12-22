# bug_tracker.md — PowerModel / Energy Dashboard

Part of the **basic instructions for the development environment** (see `AGENTS.md`).

**Every bug** that affects the app — crash, wrong diagram, bad chart maths, broken save, misleading UI — is logged here. Three sections: **Progress per day**, then **Open**, then **Fixed**. Newest first inside Open and Fixed.

## Agent duty

1. When a bug is reported or found, **add the entry under `## Open` immediately** (newest first in that section): timestamp, symptom, where it showed up.
2. When fixed, **update that same entry** with cause, resolution, fix time, and app version (if shipped), then **move the whole entry into `## Fixed`** (newest first there). Do not delete entries. A fixed bug must not stay under Open. There is one Progress per day section, one Open section, and one Fixed section. A `---` line sits above Progress per day, and another between Open and Fixed.
3. Keep language plain English. Separate **what the user saw** from **what was wrong in software**.
4. This log does **not** replace the in-app About changelog or `worklog.md` — it is the standing defect history.
5. Colour the `###` title: **red** while Status starts with open, **green** when it is fixed. Use `<span style="color:red">` or `<span style="color:green">` around the whole title. Change the colour when the status changes.
6. Give each new bug the next running sequence number (one higher than the highest already in this file). Put it between `BUG` and the date. Never renumber or reuse an old sequence.
7. When you open or fix a bug, update **Progress per day** in the same edit. Count an opened bug on its **Opened** London day. Count a fix on the About changelog day of **Version fixed**. If that version only says the fix was the same day, use the opened day. **Still open** is how many bugs were still open at the end of that day. Newest day first. Do not invent a day.

## Entry template

Copy this block for each new bug:

```markdown
### BUG-NNN-YYYYMMDD-NN — short title

| Field | Value |
|-------|--------|
| **Opened** | YYYY-MM-DD HH:MM (Europe/London) |
| **Status** | open / fixed |
| **Area** | tab or module |
| **Version found** | x.y.z or unknown |
| **Version fixed** | x.y.z / — |

**Symptom:** What the human saw (error text, wrong chart, crash).

**Cause:** Root cause once known (or “investigating”).

**Resolution:** What changed to fix it (files / behaviour). Empty while open.
```

IDs are `BUG-` + a running sequence (`001` is the oldest, never reused) + `-` + date + two-digit sequence for that day (`01`, `02`, …). Example: `BUG-059-20260925-02`.

---

## Progress per day

Opened is the day the bug was logged. Fixed is the day that fix shipped (the About changelog day for **Version fixed**). Still open is how many were still open at the end of that day. Newest day first.

| Day | Opened | Fixed | Still open |
|-----|--------|-------|------------|
| 2026-12-22 | 2 | 1 | 4 |
| 2026-11-25 | 3 | 3 | 3 |
| 2026-10-25 | 1 | 1 | 3 |
| 2026-10-18 | 4 | 4 | 3 |
| 2026-10-02 | 1 | 1 | 3 |
| 2026-09-30 | 2 | 2 | 3 |
| 2026-09-28 | 1 | 2 | 3 |
| 2026-09-27 | 4 | 4 | 4 |
| 2026-09-26 | 14 | 14 | 4 |
| 2026-09-25 | 5 | 5 | 4 |
| 2026-09-24 | 1 | 1 | 4 |
| 2026-09-23 | 11 | 8 | 4 |
| 2026-09-22 | 16 | 16 | 1 |
| 2026-09-21 | 10 | 9 | 1 |
| 2026-09-17 | 5 | 5 | 0 |
| 2026-09-16 | 2 | 2 | 0 |
| 2026-09-15 | 12 | 12 | 0 |

## <span style="color:red">Open</span>

### <span style="color:red">BUG-094-20261222-02 — PV String Charge counts energy across stretches with no readings</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-12-22 22:01 (Europe/London) |
| **Status** | open |
| **Area** | Physical Plant → PV String Charge (`tabs/pv_string_charge.py`: `_integrate_kwh`, `_cumulative_kwh`, `_today_totals`) |
| **Version found** | 2.10.22 (present before; found by reading the code while fixing BUG-093) |
| **Version fixed** | — |

**Symptom:** Not yet seen on screen; found in the code. The kWh for each string (the cards and the cumulative chart) is worked out by joining each stored 2-minute lot to the next one, however far apart they are. On today's view the last lot is also carried on to the present moment. If readings stop for hours in daylight, the page goes on adding energy at the last power it had, and shows it as the day's total without saying it is a guess.

**Cause:** `_integrate_kwh` and `_cumulative_kwh` use the full time between two lots with no limit, and `_today_totals` holds the last lot through now. Before 2.10.22 a repeated cloud answer was stored as new lots, which gave the same result by a different route.

**Resolution:** Empty while open. From 2.10.22 the page says when it is showing a repeated reading and that today's kWh is not measured for that stretch. The sum itself is unchanged.

### <span style="color:red">BUG-054-20260923-09 — Dashboard segmentation fault during Qt property update</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 10:13 (Europe/London) |
| **Status** | open (related fix in 2.9.418 for a concrete trigger) |
| **Area** | GUI thread (PySide / Qt) |
| **Version found** | unknown (process `python EnergyDashboard2.py`, pid 823083); recurrence pid 997613 on 2.9.417 |
| **Version fixed** | — |

**Symptom:** `./run-dashboard.sh` died with `segmentation fault (core dumped)`. zsh job `[1] 823083`. systemd-coredump has the core at 10:12 BST. Recurred 2026-09-24 01:12 on 2.9.417 (pid 997613) with the same C stack.

**Cause:** Crashing thread inside PySide `getWrapperForQObject` while Qt applies a property (`QObject::doSetProperty`) from the main event loop — deleted/wrapping widget still receiving an event. The 2.9.417 recurrence is strongly linked to QLabel `setCellWidget` on Agile Year prior-year columns (see BUG-057-20260924-01). Earlier dumps (before that change) may share the same Shiboken family with a different trigger.

**Resolution:** Partial for the Agile Year cell-widget path — removed in 2.9.418. The recurring worker-thread dumps (`_Py_HandlePending` / start_thread) are BUG-058-20260925-01, fixed in 2.9.421 by keeping Qt wrappers out of the cycle collector while leaving automatic collection on. Crash logging from 2.9.411 still applies.

### <span style="color:red">BUG-051-20260923-06 — Setup Database Export: status and SQL panes still misaligned</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 09:26 (Europe/London) |
| **Status** | open |
| **Area** | Setup & Info → Database Export (`tabs/parameters.py`) |
| **Version found** | 2.9.406 |
| **Version fixed** | — |

**Symptom:** On Setup & Info → Database Export, the layout still does not match the agreed motif (see `MOTIFS.md` §F). Reported again with a screenshot after earlier alignment work:

1. **Connected status** (e.g. “PostgreSQL DB seen” / “Database connected” / “Tables not connected (11/12)”) still sits in the **middle gap** between the Host/Port/… fields and the create-all SQL box — not immediately after the fields and left-aligned. SQLite/MySQL “Disabled” shows the same floating mid-row look.
2. **Create-all SQL** panes on the right are not lined up as one consistent column across SQLite, MySQL, and PostgreSQL (left edges / widths disagree between rows), and the SQL side still feels too wide vs “stop around mid-window” expectations from recent layout requests.

**Cause:** Investigating. Prior fix BUG-021-20260921-02 left-aligned status with `Maximum` width and gave leftover width to the SQL pane, but the three engine rows still do not share one field / status / SQL column grid in practice.

**Resolution:** Empty while open. Target per motif: status immediately after the host/file fields (left-aligned); SQL panes share one left edge and width across all three engines.

### <span style="color:red">BUG-049-20260923-04 — Dashboard freezes / goes sticky after running a while</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 09:15 (Europe/London) |
| **Status** | open |
| **Area** | GUI thread (Octopus Live, Growatt, matplotlib); Growatt HTTPS |
| **Version found** | ~2.9.404 (live PID 652826, ~9.5 h uptime) |
| **Version fixed** | — |

**Symptom:** After the dashboard has been open for a while, the window stops responding cleanly — clicks and tab changes lag or feel frozen. Reported by the human; confirmed against a live long-running process on this machine.

**Cause:** Investigating. Strong suspects from code + live process:

1. **GUI-thread database + chart work** — Octopus Live `_update_display` (GUI) calls `_attach_cumulative_pv` → `query_growatt_pv_actual`, which opens Postgres and scans `growatt_readings` with Polars `infer_schema_length=None`, then does synchronous `canvas.draw()`. Same pattern of sync `canvas.draw()` on Tasmota. A slow DB or a large window can stall the UI for seconds on every auto-refresh.
2. **Main-thread CPU** — live PID 652826 (~9.5 h): main thread alone was burning ~65 CPU ticks / 2 s while process RSS ~660 MB. Not a hard deadlock; more like the GUI event loop busy with work.
3. **Growatt HTTPS half-closed sockets** — same process had two `CLOSE-WAIT` connections to `openapi.growatt.com` / `api.growatt.com` (8.211.2.163). growattServer keeps a `requests.Session`; leaked sockets can pile up over a long session.
4. **Prior mid-session SEGV** — BUG-029-20260921-10 was a crash, not this freeze. The import race in that bug was fixed in 2.9.492. The sticky window above is still open.

**Resolution:** Empty while open. Likely fixes: move PV DB attach off the GUI thread; prefer `draw_idle`; close / recycle Growatt HTTP sessions; re-check worker→GUI Invoker paths if SEGV returns.

---

## <span style="color:green">Fixed</span>

### <span style="color:green">BUG-093-20261222-01 — Twelve days of repeated Growatt numbers shown and stored as live</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-12-22 21:32 (Europe/London) |
| **Status** | fixed (2026-12-22 22:01); the rows stored during the outage are still in the tables |
| **Area** | Growatt live (`tabs/growatt.py`, `ui/cards.py`), logger (`growatt_readings`, `pv_string_voltage`, `pv_string_charge`), collector, alarms, Battery Analysis |
| **Version found** | 2.10.21 |
| **Version fixed** | 2.10.22 |

**Symptom:** Battery Analysis on 14 days drew a dead flat line from 10 December to 22 December: SOC 10%, no PV, no charge, load 0.61 kW. The top cards showed the same figures as live, not Comms lost, so the dashboard had not flagged the inverter as not reporting. It looked as if the battery had stopped charging and the solar had stopped being used. (This entry first said the Alarms button read 0 and that no alarm was raised. The count on the button in the screenshot cannot be read, and the app keeps no alarm history after it closes, so that was not established and has been removed.)

**Cause:** The inverter's data stick reports through Grott, which passes the data on to Growatt's cloud. The Grott container stopped at 02:44:36 on 10 December, waiting for a reply from PVOutput that never came (Grott's own PVOutput upload has no time limit). From then on nothing reached Grott or the cloud. The cloud went on answering with the last figures it had. The dashboard stored that same answer as a new reading every 5 to 10 minutes: 2,796 rows in `growatt_readings` from 02:54 on 10 December are identical (SOC 10, battery 0, PV 0.0003 kW, grid −0.608 kW, load 0.6083 kW), and `pv_string_voltage` holds the same 21.6 V and 13.8 V night reading for every slot since. The only test for an inverter that has stopped reporting is the word the cloud sends in its own `lost` / `status` field (`_growatt_inverter_comms_lost`). Nothing checks how old the cloud's figures are, or that they have stopped changing. What the cloud sent in that field during the outage is not confirmed. Grott's MQTT feed was already down before this, because EMQX refuses Grott's login (`mqadmin`), so the cloud was the only source in use.

**Resolution:** `fetch/growatt_repeat.py` (`RepeatWatch`) compares the live figures of each cloud answer with the last. The same figures for 30 minutes across at least three answers means Growatt is repeating one reading. While that is so: `growatt_readings`, `pv_string_charge` and `pv_string_voltage` get no rows, nothing goes to PVOutput, the top cards show Comms lost, the Connectivity Growatt row shows Inverter offline, and the Inverter not talking alarm is raised (2 minutes after the rule trips, so about 35 minutes into an outage at one answer every 5 minutes). `services/energy_collector.py` uses the same rule. The cloud's `lost` flag is also read when it is true/false rather than a word. Run over all 30,860 stored rows from 7 November to 22 December, the rule picks out only this outage, 33 minutes in. An answer with no power figure finer than 10 W is not judged: the older login's 0.1 kW answers sat still for 45 to 80 minutes on 25 and 27 November while the house was being measured. Tested with stand-ins for the cloud, the database and the clock; not yet seen working in the running app, which needs a restart to load it. Left as it was: the 2,796 repeated rows for 10 to 22 December (and the matching string lots) are still stored and still draw as a flat line; the first half hour of any outage is still stored; Grott's own PVOutput upload, which is what stopped it, is unchanged.

### <span style="color:green">BUG-092-20261125-03 — Collector stays off after the app is reopened</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-11-25 10:51 (Europe/London) |
| **Status** | fixed |
| **Area** | Main window → Close → Close App; Setup & Info → Background collector |
| **Version found** | 2.10.20 |
| **Version fixed** | 2.10.21 |

**Symptom:** After closing and reopening the app, Background collector showed the collector stopped and the HTTP broker not healthy. It only came back after pressing Start/Restart. Boot Start was green, so it looked as if it should have been running.

**Cause:** Close App stops the energy-collector daemon on purpose. Nothing started it again when the app was next opened. Boot Start only starts it when you log in, not when the app opens.

**Resolution:** Close App now records that it stopped the daemon. The next app start starts it again, clears the record, and refreshes Setup and the tray. A Stop pressed in Setup or the tray is not recorded, so it is left stopped.

### <span style="color:green">BUG-091-20261125-02 — Collector keeps the old database address after the database moves</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-11-25 09:00 (Europe/London) |
| **Status** | fixed |
| **Area** | Setup & Info → Background collector (`services/systemd_status.py`) |
| **Version found** | 2.10.16 |
| **Version fixed** | 2.10.18 |

**Symptom:** Broker URL → Test said "Reachable but degraded". The collector could not reach PostgreSQL and stored no readings. Database → PostgreSQL on the same page already held the new address and tested fine. The advice on screen named `/etc/default/energy-collector`, which is not the file the running user session copy reads.

**Cause:** The collector reads its database address from its own settings file. That file was only written when an install script ran, so changing the PostgreSQL settings on screen never reached it. Nothing on screen could change it.

**Resolution:** Background collector has a Database line that shows the collector's database and warns when it differs from the PostgreSQL settings on the page. Apply database copies those settings into the settings file the unit itself names, changes only the five database lines, and restarts the collector if it is running. The misleading note was removed.

### <span style="color:green">BUG-090-20261125-01 — Save source puts the old MQTT username back</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-11-25 09:09 (Europe/London) |
| **Status** | fixed |
| **Area** | Setup & Info → Telemetry source (GROTT MQTT) |
| **Version found** | 2.10.16 |
| **Version fixed** | 2.10.17 |

**Symptom:** Typing a new MQTT username and password under Telemetry source and pressing Save source showed the old username again straight away. The new login was never stored.

**Cause:** Save source (and the web UI Save above it) first copied the EMQX row's host, port, username, and password over the GROTT MQTT boxes, and only then read the form. Whatever was typed there was replaced before it was saved. The copy was meant to stop an empty Grott host being stored.

**Resolution:** `_save_growatt_lan` in `energy_dashboard/tabs/parameters.py` now takes the EMQX row only for a GROTT MQTT host or login that is blank. A typed host, username, and password are saved as typed. The status line names the login that was saved. The EMQX row's own Save and Apply still copy its login to Grott and Tasmota.

### <span style="color:green">BUG-089-20261025-01 — Octopus Live cost cards crash on clock-change night</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-10-25 23:13 (Europe/London) |
| **Status** | fixed |
| **Area** | Dashboards → Octopus Live |
| **Version found** | 2.9.511 |
| **Version fixed** | 2.9.512 |

**Symptom:** Refreshing Octopus Live raised `ValueError: Cannot infer dst time from 2026-10-25 01:00:00` while updating the cost cards.

**Cause:** UK clocks went back that night, so 01:00 local time happens twice. Flooring London timestamps into half-hour slots called pandas without saying which hour to keep.

**Resolution:** Slot flooring now passes the same clock-change rules already used when localising timestamps (`ambiguous="infer"`, `nonexistent="shift_forward"`), on the cost path and the other Octopus Live slot floors.

### <span style="color:green">BUG-088-20261018-04 — Scanned MCS certificate sits on page 1</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-10-18 13:18 (Europe/London) |
| **Status** | fixed |
| **Area** | Physical Plant → MCS certificate |
| **Version found** | 2.9.506 |
| **Version fixed** | 2.9.509 |

**Symptom:** After uploading a scanned certificate the page stayed on “Reading scanned page 1…”. The form stayed empty and Read certificate stayed grey.

**Cause:** The file is a four-page picture scan with no text layer. The reader turned every page into a large image and then read each picture in turn, including the later consumer pages, so the first page alone took long enough to look stuck.

**Resolution:** A scan is read from the first two pages only, at a smaller picture size, and it stops sooner when the kilowatts and the module row are already on the first page. A digital PDF is still read as text.

### <span style="color:green">BUG-087-20261018-03 — File window hides a memory stick and clips Cancel</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-10-18 11:54 (Europe/London) |
| **Status** | fixed |
| **Area** | File window (MCS certificate upload, and the other Open / Save windows) |
| **Version found** | 2.9.504 |
| **Version fixed** | 2.9.505 |

**Symptom:** Upload certificate opened on Computer and the only drive listed was `/`. A memory stick that was plugged in did not appear. Cancel’s green border did not close at the bottom-right corner.

**Cause:** On Linux that Computer page only knows the system disk, `/`. A stick mounted under `/run/media` is a separate drive and was never added. Cancel is the bottom-right button, and the window’s resize grip was drawn over its corner.

**Resolution:** The file window lists those sticks on the left and on Computer next to `/`. The buttons sit further in from the corner so Cancel’s border can close.

### <span style="color:green">BUG-086-20261018-02 — String voltage treated a high reading as extra panels</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-10-18 10:54 (Europe/London) |
| **Status** | fixed |
| **Area** | String voltage |
| **Version found** | 2.9.501 |
| **Version fixed** | 2.9.502 |

**Symptom:** String 1's volts were described as a string of 9 panels, with a dotted line for that count. The installation is 12 panels, 6 and 6, and the MCS certificate agrees. It looked as if the chart had multiplied the reading.

**Cause:** The page inferred a panel count from the measured volts and drew it as if it were the plant. No multiplier was applied to the stored volts. The inference was still the wrong thing to show.

**Resolution:** The installed count stays the roof and the MCS certificate. A reading that sits off the datasheet is described as a reading. Physical Plant has a page to upload the certificate. The measured line is not rescaled.

### <span style="color:green">BUG-085-20261018-01 — String voltage draws a straight line across a gap</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-10-18 10:18 (Europe/London) |
| **Status** | fixed |
| **Area** | String voltage |
| **Version found** | 2.9.500 |
| **Version fixed** | 2.9.501 |

**Symptom:** The string-voltage chart showed a flat stretch and then a straight fall to 0 V at the now line, as if the afternoon had not been logged.

**Cause:** The chart joined every point with one stroke, including a live reading hours after the last stored lot. That stroke is not a measurement.

**Resolution:** A gap longer than five minutes breaks the line. The page also sets the panel datasheet (roof count times Vmp and Voc) beside the measured volts and says whether 6-and-6 or 7-and-5 matches. The measured series is not rescaled.

### <span style="color:green">BUG-084-20261002-01 — Dashboard dies while loading saved alarm rules</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-10-02 00:00 (Europe/London) |
| **Status** | fixed |
| **Area** | Alarm rules (`core/alarms.py`) |
| **Version found** | 2.9.498 |
| **Version fixed** | 2.9.499 |

**Symptom:** `./run-dashboard.sh` exited straight away. The traceback ended in `alarm_unit_problem` with `UnboundLocalError: cannot access local variable 'signal_unit'`.

**Cause:** The unit check called `signal_unit()` to ask what a signal is measured in, then stored the answer in a variable of the same name. Python treated every use of that name in the function as the local variable, including the call that had not run yet.

**Resolution:** The answer is stored under a different name, so the lookup runs. The saved rules load again. Fixed 2026-10-02 00:01 in 2.9.499. File: `core/alarms.py`.

### <span style="color:green">BUG-083-20260930-02 — Battery simulation bill had no visible working</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-30 20:45 (Europe/London) |
| **Status** | fixed |
| **Area** | Battery Simulation (`tabs/analytics.py`) |
| **Version found** | 2.9.494 |
| **Version fixed** | 2.9.495 |

**Symptom:** The annual bill bars were hard to trust. The pane listed grid kilowatt-hours for the window next to a yearly pound figure, without showing how one became the other.

**Cause:** The chart is a model. Stored load and solar are averaged into half-hours, replayed through a pack, then the window's net pounds are divided by the whole days between the first and last slot and multiplied by 365. That sum was not written out. Current (2x) is a replay of a 13 kWh pack, not the meter.

**Resolution:** The results pane now leads with that working, using the numbers from the run: samples, half-hours, coverage, prices, pack rules, window import and export pounds, the scale-up, and the highest energy each pack stored. The chart title says the bar is scaled from the model. The pounds are unchanged. Fixed 2026-09-30 20:45 in 2.9.495. Files: `tabs/analytics.py`, `content/help/analytics.py`.

### <span style="color:green">BUG-082-20260930-01 — A second dashboard or collector could start</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-30 09:09 (Europe/London) |
| **Status** | fixed |
| **Area** | Launch (`run-dashboard.sh`, energy collector / powermon broker) |
| **Version found** | 2.9.493 |
| **Version fixed** | 2.9.494 |

**Symptom:** Nothing stopped two Energy Dashboard windows, or two energy collectors. The boot service and the user-session service are the same program, and Setup already had to warn when both were running.

**Cause:** Each launch started a new process. The collector only noticed a busy HTTP port, and then kept polling anyway.

**Resolution:** One dashboard and one collector are allowed, including both at once. A second dashboard brings the existing window forward and does not open another. A second collector, whichever way it was started, exits without polling. Fixed 2026-09-30 09:09 in 2.9.494. Files: `core/single_instance.py`, `__main__.py`, `services/energy_collector.py`.

### <span style="color:green">BUG-081-20260928-01 — Segmentation fault while reading Tasmota history</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-28 15:04 (Europe/London) |
| **Status** | fixed |
| **Area** | Tasmota history read (`db/logger.py`); Python GC vs tab-bar paint |
| **Version found** | 2.9.491 (pid 987988) |
| **Version fixed** | 2.9.493 |

**Symptom:** `./run-dashboard.sh` printed `line 80: 987988 Segmentation fault (core dumped)` and `Crash logged to /home/user/.energy_dashboard_crash.log`. The process had been up since 14:18 that afternoon.

**Cause:** Not the import-hook crash fixed in 2.9.492 (that was pid 655320). This session was still 2.9.491. The background Tasmota history read was inside Python’s cycle collector at the database `fetchall`, and the main thread was painting the tab bar. Taking Qt objects out of the collector did not stop a worker collection during that paint.

**Resolution:** Automatic collection is off, so a history read cannot start one. The window thread collects cycles every 15 seconds instead. Qt objects stay out of the collector. Fixed 2026-09-28 15:04 in 2.9.493. File: `core/gc_guard.py`.

### <span style="color:green">BUG-029-20260921-10 — Mid-session SEGV (Shiboken import vs GUI paint)</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 22:13 (Europe/London) |
| **Status** | fixed |
| **Area** | Qt / threading (`core/gc_guard.py`, Octopus live fetch) |
| **Version found** | ~2.9.379 (PID 345239); recurred 2026-09-27 23:15 as pid 655320 on 2.9.491 |
| **Version fixed** | 2.9.492 |

**Symptom:** `./run-dashboard.sh` died with `segmentation fault (core dumped)`. Not an immediate launch crash. First seen as zsh `[8] 345239`. Again on 2026-09-28 as `line 80: 655320 Segmentation fault` after a session that started 22:23 the night before. Crash log: `~/.energy_dashboard_crash.log`.

**Cause:** A worker thread was inside PySide’s replaced import (`PyImport_Import` / `feature_import`) at the same moment the main thread was painting. On pid 655320 the worker was the Octopus live fetch, in `pandas.to_datetime`, and the collector had entered that import hook. The main thread was in the tab-bar paint. PySide installs the hook so `from __feature__ import snake_case` can rename methods. This app never uses that, but every import still went through Shiboken. Invoker `QueuedConnection` (2.9.380) only stopped worker slots running on the wrong thread. It left the import hook in place. Keeping Qt wrappers out of the collector (2.9.421) did not stop the hook running during a collection.

**Resolution:** After PySide has loaded, the import it saved is put back, and the regular sweep puts it back again if the hook returns. Automatic garbage collection stays on, and Qt wrappers stay out of the collector. Fixed 2026-09-28 14:25 in 2.9.492. File: `core/gc_guard.py`.

### <span style="color:green">BUG-080-20260927-04 — Dashboard feels slow after the Tasmota layout flush</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-27 22:15 (Europe/London) |
| **Status** | fixed |
| **Area** | Tasmota table / whole window |
| **Version found** | 2.9.489 |
| **Version fixed** | 2.9.490 |

**Symptom:** After the crash fix, the dashboard felt very slow.

**Cause:** Each Tasmota table update flushed every waiting layout in the whole window, including the main window resizing itself. The same update also drew the power charts twice: once to measure the labels, and once to show them.

**Resolution:** Row heights are left alone when the pane and the device count have not changed. The label measurement is kept until the chart changes size, and the visible draw is a single idle paint. Fixed 2026-09-27 22:15 in 2.9.490. File: `tabs/tasmota.py`.

### <span style="color:green">BUG-079-20260927-03 — Dashboard killed while drawing the Octopus chart</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-27 21:16 (Europe/London) |
| **Status** | fixed |
| **Area** | Tasmota device table / Octopus daily chart |
| **Version found** | 2.9.488 (same stack on 2.9.474) |
| **Version fixed** | 2.9.489 |

**Symptom:** `./run-dashboard.sh` printed `line 80: 513871 Killed` and the window was gone. The process had been running since 13:52 that afternoon.

**Cause:** Not out of memory. The core dump is an abort while drawing the Octopus daily chart. A Tasmota table update called `processEvents()`, which ran that queued chart draw inside the table update. Matplotlib’s font code cannot be entered that way, so the process aborted. The shell’s word for that stop was Killed.

**Resolution:** The table update now flushes layout only, and does not run other waiting work. File: `tabs/tasmota.py`. Fixed 2026-09-27 21:16 in 2.9.489.

### <span style="color:green">BUG-078-20260927-02 — A written alarm is not watched</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-27 13:11 (Europe/London) |
| **Status** | fixed |
| **Area** | Alarm defs / Inspect |
| **Version found** | 2.9.485 |
| **Version fixed** | 2.9.486 |

**Symptom:** Inspect on a finished rule (string A voltage and string B voltage, a differential of 20 V, for about 8 minutes, then Warning) said the sentence was not a built-in alarm, so none of the parts was watched and the rule would not fire.

**Cause:** Only the nine built-in alarms were judged. A sentence the householder wrote was stored, but nothing read a number for those signals, and Inspect stopped there.

**Resolution:** Click a signal and choose the logging table and field. After Commit, the alarm reads the latest number in that column. Inspect marks each part Triggering or Not triggering from that check. String volts are the measured DC volts on `pv_string_voltage` (`v_string1`, `v_string2`).

### <span style="color:green">BUG-077-20260927-01 — Two signals only fill half the slot</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-27 12:51 (Europe/London) |
| **Status** | fixed |
| **Area** | Alarm defs |
| **Version found** | 2.9.483 |
| **Version fixed** | 2.9.484 |

**Symptom:** A rule with one signal filled the blue slot. With two or more, the coloured pills only covered the words and left about half the dashed slot empty.

**Cause:** Extra signals were packed to the width of their labels, and a stretch ate the rest of the slot.

**Resolution:** Each signal pill grows by the same amount so together they fill the slot. AND or OR stays a small button between them.

### <span style="color:green">BUG-076-20260926-14 — Syntax Correct is an empty green box</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 19:54 (Europe/London) |
| **Status** | fixed |
| **Area** | Alarm defs |
| **Version found** | 2.9.462 |
| **Version fixed** | 2.9.463 |

**Symptom:** A finished rule was only a green outline. Syntax Correct had no background. The rules also started at the top of the spare space instead of the bottom of the window.

**Cause:** The rule fill was a 6% green that Qt did not paint, and the label was told to stay transparent. The spare space in the rule list was underneath the lines, so they sat at the top.

**Resolution:** The finished rule is filled dark green, and Syntax Correct is dark text on a solid green background. New lines are added under a stretch, so the rules rest at the bottom of the page.

### <span style="color:green">BUG-075-20260926-13 — Connectivity diagram sent Modbus through EMQX</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 19:36 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity diagram |
| **Version found** | 2.9.461 |
| **Version fixed** | 2.9.462 |

**Symptom:** The Modbus box said “↔ Dashboard · → EMQX”, and a line ran from Modbus into the broker. Modbus is the inverter’s RS485 link, in the mode set under Setup → Local Modbus check, straight to the dashboard.

**Cause:** An earlier diagram decision kept a one-way Modbus → EMQX bridge next to the direct lane. This install does not bridge Modbus onto MQTT.

**Resolution:** Removed the Modbus → EMQX line. The card subtitle is the Local Modbus check mode. Live Status can select Modbus RS485, which polls that same mode. Hybrid is unchanged.

### <span style="color:green">BUG-074-20260926-12 — Tray database block renders blank</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 15:40 (Europe/London) |
| **Status** | fixed |
| **Area** | System tray menu |
| **Version found** | 2.9.453 (running process confirmed on that build) |
| **Version fixed** | 2.9.457 |

**Symptom:** The block above Stop Broker is an empty dark strip. Two earlier colour fixes did not change it. The running dashboard was confirmed to be on the build that contained the second fix, so this is not a stale process.

**Cause:** Those four lines were widgets embedded in the menu (`QWidgetAction`). On this KDE desktop the embedded widget reserves its height but never paints, so no colour change could ever show the text. Painting by hand inside the widget did not help either — the widget itself is not drawn. Menu entries next to it (Stop Broker, Settings) render normally.

**Resolution:** The four lines are ordinary menu entries, like Stop Broker, so they use the menu's own item drawing and white item colour. Clicking one opens Show system health. A failure while formatting them now says so instead of leaving the row blank. Shipped in 2.9.457.

### <span style="color:green">BUG-073-20260926-11 — Tray database lines still unreadable</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 15:23 (Europe/London) |
| **Status** | fixed |
| **Area** | System tray menu |
| **Version found** | 2.9.452 |
| **Version fixed** | 2.9.453 |

**Symptom:** The block above Stop Broker on the tray menu is a blank dark strip. The database address, 15-minute total, 1-hour total, and stream count are still not readable.

**Cause:** Those lines were ordinary labels. The menu style painted them the same colour as the dark background, so the words disappeared. The earlier colour change did not stick.

**Resolution:** Each line is drawn directly: white text on the dark menu colour. The menu style cannot recolour it. Shipped in 2.9.453.

### <span style="color:green">BUG-072-20260926-10 — Tray menu database lines are hard to read</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 15:08 (Europe/London) |
| **Status** | fixed |
| **Area** | System tray menu |
| **Version found** | 2.9.449 |
| **Version fixed** | 2.9.450 |

**Symptom:** The database address, 15-minute and 1-hour totals, and stream count at the top of the tray menu do not stand out. The words are there, but the contrast against the menu is poor.

**Cause:** Those lines are labels painted with the dashboard’s pale text, while the menu behind them stays the desktop colour. Pale text on a light menu disappears.

**Resolution:** The tray menu, including those lines, uses the same light text on a dark background as the rest of the dashboard. Shipped in 2.9.450.

### <span style="color:green">BUG-071-20260926-09 — PV String Charge does not show string 1 and 2 contributions</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 14:00 (Europe/London) |
| **Status** | fixed |
| **Area** | PV String Charge / energy-collector |
| **Version found** | 2.9.447 |
| **Version fixed** | 2.9.448 |

**Symptom:** On PV String Charge for today, String 1 and String 2 contributions are not shown across the day. The cards still show power right now, but the charts only draw those strings from when samples started (about 13:58). Before that the plot is the solar forecast. A later look showed a thin spike of both strings from that start time only.

**Cause:** The 2-minute lots in `pv_string_charge` were written only while the dashboard was open. The energy-collector boot service (the broker on Setup & Info) stored whole-inverter Growatt readings and did not store String 1, String 2, or the charge split.

**Resolution:** Each Growatt poll in the collector now stores the same string lot. Restart the energy-collector service so it starts writing. Hours before that restart are not filled in. Shipped in 2.9.448.

### <span style="color:green">BUG-070-20260926-08 — Bottom button bar not on screen</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 12:02 (Europe/London) |
| **Status** | fixed |
| **Area** | Main window |
| **Version found** | 2.9.446 |
| **Version fixed** | 2.9.447 |

**Symptom:** The bottom bar with Refresh Page, Refresh All, Help, and Close is not on screen.

**Cause:** A tall page stretched the window past the bottom of the monitor. That bar is laid out at the bottom of the window, so it sat under the taskbar.

**Resolution:** The page area can no longer grow the window past the space above the taskbar, so the button bar stays inside the window. Shipped in 2.9.447.

### <span style="color:green">BUG-069-20260926-07 — Popup windows block copy, paste, and screenshots</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 11:58 (Europe/London) |
| **Status** | fixed |
| **Area** | Popup windows |
| **Version found** | 2.9.445 |
| **Version fixed** | 2.9.446 |

**Symptom:** From any popup in the dashboard, text cannot be copied or pasted, and a screenshot of that popup cannot be taken.

**Cause:** Every blocking popup was marked keep-above, and a timer pulled focus back to it whenever it was not the active window. That closed the Copy and Paste menu, and it took the popup off the layer a screenshot can capture.

**Resolution:** Popups are ordinary windows again. The timer only brings a popup forward when the main window has covered it. Shipped in 2.9.446.

### <span style="color:green">BUG-068-20260926-06 — Maximised window covers the bottom buttons</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 11:50 (Europe/London) |
| **Status** | fixed |
| **Area** | Main window |
| **Version found** | 2.9.444 |
| **Version fixed** | 2.9.445 |

**Symptom:** With the dashboard maximised, the window runs over the bottom of the screen and covers the taskbar buttons.

**Cause:** On this KDE session the taskbar is a floating panel, so Qt’s available screen is the full monitor. The maximise path kept the compositor’s maximised state and would not shorten the height, so the frame sat on top of the panel.

**Resolution:** Maximise now snaps the window to the usable screen above that panel, and drops the compositor’s maximised state so the shorter height sticks. Shipped in 2.9.445.

### <span style="color:green">BUG-066-20260926-04 — Connectivity Status freezes when a box or button is clicked</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 11:21 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status |
| **Version found** | 2.9.440 |
| **Version fixed** | 2.9.442 |

**Symptom:** The Connectivity Status page is unstable. Clicking a box on the diagram, or a button on the page, freezes the app. The window stops responding. A popup appears for about a second and then vanishes. The same session printed `Connection to (222.20.20.122, 8899) failed: timed out`. The stuck process (pid 2031595) did not die on a normal close and had to be force-stopped.

**Cause:** Those clicks open a blocking window. About 50 ms later the stay-on-top watcher changed that window’s flags. Qt hides a window when its flags change, so the popup flashed and disappeared while the app was still waiting for an answer. On Wayland it did not come back. A status refresh also rebuilt every Table history button; the Modbus timeout on port 8899 posts that refresh, and it could delete the button under the click. The 8899 line itself is the gateway not answering, on a background check.

**Resolution:** Stay-on-top is set before the popup is shown. Once it is visible, the watcher only raises it and does not change its flags. Diagram clicks open the popup after the mouse press has finished. A refresh keeps the existing Table history button. Shipped in 2.9.442.

### <span style="color:green">BUG-067-20260926-05 — Show Alarms on Connectivity crashes</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 11:22 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status |
| **Version found** | 2.9.440 |
| **Version fixed** | 2.9.441 |

**Symptom:** Right-click a Connectivity row and choose Show Alarms. The app prints `AttributeError: 'list' object has no attribute 'values'` and the alarm window does not open. The same session also printed `Connection to (222.20.20.122, 8899) failed: timed out`.

**Cause:** The live alarms are stored as a dictionary. The menu wrapped that dictionary in `list(...)` first, which throws the keys away, then called `.values()` on the list. The diagram refresh had the same mistake, but it swallowed the error. The 8899 line is the Modbus gateway not answering; that probe already runs off the window thread.

**Resolution:** Read the alarm dictionary’s values (or a list, if that is what is stored). Shipped in 2.9.441.

### <span style="color:green">BUG-065-20260926-03 — Degraded banner does not name the missing registers</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 11:15 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity diagram |
| **Version found** | 2.9.439 |
| **Version fixed** | 2.9.440 |

**Symptom:** The DEGRADED strip said Grott was missing 3 registers, but not which three. Clicking the strip did nothing.

**Cause:** The strip only drew a count. The field names were kept for the diagram boxes, and the strip itself was not a click target.

**Resolution:** Clicking DEGRADED opens a window that lists each missing register in plain English, with the Growatt field name. Shipped in 2.9.440.

### <span style="color:green">BUG-064-20260926-02 — Connectivity table size column stays blank</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 11:09 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status table |
| **Version found** | 2.9.438 |
| **Version fixed** | 2.9.439 |

**Symptom:** The Table size column on Connectivity Status had a heading and no figures, while the database itself held hundreds of megabytes of logged rows.

**Cause:** String-charge history was asked for a column named timestamp. The real column is time. That error aborted the rest of the database read, and the page then discarded every size it had already counted.

**Resolution:** The read uses the real column, a failed statement no longer cancels the others, and the table is redrawn when the sizes arrive. Each row also has Table history for the growth chart. Shipped in 2.9.439.

### <span style="color:green">BUG-063-20260926-01 — String voltage day menu cannot reach today after midnight</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-26 09:32 (Europe/London) |
| **Status** | fixed |
| **Area** | String voltage day menu |
| **Version found** | 2.9.436 |
| **Version fixed** | 2.9.437 |

**Symptom:** On Saturday morning the string voltage page was still on Friday. The day menu’s latest allowed day had been set when the control was built, so after midnight today could not be chosen until the page was rebuilt.

**Cause:** The calendar ceiling was captured once, at startup, so a newer day was clamped back to yesterday. On this page the jump back to today also crashed: the day value type was never imported, so Reload could not move the chart.

**Resolution:** Opening the day menu sets the latest day to the current London day, and the menu is given the calendar’s full size. String voltage imports that day type, and it follows today unless an earlier day was picked. Shipped in 2.9.437.

### <span style="color:green">BUG-062-20260925-05 — Octopus Live chart sits many hours behind on 15-minute view</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-25 13:33 (Europe/London) |
| **Status** | fixed |
| **Area** | Octopus Live chart |
| **Version found** | 2.9.435 |
| **Version fixed** | 2.9.436 |

**Symptom:** The Octopus Live chart was about 13 hours behind the clock. The status line said the telemetry query failed with HTTP 400 and the page had fallen back to REST, then shifted the chart to the latest meter reading.

**Cause:** The 15-minute button asked Octopus for a grouping named QUARTER_HOURLY. That value is not in their telemetry list (they offer 10 seconds, 1 minute, 5 minutes, 30 minutes, and 1 hour). The request came back HTTP 400, so the page used the ordinary consumption meter, which is hours behind the Home Mini.

**Resolution:** 15-minute view now requests 5-minute Home Mini readings and the chart adds those into quarter-hour slots. A rejected GraphQL call also shows Octopus’s own error text. Shipped in 2.9.436.

### <span style="color:green">BUG-060-20260925-03 — Segfault on the main thread while PySide sets a property</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-25 09:52 (Europe/London) |
| **Status** | fixed |
| **Area** | PySide / main window event loop |
| **Version found** | 2.9.423 |
| **Version fixed** | 2.9.434 |

**Symptom:** The dashboard died with a segmentation fault about 13 minutes after it started (pid 1558840, 09:49 BST). The launcher reported status 139, SIGSEGV. The crash log is `~/.energy_dashboard_crash.log`. Seen again at 10:47 BST the same day (pid 1579891): same main-thread stack, `getWrapperForQObject` while Qt set a property, then the application event filters called `getWrapperForQObject` again. Seen again at 12:45 BST (pid 1622947) while Roof layout was open: same stack, and the satellite map never appeared.

**Cause:** The main thread was inside PySide `getWrapperForQObject` while Qt was setting a property (`QObject::doSetProperty`). That property change went out through the application event filters and called `getWrapperForQObject` again. Python’s own stack was only the Qt event loop (`app.exec`), not a background history fetch. The always-on filter was the modal stay-on-top watcher. Creating the Roof layout map (`QWebEngineView`) sets a property during that wrap, so the map never appeared. This is the same PySide wrapper family as the Agile Year cell-widget crash (BUG-057-20260924-01), not the overnight worker-thread collector crash (BUG-058-20260925-01).

**Resolution:** No Python event filter is installed on the application. Blocking dialogs are pinned by a short timer instead. Octopus Live watches the Ctrl key with a timer on that page only. Shipped in 2.9.434. Restart to pick it up.

### <span style="color:green">BUG-061-20260925-04 — String voltage chart hides the last reading beside the now line</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-25 12:05 (Europe/London) |
| **Status** | fixed |
| **Area** | String voltage chart |
| **Version found** | 2.9.431 |
| **Version fixed** | 2.9.432 |

**Symptom:** Today’s string-voltage chart drew the two traces up to the teal “now” line and did not write the last volts next to that line.

**Cause:** The chart plotted the stored lots (and the live point, when Growatt Live Status had one) and the now line, and never labelled the latest reading.

**Resolution:** On today, each string’s latest measured volts are written just beside the now line, in that string’s colour. A new live reading repaints that label. Shipped in 2.9.432.

### <span style="color:green">BUG-059-20260925-02 — Do not turn garbage collection off; fix the segfault</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-25 08:01 (Europe/London) |
| **Status** | fixed |
| **Area** | Process-wide Python GC (`EnergyDashboard2.py`, `core/gc_guard.py`) |
| **Version found** | 2.9.419 |
| **Version fixed** | 2.9.421 |

**Symptom:** After the overnight segmentation fault, 2.9.419 turned off Python’s automatic cycle collector and only runs it on a timer. That is not acceptable. The crash itself still needs a fix, with garbage collection left on.

**Cause:** 2.9.419 treated the collector as the thing to disable. The fault is the dashboard segfaulting (worker thread in `query_tasmota_power_history` while the tab bar paints — see BUG-058-20260925-01). Turning collection off hides that instead of fixing it.

**Resolution:** Automatic collection is back on in 2.9.421. The crash is fixed by keeping Qt wrappers out of the cycle collector (BUG-058-20260925-01), not by switching the collector off.

### <span style="color:green">BUG-058-20260925-01 — Segfault in worker garbage collection during Tasmota history fetch</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-25 07:56 (Europe/London) |
| **Status** | fixed |
| **Area** | Tasmota history query (`db/logger.py`); Python GC vs PySide |
| **Version found** | 2.9.418 (also 2.9.417 pid 1056869; again pid 1522966 at 08:10 on 2026-09-25) |
| **Version fixed** | 2.9.421 |

**Symptom:** `./run-dashboard.sh` died with segmentation fault. Session pid 1220018 started 2026-09-24 12:26 on 2.9.418 and faulted 2026-09-25 04:57. Same shape as pid 1056869 (2.9.417) and pid 1522966 (2.9.418, died 08:10 on 2026-09-25).

**Cause:** The worker loading Tasmota history (`query_tasmota_power_history`) was inside Python’s cycle collector. At the same moment the main thread was painting the tab bar and, inside that paint, destroying a Qt object. Shiboken lets go of the Python lock during that teardown, so the worker’s collector ran across a Qt wrapper and segfaulted. The 08:10 core dump shows the main thread in `ThreadStateSaver` / `_Py_Dealloc` during `paintAndFlush`, blocked waiting for the lock the worker held inside `_Py_HandlePending`.

**Resolution:** Cyclic collection stays automatic. Qt wrappers are removed from the collector as soon as they are created (and any already alive are swept), so a background collection cannot destroy one during a repaint. Reference counting still frees them. Shipped in 2.9.421.

### <span style="color:green">BUG-057-20260924-01 — Segfault after Agile Year QLabel cell widgets (2.9.417)</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-24 01:12 (Europe/London) |
| **Status** | fixed |
| **Area** | Agile Year table (`tabs/agile_year.py`); PySide GUI thread |
| **Version found** | 2.9.417 |
| **Version fixed** | 2.9.418 |

**Symptom:** `./run-dashboard.sh` died with segmentation fault. Session started 2026-09-23 21:19 on 2.9.417; fault at 2026-09-24 01:12. Crash log: main thread in PySide `getWrapperForQObject` / `QObject::doSetProperty` during the event loop (same family as BUG-054-20260923-09).

**Cause:** 2.9.417 used `QLabel` + `setCellWidget` on the sortable Avg −1y/−2y/−3y columns. That pattern can leave a dead Shiboken wrapper still receiving property/events.

**Resolution:** Keep the smaller bracketed delta, but paint it with a `QStyledItemDelegate` and item data roles. No cell widgets on those columns.

### <span style="color:green">BUG-056-20260923-11 — Cost view charts should price only import</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 16:36 (Europe/London) |
| **Status** | fixed |
| **Area** | Octopus Live Cost charts |
| **Version found** | 2.9.413 |
| **Version fixed** | 2.9.414 |

**Symptom:** Switching View to Cost left the bottom chart as four energy lines (and/or mixed money with export). The householder wanted Cost charts to change: only the import line has a cost; Gen / Used / Exp and the bottom-right energy labels stay without cost.

**Cause:** After 2.9.412 Cost kept the bottom pane as pure kWh; the top chart used net £/h (import minus export credit).

**Resolution:** Top chart is import £/h only. Bottom chart keeps Gen / Used / Exp as kWh; Imported is cumulative £ on a right-hand axis. Day notes show import £ only.

### <span style="color:green">BUG-055-20260923-10 — Octopus Live Cost hid the four energy measures</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 15:53 (Europe/London) |
| **Status** | fixed |
| **Area** | Octopus Live (`tabs/octopus_live.py`, `ui/chart_utils.py`) |
| **Version found** | 2.9.411 |
| **Version fixed** | 2.9.412 |

**Symptom:** In Cost view the charts showed Cost rate (£/h) and Cumulative £ (Import cost / Export credit / Net). The householder said that was wrong — the measures are Generated Energy (PV), Imported Energy, Total Used Energy, and Exported Energy.

**Cause:** Cost mode replaced both panes with money. The bottom cumulative chart should stay energy; only the top pane and cards are money. Power’s cumulative pane also omitted Exported as its own line (export was only inside the used-energy formula).

**Resolution:** Bottom chart always draws the four energy series in Power and Cost. Cost keeps £/h on top and £ on the cards. Day labels are Gen / Imp / Used / Exp.

### <span style="color:green">BUG-053-20260923-08 — Octopus Live Cost Import cost looked wrong without Today</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 09:46 (Europe/London) |
| **Status** | fixed |
| **Area** | Octopus Live Cost cards (`tabs/octopus_live.py`) |
| **Version found** | 2.9.408 |
| **Version fixed** | 2.9.409 |

**Symptom:** On Cost view with a 24 h window, **Import cost** showed ~£12.68 while the cumulative chart’s today import was ~£4.50. The card looked wrong; there was no today figure on the card.

**Cause:** The large card figure is the Hours window total (yesterday’s settled portion + today). That matched the chart’s day segments added together, but the card title did not say so and Today was only in the live summary text.

**Resolution:** Keep the window total as the large figure; add smaller muted `(Today: £…)` to the right (same for Export credit). Tooltips and help spell out window vs today.

### <span style="color:green">BUG-052-20260923-07 — Dashboard would not start (Command Sim NameError)</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 09:41 (Europe/London) |
| **Status** | fixed |
| **Area** | Command Sim (`modbus/command_sim.py`) |
| **Version found** | 2.9.407 |
| **Version fixed** | 2.9.408 |

**Symptom:** `./run-dashboard.sh` crashed on launch with `NameError: name '_SPIN_FIELD_MOTIF_DB_W' is not defined` while building Command Sim.

**Cause:** Command Sim is loaded via `common.py` and does `from energy_dashboard.common import *` while that module is still initialising. Without `__all__` yet, star-import skips underscore names, so motif helpers arrived but `_SPIN_FIELD_MOTIF_DB_W` did not.

**Resolution:** Import `_SPIN_FIELD_MOTIF_DB_W` and the motif helpers explicitly from `ui.palette` / `ui.styles`.

### <span style="color:green">BUG-050-20260923-05 — Grott Setup “connected · fresh” looked white</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 09:17 (Europe/London) |
| **Status** | fixed |
| **Area** | Grott Setup (`tabs/grott_setup.py`) |
| **Version found** | 2.9.404 |
| **Version fixed** | 2.9.405 |

**Symptom:** Live feed showed `Source: hybrid · connected · fresh` in plain white, so the healthy state did not read as OK.

**Cause:** `lbl_live` stylesheet set `color: #cdd6f4`, which overrides HTML `<span style='color:…'>` on Qt labels.

**Resolution:** Dropped the stylesheet colour; “connected · fresh” is bold green (`#a6e3a1`), with bold amber/red for stale / not connected.

### <span style="color:green">BUG-048-20260923-03 — Octopus Energy Data chart stays empty</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 00:54 (Europe/London) |
| **Status** | fixed |
| **Area** | Octopus Energy Data (`tabs/octopus.py`, `fetch/octopus_rest.py`) |
| **Version found** | 2.9.403 |
| **Version fixed** | 2.9.404 |

**Symptom:** Octopus Energy Data showed “--” on every summary card and a blank white chart. Octopus Live on the same account was still drawing.

**Cause:** This tab sent the default API key from the secrets file. Octopus rejected it (HTTP 401, “Invalid API key”). The failure was thrown away and looked like “no data”. The key saved on Octopus Live is a different key, and that one is accepted.

**Resolution:** The API key box and the fetch use the saved Octopus Live key. A rejected fetch writes the reason on the chart instead of leaving a white plot.

### <span style="color:green">BUG-047-20260923-02 — Database Viewer table list was missing logger tables</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 00:31 (Europe/London) |
| **Status** | fixed |
| **Area** | Database Viewer (`tabs/database_viewer.py`) |
| **Version found** | 2.9.402 |
| **Version fixed** | 2.9.403 |

**Symptom:** The Table menu on Database Viewer listed seven tables. Solar forecast, the MIX chart, shadow-trial plans, shadow-trial scores, and connectivity history were not there.

**Cause:** The menu was a short hardcoded list, not the full logger-table set used by Setup Database.

**Resolution:** The menu is now that full set (twelve tables), and the popup is tall enough to show every name. Status uses the same set, including the two shadow-trial tables.

### <span style="color:green">BUG-046-20260923-01 — Broker test hid where the database host is set</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-23 00:23 (Europe/London) |
| **Status** | fixed |
| **Area** | Setup & Info → Background collector (`tabs/parameters.py`, `services/energy_collector.py`) |
| **Version found** | 2.9.401 |
| **Version fixed** | 2.9.402 |

**Symptom:** Broker URL test said the collector could not reach PostgreSQL (“No route to host”) and printed an address, but not which setting that address came from.

**Cause:** `/health` only returned the database driver’s raw error. The host lives in Setup & Info → PostgreSQL Host (`db/pg_host`) and, for the collector, in `POWERMON_PG_HOST`. The example env file also carried a site address.

**Resolution:** The test and the collector status line name both places and the current values. `/health` reports the host, port, and database the process was started with (no password). The example env file no longer contains a site address.

### <span style="color:green">BUG-045-20260922-16 — Battery simulator stays blank when history is too short</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 23:05 (Europe/London) |
| **Status** | fixed |
| **Area** | Battery Expansion Simulator (`tabs/analytics.py`) |
| **Version found** | 2.9.398 |
| **Version fixed** | 2.9.399 |

**Symptom:** Run Simulation with no usable history left four empty white charts (axes 0 to 1). The only explanation was a short line in the status bar: “No data. Enable database logging or fetch Octopus data.”

**Cause:** The “not enough data” path updated the status bar only. The figure was never redrawn, so it stayed on Matplotlib’s default empty axes.

**Resolution:** **2.9.399** — fewer than 48 half-hour slots (one day) from Growatt or from the Octopus fallback stops the run. The charts and Simulation Results say how many slots were found and what to do next.

### <span style="color:green">BUG-044-20260922-15 — Run Advisor stays dark green after a good run</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 23:06 (Europe/London) |
| **Status** | fixed |
| **Area** | Smart Advisor (`tabs/smart_advisor.py`, `ui/buttons.py`) |
| **Version found** | 2.9.398 |
| **Version fixed** | 2.9.399 |

**Symptom:** Run Advisor completed (recommendation, charts, “Smart Advisor complete”) but the button stayed the ordinary muted green.

**Cause:** The button always used the default primary-button style. Nothing painted the “just refreshed” pale green after a successful run.

**Resolution:** **2.9.399** — a finished run paints Run Advisor `#5daf6e` with black text (same green as a fresh page tab). A failed run paints it black with white text.

### <span style="color:green">BUG-043-20260922-14 — Launch still prints EGL DRM and GPUInfo lines</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 21:43 (Europe/London) |
| **Status** | fixed |
| **Area** | Launch (`run-dashboard.sh`, `qt_env.py`) |
| **Version found** | 2.9.397 |
| **Version fixed** | 2.9.398 |

**Symptom:** `./run-dashboard.sh` printed `EGL: Failed to query DRM render node file path. Fallback to /dev/dri/renderD128.` then `GPUInfo not initialized on GpuInfoUpdate`.

**Cause:** The earlier quiet-GPU workaround (BUG-019-20260917-05) set `LIBGL_ALWAYS_SOFTWARE` and Chromium `--disable-gpu` / `--use-gl=disabled`. Those two settings are what print the lines. Qt software OpenGL by itself does not.

**Resolution:** **2.9.398** — drop those flags on launch. Keep `QT_OPENGL=software` and the software-OpenGL attribute. Hardware GPU is still `POWERMODEL_WEBENGINE_GPU=1`.

### <span style="color:green">BUG-042-20260922-13 — Maximise shortened the window</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 21:32 (Europe/London) |
| **Status** | fixed |
| **Area** | Main window (`ui/work_area.py`) |
| **Version found** | 2.9.396 |
| **Version fixed** | 2.9.397 |

**Symptom:** Maximising left a gap under the dashboard. The window was shorter than the screen.

**Cause:** The maximise snap subtracted a guessed title-bar height from the screen, then left the maximised state and applied that shorter size.

**Resolution:** **2.9.397** — maximise stays maximised. Height is the full usable screen (above the taskbar). Width is still capped to that monitor.

### <span style="color:green">BUG-041-20260922-12 — Maximise made the window wider than the screen</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 21:23 (Europe/London) |
| **Status** | fixed |
| **Area** | Main window (`ui/work_area.py`, `main_window.py`) |
| **Version found** | 2.9.392 |
| **Version fixed** | 2.9.396 |

**Symptom:** Maximising the dashboard made it wider than the screen it was on.

**Cause:** The window manager’s maximise ignores the Qt maximum size. Pages whose layout minimum is wider than the monitor (the tab widget takes the widest page) made that maximised width follow the layout, not the screen.

**Resolution:** **2.9.396** — maximise snaps the frame to that monitor’s usable resolution. The layout is not allowed to ask for a minimum bigger than that screen.

### <span style="color:green">BUG-040-20260922-11 — Main window could grow past its monitor</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 21:12 (Europe/London) |
| **Status** | fixed |
| **Area** | Main window (`ui/work_area.py`) |
| **Version found** | 2.9.391 |
| **Version fixed** | 2.9.392 |

**Symptom:** The dashboard could be made larger than the screen it was sitting on.

**Cause:** The maximum size was raised to the layout’s minimum whenever that minimum was bigger than the monitor, so the frame was allowed to extend past that screen.

**Resolution:** **2.9.392** — the maximum is the usable area of the screen the window is on (still clear of the taskbar). Moving to another monitor updates the limit.

### <span style="color:green">BUG-039-20260922-10 — Two dashboards kick each other off MQTT every few seconds</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 11:45 (Europe/London) |
| **Status** | fixed |
| **Area** | Grott MQTT / Tasmota MQTT (`fetch/mqtt_session.py`) |
| **Version found** | 2.9.388 |
| **Version fixed** | 2.9.391 |

**Symptom:** EMQX subscriptions show MQTT sessions dropping and coming back every few seconds. Several `energy_dashboard_grott_<time>` clients sit on the broker at once, plus one `energy_dashboard_tasmota`. Later the Tasmota alarm said the broker had been down for hours.

**Cause:** Two Energy Dashboard processes were logged into the same broker. Tasmota always used the client name `energy_dashboard_tasmota`, so the broker kept only one and the other immediately signed back in. Grott used a new client name on every start and did not always close the previous session, so those sessions piled up. The plugs were not doing this.

**Resolution:** **2.9.391** — one shared broker connection named `energy_dashboard` for Grott and Tasmota. A second dashboard does not open another session. Restart and leave a single window running.

### <span style="color:green">BUG-038-20260922-09 — Octopus link missing from the status line</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 11:30 (Europe/London) |
| **Status** | fixed |
| **Area** | Octopus Live, bottom status strip |
| **Version found** | 2.9.387 |
| **Version fixed** | 2.9.388 |

**Symptom:** On Octopus Live the status next to Fetch Live Data listed GraphQL, slot counts, and how old the newest reading was. It did not say whether the link to Octopus was up. The bottom strip showed the database and Growatt/Tasmota ingest, and not Octopus.

**Cause:** That line was built only from the dataframes after a fetch. A successful GraphQL answer and a failed request were not given a connectivity word, and the footer never read the Octopus Live result.

**Resolution:** **2.9.388** — the live line leads with Connectivity (OK / REST only / stale / failed) from the last real API attempt. The footer shows the same state as Octopus. Meter-slot age stays on the line as “latest … ago”.

### <span style="color:green">BUG-037-20260922-08 — Main window sized itself under the taskbar</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 11:07 (Europe/London) |
| **Status** | fixed |
| **Area** | Main window |
| **Version found** | 2.9.386 |
| **Version fixed** | 2.9.387 |

**Symptom:** A couple of seconds after launch the dashboard grew to the full monitor and the bottom of the window (status line) sat underneath the taskbar. The panel covered that strip, so the bottom of the app could not be used.

**Cause:** Startup called `setGeometry(availableGeometry())` and then `showMaximized()`. On this KDE Wayland desktop Qt reports the available screen as the full monitor — a floating panel does not reserve that space — so maximise placed the window in the strip the taskbar occupies.

**Resolution:** **2.9.387** — the window is fitted to the usable screen. Plasma panels are asked for their edge and thickness, and that strip is kept clear. Maximise is turned into the same fit, so the bottom edge stays above the taskbar.

### <span style="color:green">BUG-036-20260922-07 — Blocking OK/Cancel box can hide behind the main window</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 11:04 (Europe/London) |
| **Status** | fixed |
| **Area** | Dialogs / message boxes |
| **Version found** | 2.9.386 |
| **Version fixed** | 2.9.387 |

**Symptom:** A box that needed OK or Cancel could fall behind the main window. The rest of the dashboard would not take clicks until that box was answered, so the app looked frozen.

**Cause:** Modal dialogs block the other windows but were not kept above them, so the window manager could bury the box.

**Resolution:** **2.9.387** — every dialog that blocks the app is pinned to the top when it opens, and raised again if another window tries to cover it. Boxes that do not block the app can still go behind.

### <span style="color:green">BUG-035-20260922-06 — Connectivity Test line stuck on “Testing…”</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 11:03 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity login panels (`dialogs/component_login.py`) |
| **Version found** | 2.9.385 |
| **Version fixed** | 2.9.386 |

**Symptom:** EMQX (and the other login popups) showed “Testing the EMQX broker with these fields…” under the buttons and never replaced it with the result. The result was a message box on Setup & Info. Closing the popup forgot the test. There was no place that said the last successful test was stale.

**Cause:** The popup only wrote a “testing” note. The test finished on the Setup tab and did not write back, and nothing stored the time of the last pass.

**Resolution:** **2.9.386** — each login panel keeps a connectivity line in the bottom-right. A fresh pass is green, a failure is red, and a pass older than one hour is amber with “Connectivity - last OK (Stale >1hr since last test)”. The time is stored in settings, so it is still there after the window is closed.

### <span style="color:green">BUG-034-20260922-05 — Agile Year end-of-chart spike ≠ table</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 10:45 (Europe/London) |
| **Status** | fixed |
| **Area** | Agile Year (`tabs/agile_year.py`) |
| **Version found** | 2.9.384 |
| **Version fixed** | 2.9.385 |

**Symptom:** The right-hand end of the year chart showed a sharp price spike. The daily high / low / average in the table for the newest days did not match that spike.

**Cause:** Two software issues, not a real Octopus day: (1) each redraw added a new matplotlib twin axis for “hours below 0p” without removing the old one, so leftover series stacked; (2) a 1–2 slot “day” at the end (open-ended standing unit rate or a timezone spill of the last half-hour) was aggregated as a full day, so its high/low/average was just those leftover slots.

**Resolution:** Remove twin axes before redraw. Ignore slots longer than two hours. Omit days with fewer than 40 half-hour slots from chart, table, and `agile_year_daily`. Daily stats are stored so the view can reload without that phantom point coming back.

### <span style="color:green">BUG-033-20260922-04 — Forecast charts wasted vertical space</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 10:35 (Europe/London) |
| **Status** | fixed |
| **Area** | Forecasts tab (Agile + solar charts) |
| **Version found** | 2.9.383 |
| **Version fixed** | 2.9.384 |

**Symptom:** The Agile price and solar panes looked squashed, with obvious empty bands above the top chart, between the two panes, and under the bottom one — the tab had the height, the charts were not using it.

**Cause:** Three separate margin costs stacked up. The per-day kWh totals drawn inside the solar pane were "made room for" by pulling the whole figure top down to 0.82, which only created dead space (the text is anchored to the axes, so it moved down too). The bottom band reserved up to 28% of the canvas for day labels, `hspace` gave the inter-pane gap 30% of a pane height, and the first build still used `tight_layout(pad=3.0)`.

**Resolution:** Margins are now computed from the real canvas height and shared between first build and redraw: top sized to the pane title (~24 px), bottom to the day-label band (capped at 18%), `hspace` 0.18. Text drawn inside the axes (day labels, per-day kWh totals) gets y-axis headroom instead of figure margin. The Forecast Summary panes start shorter (72 px) and the splitter favours the charts 8:1. Plot area goes from roughly 64% to about 80% of the canvas. File: `tabs/forecasts.py`.

### <span style="color:green">BUG-032-20260922-03 — Growatt Physical panel crowded, values clipped</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 10:20 (Europe/London) |
| **Status** | fixed |
| **Area** | Growatt Live Status (Physical — inverter & battery panel) |
| **Version found** | 2.9.383 |
| **Version fixed** | 2.9.384 |

**Symptom:** The bottom panel of Growatt Live Status was poorly arranged: three unbalanced columns, long field names running up against the value beside them, and one very tall live column.

**Cause:** Titles and values shared a free-width grid with no fixed label column, so a long title pushed into its neighbour's value. Grid items were also added with alignment flags, which shrinks a widget to its size hint — wrapping values were laid out at their minimum width and then clipped by a one-line row.

**Resolution:** Four columns (Dashboard model + Today | Battery equipage | Grid & PV live | Pack & status live) with a fixed 132 px wrapping title column, values that expand into the rest of the column, vertical dividers, and shorter titles with the full detail kept in tooltips. Alignment now lives on the labels, and wrapping labels declare height-for-width so rows grow instead of clipping. File: `tabs/growatt.py`.

### <span style="color:green">BUG-031-20260922-02 — Growatt API popup too narrow; no connection test</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 00:26 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status (Growatt API login popup) |
| **Version found** | 2.9.382 |
| **Version fixed** | 2.9.383 |

**Symptom:** Clicking Growatt API opens a short/narrow credential popup. Username, password, API key, and serial fields feel cramped. Only **Save credentials** is offered — no way to test the cloud login from that dialog.

**Cause:** `_ConnectivityDetailDialog` used a ~680 px minimum when a login panel was present, and `_CloudLogin` used the default 200 px line fields with Save only (cloud Test lived on Growatt Live Status).

**Resolution:** Login popups open at 1200 px wide; cloud Username / Password / API key / Serial expand with the dialog. **Test connection** on the Growatt API popup (and Setup & Info) always probes Growatt cloud, not Grott MQTT. Result text stays on the popup status line.

### <span style="color:green">BUG-030-20260922-01 — Architecture diagram boxes clip subtitle text</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-22 00:08 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status (architecture diagram) |
| **Version found** | 2.9.380 |
| **Version fixed** | 2.9.381 |

**Symptom:** On Energy Data Architecture, box subtitles (and ALARM/WARN lines) sit hard against the bottom edge; some secondary text looks cut off.

**Cause:** Blueprint cards in `_ARCH_SPEC` were only 40 px tall. Title + optional alarm line + subtitle need more height after scale-to-widget.

**Resolution:** Raised standard cards to 52 px (dashboard 118, inverter 190), gave battery packs a bit more height, and left more padding under titles for wrapped subtitle text. File: `tabs/connectivity.py`.

### <span style="color:green">BUG-028-20260921-09 — Sparse Grott heartbeats re-ambered registers a full frame had just published</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 21:43 (Europe/London) |
| **Status** | fixed |
| **Area** | Growatt Live / Connectivity (Grott fill-missing) |
| **Version found** | 2.9.378 |
| **Version fixed** | 2.9.379 |

**Symptom:** Connectivity showed “Grott missing N register(s) — patched from Growatt cloud (amber)” even while Grott MQTT was connected and Hybrid was selected.

**Cause:** Live MQTT on `energy/growatt` alternates full hybrid status frames (~28 keys: charge/discharge, load, grid, PV strings, today totals) with 5-key heartbeats (`soc`, `pvgridvoltage`, `pvfrequentie`, serials). `_record_grott_present` replaced the present-set with only the latest frame’s keys, so after each heartbeat every other register looked missing and fill-from-API re-ambered them. Gap-fill also keyed off the sparse frame alone, so heartbeats kept requesting cloud patches.

**Resolution:** Present-set is a union of recently published Grott keys, expired after the Grott fresh window. Amber sync and gap-fill use that set plus the display cache. The degradation banner lists the field names still cloud-filled.

---

### <span style="color:green">BUG-027-20260921-08 — Setup SQL created the tables but never granted access</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 21:17 (Europe/London) |
| **Status** | fixed |
| **Area** | Setup & Info, PostgreSQL logging |
| **Version found** | 2.9.377 |
| **Version fixed** | 2.9.378 |

**Symptom:** Setup still showed “Tables not readable (0/11)” with PostgreSQL connected, after the create script was available to run by hand.

**Cause:** All eleven logger tables already existed in `mqtt_user`, owned by `postgres`. The `emqx` login had no privilege on any of them (`has_table_privilege` false for SELECT and INSERT on all eleven) and no `CREATE` on `public`. Creating a table does not grant access to it, and the script only contained `CREATE` statements, so running it could never clear the warning.

**Resolution:** The PostgreSQL script now ends with `GRANT SELECT, INSERT, UPDATE, DELETE` on each logger table plus `USAGE, SELECT` on the `SERIAL` id sequences, naming the login from the Setup user field. UPDATE is needed by the upserts, DELETE by ring-buffer retention. The “not readable” tooltip now says a create does not imply access.

---

### <span style="color:green">BUG-026-20260921-07 — Tabs and Close frozen by Battery Analysis error box</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 21:03 (Europe/London) |
| **Status** | fixed |
| **Area** | Battery Analysis, main window |
| **Version found** | 2.9.376 |
| **Version fixed** | 2.9.377 |

**Symptom:** Page tabs would not change and the dashboard would not close. The window still painted.

**Cause:** Startup history load calls `QMessageBox.critical` when PostgreSQL has no usable `growatt_readings`. That box is modal to the main window, so tabs and Close are ignored until OK. On a wide desktop the box can sit off the screen you are looking at.

**Resolution:** The fetch failure is written to the status line. It no longer opens a dialog.

---

### <span style="color:green">BUG-025-20260921-06 — EMQX login tried to create logger tables and the server looked down</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 20:48 (Europe/London) |
| **Status** | fixed |
| **Area** | PostgreSQL logging, Setup & Info |
| **Version found** | 2.9.375 |
| **Version fixed** | 2.9.376 |

**Symptom:** Console repeated `permission denied for schema public` on `CREATE TABLE growatt_readings`, then “PostgreSQL unreachable”. Setup showed “Tables not readable (0/11)” while “Database connected” stayed green. Battery Analysis said there was no local history.

**Cause:** The app was logged in as `emqx` on database `mqtt_user` and issued `CREATE TABLE` itself. That role is not allowed to create objects in `public`. A refused create was treated as the server being down. “Not readable (0/11)” means none of the eleven logger tables can be read and written by this login (a table can exist and still be refused, as with `optimiser_shadow_plans`).

**Resolution:** The Setup CREATE script, run by hand as the database owner, is what creates every logger table. The dashboard and the collector no longer issue `CREATE TABLE` on PostgreSQL.

---

### <span style="color:green">BUG-024-20260921-05 — Ingest looked empty because the DB login cannot read logger tables</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 20:32 (Europe/London) |
| **Status** | fixed |
| **Area** | Octopus Live, footer ingest, Setup & Info |
| **Version found** | 2.9.373 |
| **Version fixed** | 2.9.374 |

**Symptom:** Octopus Live labelled “No Growatt PV in this window” on a day with real import/export; footer ingest sat at zero while PostgreSQL showed connected.

**Cause:** Setup used the MQTT broker PostgreSQL login on database `mqtt_user`. Logger tables exist and are owned by `postgres`; that login has SELECT only on EMQX’s `mqtt_users` / `mqtt_acl`. Ingest counts and the PV overlay treated permission-denied queries as “no rows”.

**Resolution:** Setup “Tables connected” now requires SELECT+INSERT on logger tables. Footer shows **INGEST no table access** with the real error. Octopus Live names a denied `growatt_readings` login instead of a missing-PV caption.

---

### <span style="color:green">BUG-023-20260921-04 — DB status said “not found” for a password failure</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 17:47 (Europe/London) |
| **Status** | fixed |
| **Area** | Setup & Info (`tabs/parameters.py`, `db/connect_probe.py`) |
| **Version found** | 2.9.369 |
| **Version fixed** | 2.9.370 |

**Symptom:** PostgreSQL showed “Database not found / Database not OK” when the server had answered `password authentication failed for user "emqx"`.

**Cause:** One “found” check and one “OK” check reused the same connect error. Auth failure was labelled as a missing database.

**Resolution:** Three explicit lines: `{engine} DB seen`, `Database connected`, `Tables connected (n/n)`. Hover for the real reason. Password failures mark DB seen (server answered) and not connected.

### <span style="color:green">BUG-022-20260921-03 — App sluggish when a database is disconnected</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 17:24 (Europe/London) |
| **Status** | fixed |
| **Area** | Database logging (`db/logger.py`, probes, Connectivity) |
| **Version found** | 2.9.368 |
| **Version fixed** | 2.9.369 |

**Symptom:** With PostgreSQL (or MySQL) ticked but unreachable, the whole dashboard feels stuck — clicks and tab changes lag for seconds at a time.

**Cause:** Connects to MySQL/Postgres used the OS TCP wait (often 1–2 minutes) with no timeout. Live PV-string writes and connectivity history called `_ensure_pg` on the GUI thread; the writer retried the same hang on every queued sample.

**Resolution:** 3-second connect timeout; exponential backoff (5–60 s) after failure; connectivity events and PV-string lots go through the writer thread. Test Connection still probes immediately (with the short timeout).

### <span style="color:green">BUG-021-20260921-02 — DB connected/disabled status centred on the right</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 17:06 (Europe/London) |
| **Status** | fixed |
| **Area** | Setup & Info (`tabs/parameters.py`) |
| **Version found** | 2.9.367 |
| **Version fixed** | 2.9.368 |

**Symptom:** SQLite/MySQL “Disabled” and PostgreSQL “Database not found / Database not OK” sat in the middle of the leftover row, looking right-justified against the window edge.

**Cause:** The backend HBox added stretch, then the status panel, then stretch (`AlignHCenter`), so the 300 px status block floated in leftover space.

**Resolution:** Status is left-aligned next to the fields (`Maximum` width). Remaining width is the create-all SQL pane.

**Follow-up:** Alignment still wrong in practice — see open **BUG-051-20260923-06** (status floats mid-row; SQL panes not one shared column).

### <span style="color:green">BUG-020-20260921-01 — Setup Database created only four tables</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-21 17:06 (Europe/London) |
| **Status** | fixed |
| **Area** | Database setup (`db/schema.py`, `db/full_schema.py`) |
| **Version found** | 2.9.367 |
| **Version fixed** | 2.9.368 |

**Symptom:** Setup Database on SQLite/MySQL/PostgreSQL did not create forecasts, Agile prices, MIX chart, shadow trial, connectivity history, or PV string charge. There was no CREATE script to inspect or copy.

**Cause:** `schema.py` only ran the original four CREATE statements. The rest existed only inside DataLogger `_ensure_*`. SQLite `_ensure` also skipped `tasmota_devices`.

**Resolution:** One `full_schema` statement list drives Setup Database, live `_ensure_*`, and the Setup & Info SQL viewer. `postgres_reset_schema.sql` now drops/recreates the same set (including current `pv_string_charge` columns).

### <span style="color:green">BUG-019-20260917-05 — Launch logs EGL DRM + GPUInfo</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-17 15:42 (Europe/London) |
| **Status** | fixed |
| **Area** | Launch (`run-dashboard.sh`, `qt_env.py`) |
| **Version found** | 2.9.366 |
| **Version fixed** | 2.9.367 |

**Symptom:** `./run-dashboard.sh` printed `EGL: Failed to query DRM render node file path. Fallback to /dev/dri/renderD128.` then `GPUInfo not initialized on GpuInfoUpdate`.

**Cause:** Qt still created an EGL context on Linux (xcb GL integration) even with Chromium `--disable-gpu`. Mesa then failed to name a DRM render node; Chromium logged GPUInfo. Same family as BUG-005-20260915-05, but the window could still appear after the noise.

**Resolution:** Software OpenGL attribute before `QApplication`, `QT_XCB_GL_INTEGRATION=none`, quieter EGL/Chromium logs. Hardware GPU remains `POWERMODEL_WEBENGINE_GPU=1`.

### <span style="color:green">BUG-018-20260917-04 — Battery Analysis capacity ignores Growatt Live Status</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-17 10:54 (Europe/London) |
| **Status** | fixed |
| **Area** | Battery Analysis (`tabs/battery_analysis.py`) |
| **Version found** | 2.9.364 |
| **Version fixed** | 2.9.365 |

**Symptom:** Battery Capacity on Battery Analysis showed 13 kWh from Setup, not the pack size Growatt Live Status already knows. Changing it here was not saved.

**Cause:** The field was a tiny line-edit filled only from Setup (`app_params.battery_capacity_kwh`). There was no Save on this tab, and Live Status equipage / rated capacity was never read.

**Resolution:** Capacity is a proper spin. Default is Growatt Live Status (detected modules × 6.5 kWh, or Grott rated capacity). The user can change it; **Save** stores it (and updates Setup). Live updates refresh the default until Save.

### <span style="color:green">BUG-017-20260917-03 — AC charge stop control unusable</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-17 10:54 (Europe/London) |
| **Status** | fixed |
| **Area** | Battery Analysis (`tabs/battery_analysis.py`) |
| **Version found** | 2.9.364 |
| **Version fixed** | 2.9.365 |

**Symptom:** AC charge stop % on Battery Analysis was a ~48 px box that clipped the value (looked empty / like “1”), so the stop SOC could not be read or set. No Save for the local target.

**Cause:** `setFixedWidth(48)` left no room for a three-digit value plus the stepper. Cloud reads used only `get_api()` (missed cached session) and a strict JSON shape, so parse often returned nothing. Writes did not read back.

**Resolution:** Full electric-blue spin 0–100%. **Save** keeps the local target. **Set on inverter** uses cached cloud auth, a more tolerant settings parse, and a 2.5 s read-back.

### <span style="color:green">BUG-016-20260917-02 — PV String Charge live kW missing from charts</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-17 10:41 (Europe/London) |
| **Status** | fixed |
| **Area** | PV String Charge (`tabs/pv_string_charge.py`) |
| **Version found** | 2.9.362 |
| **Version fixed** | 2.9.363 |

**Symptom:** Cards showed String 1 **0.31 kW** and String 2 **0.13 kW**, but neither appeared on the charts. Top pane was last-6-hours (forecast + a tall charge line); bottom was 00:00–24:00. Samples had only started ~10:38.

**Cause:** Instantaneous series were 2-minute *points* on a multi-hour axis, so a few minutes of 0.31 kW was a speck (and shorter than the 2.99 kW charge line). The two panes also used different x ranges, so “now” did not line up.

**Resolution:** Both panes use London midnight → +24 h, with a solid **Now** line. Lots are drawn as 2-minute steps and the live card kW is marked and labelled on that line so 0.31 / 0.13 stay readable. Charts are taller.

---

### <span style="color:green">BUG-015-20260917-01 — PV String Charge left axis ~40 kW at dawn</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-17 09:20 (Europe/London) |
| **Status** | fixed |
| **Area** | PV String Charge / Grott (`tabs/pv_string_charge.py`, `fetch/grott_mqtt.py`, `ui/cards.py`) |
| **Version found** | 2.9.359 |
| **Version fixed** | 2.9.360 |

**Symptom:** Chart left Y axis autoscaled to ~40 kW while live cards showed ~0.24 / 0.13 kW. String 2 “today” was ~11 kWh from 08:02 — implausible for this array. A sharp spike around 08:00 sat near 40.

**Cause:** Grott converts total PV (`ppv`) watts→kW but left `pPv1` / `pPv2` in watts. The tab then used `abs(n) > 50` before dividing: 240 W became 0.24 kW, but dawn 10–40 W stayed as 10–40 kW. Autoscale followed that leftover; integrating 40 kW for ~15 minutes produced the bogus today kWh.

**Resolution:** Grott and cloud mix_status now store string power in kW (same as `ppv`). The tab converts by comparing strings to total PV and a residential ceiling (not `> 50`). Stored lots are sanitised on load. Physical string readout still shows watts.

---

### <span style="color:green">BUG-014-20260916-02 — PV String Charge chart looked swapped vs cards</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-16 11:35 (Europe/London) |
| **Status** | fixed |
| **Area** | PV String Charge (`tabs/pv_string_charge.py`) |
| **Version found** | 2.9.356 |
| **Version fixed** | 2.9.357 |

**Symptom:** Cards said String 1 was charging more than String 2, but the history chart looked the other way around. Chart was session-only (lost on restart), stacked (so the second series sat on top), and had no 6-hour memory, cumulative energy, or solar forecast overlay.

**Cause:** The split maths and cards were correct (blue String 1, green String 2). Matplotlib `stackplot` drew String 1 from zero and stacked String 2 on top, so green sat higher on the plot even when it was the smaller share. History lived only in a RAM deque.

**Resolution:** Overlay each string from zero (50% fill, 1 px solid line). Persist samples in `pv_string_charge` and chart a rolling 6-hour window. Add cumulative estimated charge kWh (right axis) and the solar forecast (peach) for the same window.

---

### <span style="color:green">BUG-013-20260916-01 — Grott feed “lost” while MQTT still connected</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-16 10:27 (Europe/London) |
| **Status** | fixed |
| **Area** | Grott MQTT (`fetch/grott_mqtt.py`, alarms) |
| **Version found** | 2.9.355 |
| **Version fixed** | 2.9.356 |

**Symptom:** System-tray “Grott feed lost — no telemetry for 162s / 462s”. Detail said MQTT was connected but no inverter payload (fresh limit 120s). Looked like the feed kept dropping.

**Cause:** Two separate things. (1) The Shine datalogger reconnects to Grott (often around the hour) and then sends no live 0x0104/0x0136 for ~11 minutes while it handshakes with Growatt’s servers — Grott therefore publishes nothing; MQTT is fine. The 162s then 462s toasts were one gap, re-notified on the 5 min backoff. (2) Grott still MQTT’d `buffered: yes` midnight dumps (ini `sendbuf = False` stored as the string `"False"`, so the skip never fired). Those could merge old SOC/power into the live snapshot.

**Resolution:** Ignore historical/buffered Grott JSON in the dashboard. Alarm copy explains the Shine handshake quiet (not a broker drop). Log stale/recover on Connectivity history. Help/Grott Setup text updated. Grott container `sendbuf` parse patched on disk (honours `sendbuf = False` after the next Grott restart — not restarted now, to avoid another 11 min Shine handshake).

---

### <span style="color:green">BUG-012-20260915-12 — Intermittent Grott MQTT loss of communications</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 14:37 (Europe/London) |
| **Status** | fixed |
| **Area** | Grott MQTT (`fetch/grott_mqtt.py`, Growatt Live refresh) |
| **Version found** | 2.9.344 |
| **Version fixed** | 2.9.345 |

**Symptom:** Grott / GROTT MQTT link drops intermittently (Connectivity shows disconnected or stale; tray grott_lost may fire).

**Cause:** Auto / Refresh called full `apply_grott_settings()` (MQTT stop+start) whenever the snapshot was *stale*, even if the broker socket was still connected. Quiet Shine/Grott publish intervals (1–5 min) looked like “loss” and the reconnect flap made it worse. Disconnects also had weak logging/recovery.

**Resolution:** Soft re-subscribe when connected+stale; full reconnect only when the socket is down. MQTT client: reconnect backoff, watchdog reconnect, disconnect/reconnect counters, events into `connectivity_events` for Show history. Connectivity Grott row shows disconnect/reconnect counts.

---

### <span style="color:green">BUG-011-20260915-11 — Connectivity Status crash on launch (missing context menu handler)</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 14:36 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status tab init |
| **Version found** | 2.9.343 |
| **Version fixed** | 2.9.344 |

**Symptom:** `./run-dashboard.sh` failed with `AttributeError: 'ConnectivityStatusTab' object has no attribute '_on_state_context_menu'`.

**Cause:** Highlight refactor accidentally merged the State context-menu body into `_on_row_selection_changed` and dropped the `_on_state_context_menu` method while `build_ui` still connected to it.

**Resolution:** Restored `_on_state_context_menu` as its own method; row-selection highlight stays separate.

---

### <span style="color:green">BUG-010-20260915-10 — Wonderwatt detail dialog showed raw HTML tags</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 13:24 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status — Wonderwatt.com click dialog |
| **Version found** | 2.9.336 |
| **Version fixed** | 2.9.337 |

**Symptom:** Clicking Wonderwatt.com showed literal `<b>…</b>` tags instead of bold text. Share link was display-only (wattid only); no way to paste/edit the Advanced share URL in that window.

**Cause:** `_ConnectivityDetailDialog` used `QTextEdit.setPlainText`, so HTML in detail bodies was not rendered. Wonderwatt had no dedicated editor dialog (unlike Databases ring buffers).

**Resolution:** Detail dialogs render body as HTML. Wonderwatt opens `_WonderwattShareDialog` with an editable share-URL field plus Save / Test link, synced to Setup & Info and Pot. Issues. File: `tabs/connectivity.py`.

---

### <span style="color:green">BUG-009-20260915-09 — PVOutput upload thread TypeError on _log.info/warn</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 13:20 (Europe/London) |
| **Status** | fixed |
| **Area** | PVOutput upload (`main_window._maybe_upload_community_outputs`) |
| **Version found** | 2.9.334 |
| **Version fixed** | 2.9.335 |

**Symptom:** After `./run-dashboard.sh`, thread traceback `LogManager.info() missing 1 required positional argument: 'msg'` (and the same for `warn`), then a segfault.

**Cause:** `_log.info` / `_log.warn` require `(source, msg)`. The new PVOutput upload worker passed a single f-string. The exception handler made the same mistake, so recovery also failed.

**Resolution:** Call `_log.info("PVOutput", …)` / `_log.warn("PVOutput", …)`. Swept the same one-arg pattern in Refresh/Help logging and a few tab modules.

---

### <span style="color:green">BUG-008-20260915-08 — Modbus flow direction wrong; lines passed under boxes</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 12:15 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status architecture diagram |
| **Version found** | 2.9.324 |
| **Version fixed** | 2.9.325 |

**Symptom:** Diagram sent Modbus straight to the dashboard instead of feeding EMQX, and some connection curves passed underneath boxes (Tasmota→EMQX clipped the Modbus box; the cloud→dashboard line grazed the EMQX box).

**Cause:** Modbus box sat in the Growatt column with a direct dashboard link; curve anchors were not checked against box footprints after the three-pipe rework.

**Resolution:** Data flow is now Modbus → EMQX → dashboard (one-way into the broker), with the Modbus box directly under EMQX so the feed is a short vertical line. Re-anchored Tasmota→EMQX (bottom-left of broker), Growatt API→dashboard (higher attach), and Octopus/forecast attach points so no route crosses a box. EMQX health/volumes now include bridged Modbus. File: `tabs/connectivity.py`.

---

### <span style="color:green">BUG-007-20260915-07 — Diagram still showed WiFi Direct + LAN Direct boxes</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 11:25 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status architecture diagram |
| **Version found** | 2.9.323 |
| **Version fixed** | 2.9.324 |

**Symptom:** After the peer-wiring fix, the diagram still had separate “Growatt WiFi Direct” and “Growatt LAN Direct” boxes. The human wants only three Growatt connection methods: Growatt API, GROTT, Modbus.

**Cause:** WiFi Direct (stick web UI) and LAN Direct (a rename of Modbus) were kept as diagram nodes instead of collapsing to the three real pipes.

**Resolution:** Removed WiFi Direct from the architecture paint/layout. Renamed the Modbus box to **Modbus** (TCP/RTU) aligned with API and GROTT. Pipeline probe no longer treats WiFi Direct as a hop; Modbus hop id is `modbus`. Updated `architecture.md`.

---

### <span style="color:green">BUG-006-20260915-06 — Connectivity diagram chained Wi‑Fi→API and LAN→Grott</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 ~10:20 (Europe/London) |
| **Status** | fixed |
| **Area** | Connectivity Status architecture diagram |
| **Version found** | ≤2.9.322 |
| **Version fixed** | 2.9.323 |

**Symptom:** System diagram showed Growatt WiFi Direct feeding the Growatt cloud API, and LAN Direct (Modbus) feeding Grott — as if those were parent→child paths.

**Cause:** `_ConnectivityFlowDiagram` data/control edges and layout placed WiFi/LAN between the inverter and API/Grott and wired them as the upstream of those boxes. Docs had been corrected earlier; the **in-app paint** had not.

**Resolution:** Rewired peers: inverter→API, inverter→Grott→EMQX, WiFi Direct as local web-UI stub, LAN/Modbus as separate path to the dashboard. Updated click-detail text and pipeline-probe “inv_grott” so Modbus/WiFi are not treated as Grott’s parent. Files: `tabs/connectivity.py`, `connectivity/pipeline_probe.py`.

---

### <span style="color:green">BUG-005-20260915-05 — Startup SEGV “GPUInfo not initialized on GpuInfoUpdate”</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 ~10:32 (Europe/London) |
| **Status** | fixed |
| **Area** | Qt WebEngine / launch (`run-dashboard.sh`, `qt_env.py`) |
| **Version found** | ≤2.9.321 |
| **Version fixed** | 2.9.322 |

**Symptom:** `./run-dashboard.sh` printed `GPUInfo not initialized on GpuInfoUpdate` then segmentation fault.

**Cause:** Linux Mesa + Qt WebEngine Chromium GPU path; Chromium flags were applied too late / not strong enough before Qt loaded.

**Resolution:** Default software / no-GPU Chromium flags applied in `qt_env.py` at import time and again from `run-dashboard.sh`. Opt-in hardware GPU: `POWERMODEL_WEBENGINE_GPU=1`.

---

### <span style="color:green">BUG-004-20260915-04 — Tasmota pin-chart SyntaxError on launch</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 ~10:14 (Europe/London) |
| **Status** | fixed |
| **Area** | Tasmota tab (`tabs/tasmota.py`) |
| **Version found** | 2.9.320 (broken edit) |
| **Version fixed** | 2.9.320 (hotfix same day) |

**Symptom:** Dashboard failed to start with `SyntaxError` at `_set_hist_y_cap` (`blockSignals(False)        try:` jammed on one line).

**Cause:** Bad merge/edit concatenated two statements.

**Resolution:** Split into separate lines; verified with `py_compile`.

---

### <span style="color:green">BUG-003-20260915-03 — “Pin chart 2 to max 500 W” not user-settable</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 ~09:50 (Europe/London) |
| **Status** | fixed |
| **Area** | Tasmota Power History |
| **Version found** | ≤2.9.319 |
| **Version fixed** | 2.9.320 |

**Symptom:** Pin locked Y-axis hard to 500 W; user could not choose another ceiling when a spike (~3.5 kW) flattened quieter traces.

**Cause:** Pin checkbox forced 500 and disabled the flexible max control.

**Resolution:** “Pin chart 2 max” + editable watts spin (default 500), persisted; drag/presets retune the pin. Help text updated.

---

### <span style="color:green">BUG-002-20260915-02 — Roof Layout imagery chip covered map attribution</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 ~08:35 (Europe/London) |
| **Status** | fixed |
| **Area** | Roof Layout satellite map |
| **Version found** | ≤2.9.317 |
| **Version fixed** | 2.9.318 |

**Symptom:** “Imagery: Esri Wayback…” overlay sat on the bottom-right and obscured Leaflet/Esri attribution.

**Cause:** `.meta` CSS `right:8px; bottom:8px` over the attribution strip.

**Resolution:** Centre the chip (`left:50%; transform; bottom:28px`) so credits stay visible.

---

### <span style="color:green">BUG-001-20260915-01 — Tasmota matplotlib tight_layout UserWarning</span>

| Field | Value |
|-------|--------|
| **Opened** | 2026-09-15 ~08:11 (Europe/London) |
| **Status** | fixed |
| **Area** | Tasmota charts |
| **Version found** | ≤2.9.315 |
| **Version fixed** | 2.9.316 |

**Symptom:** Console spam: `Tight layout not applied. The bottom and top margins cannot be made large enough…` attributed near `processEvents`.

**Cause:** `fig.tight_layout()` on a short chart pane; warning often surfaced on a later redraw.

**Resolution:** Replaced with fixed `subplots_adjust` + mid-split positions (same pattern as other tabs).
