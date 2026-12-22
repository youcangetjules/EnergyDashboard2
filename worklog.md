# worklog.md — PowerModel / Energy Dashboard

Part of the **basic instructions for the development environment** (see `AGENTS.md`).

Plain-English **development diary**. Newest day first. Under a day, newest clock time first.

Agents: after meaningful development work in a session, **append what you did** here in language a non-expert can follow — what changed for the user or the system, and why it mattered. Skip trivia (typo-only) unless it fixed a user-facing bug.

Put the notes under a `### HH:MM` heading (24-hour, Europe/London). If that day already has notes, add the new time **above** the previous time. Do not invent a clock. Days from before this rule that have no commit time stay under the date only.

Do not replace the in-app About changelog; that stays the versioned product history. This file is the human/agent work narrative.

---

## 2026-12-22

### 22:00

- Version 2.10.22. The dashboard can now tell when Growatt is repeating its last reading instead of giving a new one. If every live figure in Growatt's answer is the same for 30 minutes, the top cards show Comms lost, the Inverter not talking alarm is raised, and nothing is stored or sent to PVOutput until a new reading arrives. The charts show that time as a gap. The background collector follows the same rule. (BUG-093)
- The rule was run over every stored Growatt row from 7 November to tonight (30,860 rows). It picks out one stretch: the 10 to 22 December outage, flagged 33 minutes in. A first version also flagged 25 and 27 November. Those were real readings: the older Growatt login rounds power to 0.1 kW, and a steady load read the same for 45 to 80 minutes. Answers that coarse are now left alone.
- Growatt's own offline flag was only understood as a word. It is now read when it arrives as true or false. Whether Growatt sent that flag during the outage is not known.
- Found on the way and not fixed: PV String Charge adds up today's kWh by joining one stored lot to the next, however far apart they are, and carries the last lot on to now. Across a hole that is a guess, not a measurement. The page now says so while Growatt is repeating a reading. Logged as BUG-094, open.
- Not changed: the rows already stored for 10 to 22 December. They are repeats of one reading and still draw as a flat line. Grott's settings were not touched, so its own PVOutput upload can stop it again.
- The running dashboard and the running collector are still the old version until they are restarted. The fix was tested with stand-ins for the cloud and the database, not against the live app.
- Correction to the 21:32 note below: "raised no alarm" went further than the evidence. The screenshot shows the top cards with figures rather than Comms lost, so the dashboard had not flagged the inverter. The count on the Alarms button cannot be read, and the app keeps no alarm history after it closes, so other alarms may have been sounding.
- A mistake made while diagnosing, and put right: a test script at 21:26 loaded the app's logging code, which trimmed the dashboard's console log (`~/.energy_dashboard_console.jsonl`) to its last 5,000 lines. The full log was copied back from the copy the running dashboard still held open. Because of that swap, the running dashboard's new lines do not reach the file until the app is restarted. Test scripts now run with a scratch home folder so they cannot touch the real log or settings.

### 21:32

- Battery Analysis showed a flat line from 10 December: SOC 10%, no solar, no charging. The battery and panels had not stopped. The reporting had. The inverter's data stick sends its figures through Grott (a Docker container on this machine, 222.20.20.209), and Grott passes them on to Growatt's cloud. Grott stopped at 02:44 on 10 December, waiting on an upload to PVOutput that never answered. Nothing reached the cloud after that, and the dashboard kept storing the cloud's last answer as if it were new.
- The Grott container was restarted at 21:30 and the stick reconnected within 20 seconds. No program code changed.
- Read straight from the inverter tonight: SOC 9%, battery taking a 0.29 kW top-up, about 2 kW coming from the grid. The inverter's lifetime solar counter went from 22,294.8 kWh on 10 December to 22,344.7 kWh tonight, so the panels made about 50 kWh while the chart was flat.
- The dashboard did not notice the repeated figures and raised no alarm. Logged as BUG-093-20261222-01, still open. The rows stored for 10 to 22 December are repeats of one reading, not measurements.
- Still to do, and not done here: Grott's login to the MQTT broker is refused (it uses `mqadmin`), so the Grott feed to the dashboard is down and the cloud is the only source. Grott's own PVOutput upload is what stops it, and the dashboard already uploads to the same PVOutput system. The collector that starts at boot still has the old database address, 222.20.20.239, and has stored nothing since 27 November; it needs `sudo ./services/install-energy-collector.sh`.

## 2026-11-25

### 10:52

- After closing and reopening the app, Background collector showed the collector stopped and the HTTP broker not healthy. Close App stops the collector on purpose, and nothing started it again on the next launch. Close App now records that it stopped the collector. The next app start starts it again and refreshes Setup and the tray. A Stop pressed in Setup or the tray is left alone. (BUG-092)

### 10:50

- Setup & Info, Database Export: the SQLite row has less on its left than MySQL and PostgreSQL, so its create-all SQL box started further left and came out wider. A gap before the SQLite status is now sized after layout so the SQLite status and SQL box start at the MySQL row's left edge. All three boxes are the same width at any window size.
- Setup & Info, Wonderwatt: the Share URL box is twice as wide (392 px instead of 196 px).

### 10:46

- Setup & Info, Solar installation: the Tilt and Azimuth boxes were narrower than Latitude and Longitude above them. They are now the same width, so the two rows line up.

### 09:20

- The collector's database can now be set from the screen. Setup & Info, Background collector, has a new Database line. It shows which PostgreSQL database the collector is set to and where that is kept. It turns orange when that differs from Database → PostgreSQL on the same page, and says which part differs (host, port, database name, user, or password).
- A new Apply database button copies the page's PostgreSQL host, port, database, user, and password into the collector's settings file and restarts the collector if it is running. Only those five lines of the file change. The password is never shown.
- The boot service's settings file can only be changed by an administrator. For that copy the page says to save the PostgreSQL settings and run `sudo ./services/install-energy-collector.sh`.
- Saving the PostgreSQL settings re-checks the collector at once, so a mismatch shows straight away. The long note about `/etc/default/energy-collector` under the collector status is gone; it named the wrong file for the user session copy. Broker URL → Test gives the new comparison.

### 09:11

- On Setup & Info, Telemetry source, typing a new MQTT username and password and pressing Save source put the old ones straight back. Save source was copying the EMQX row's login over those boxes before it saved. It now saves what is typed there. The EMQX row only fills in a host or a login that is left blank. The EMQX row's own Save and Apply still copy its login to Grott and Tasmota, as before.
- The energy collector could not reach its database. Its settings file (`~/.config/energy-collector.env`) still held an old PostgreSQL address, 222.20.20.239, while the dashboard used 222.20.20.229. The file was corrected by hand and the collector restarted; it reports healthy with 13 Tasmota devices. Setting that address from the screen is still to do.

## 2026-11-16

### 09:02

- On Tasmota Devices, Poll every (s) stays editable while MQTT is listening. You can set the interval without turning MQTT off; Auto poll is still only for HTTP or broker snapshot.

### 08:28

- Battery Analysis Power Flows now puts Tot kWh consumed, imported, and generated in the top-left of every London day on the chart, not only the last three. Today still says running.

## 2026-11-10

- **2.10.14 – Resources tab.** New tab in the Controls group showing memory (RSS/VMS), CPU %, and PID for every PowerModel process. Finds the dashboard and collector daemon via their lock files in `/tmp`, then scans `/proc` for any other related processes. Shows "(not running)" for inactive services and a total RSS summary.

## 2026-11-08

- **2.10.10 – Combined Dashboard cleanup.** Thinned vertical grid lines on the right chart, added layered power bars (live solid, 1h faded, 24h very faded) to the left chart, and added a date range combo for the trends chart.

- **2.10.11 – Hub tab group with Battery SOC tile.** New "Hub" group at the leftmost position in the group strip. First tile: Battery SOC — shows current charge percentage (colour-coded green/amber/pink) and battery power state. Click to jump to Battery Analysis.

- **2.10.12 – Avg. Spot Price tab.** New tab in the Import/Export group showing daily average Agile prices as a vertical bar chart. Bars are colour-coded by price band. Default 90-day view with date range selector and import/export toggle. Uses the pre-aggregated `agile_year_daily` table.

- **2.10.13 – All tabs refresh at startup and every 15 minutes.** A bulk refresh fires 3 seconds after startup (once connections have settled), then repeats every 15 minutes via a QTimer. Also fixed QSS stylesheet parse errors in the Hub and Avg. Spot Price tabs (double `}}` in non-f-string continuations).

## 2026-11-07

- **2.10.0 – Solar forecast timezone fix.** Forecast.Solar timestamps were parsed as naive, so during BST the curve shifted an hour. Now localised to Europe/London then converted to UTC before merge.

- **2.10.1 – Alarm tray notifications double after 10 minutes.** Replaced the old stage-based backoff (4×5 min, 4×10 min, …) with: 5-min intervals for the first 10 minutes, then each interval doubles (10→20→40) capped at 60 min.

- **2.10.2 – PostgreSQL reset script includes GRANTs.** `postgres_reset_schema.sql` now has a conditional `\if :{?dashboard_login}` block that grants SELECT/INSERT/UPDATE/DELETE on all tables. Run with `-v dashboard_login=ROLE` to apply.

- **2.10.3 – Hegel renamed to Imara-RDC everywhere.** The yellow button, the tab, the database tables, the SQL script, the help text, and theme constants all changed. QSettings from the old "hegel" key are migrated automatically on startup. All 15 Imara tests pass.

- **2.10.4 – Tasmota tab group.** A new "Tasmota" group sits after Dashboards in the group strip. Tasmota Devices moves from Dashboards into it.

- **2.10.5 – Tasmota 24 hr Profile and Historical Profile tabs.** Two new analysis tabs in the Tasmota group. The 24 hr Profile shows an averaged daily power curve per device with P10–P90 envelope and outlier detection. The Historical Profile shows cumulative or daily kWh per device with a summary table.

- **2.10.6 – Fix crash on launch in Tasmota profile tabs.** `QListWidget` is not exported from `deps.py`; replaced with `QTextEdit` in the 24 hr Profile. `QAbstractItemView` replaced with `QTableWidget` in the Historical Profile.

- **2.10.7 – Flexible Chart tab.** A new general-purpose chart view in the Calculators group. Builder mode picks table/columns/WHERE/ORDER/LIMIT; SQL mode accepts raw SELECT queries. Ten preset templates for common queries (daily spend, SOC history, PV vs load, etc.). Result columns assigned to X/Y axes with Line, Scatter, Bar, Step, or Area chart types.

- **2.10.8 – Database writing alarm fires on permission-denied.** The "Database writing stops" alarm had a blind spot: when missing GRANTs caused the row-count query to fail (`db_rows_15m=None`), the `is not None` check silently treated it as "no problem." Now `None` is treated the same as zero rows, so the alarm fires as expected.

- **2.10.9 – Tasmota profile tabs show device names instead of IPs.** Both the 24 hr Profile and Historical Profile were showing raw IP addresses (e.g. "222.20.20.101") when `tasmota_readings` had no friendly name. Now they prefer the best non-IP name seen in readings, and fall back to querying the `tasmota_devices` table for the proper device name.

## 2026-10-25

### 23:13

- Octopus Live cost cards crashed on the night the UK clocks went back, when a meter reading fell in the repeated 1am hour. Slot flooring now keeps both hours instead of asking pandas to guess.

## 2026-10-20

### 09:57

- On Alarm defs, each comparison in the green list now shows on the right which signal that test is for. One name means that feed only. Multiple means more than one. All means every signal. Hover still lists the names when it says Multiple.

## 2026-10-18

### 15:09

- Panel database has an Import from Spec Sheet button. It reads a module datasheet, a normal PDF as text or a scan as a picture, and fills a row with the maker, model, watts, working voltage, open-circuit voltage, current, and size that the sheet actually prints. Anything the sheet does not print stays blank. Save is still what keeps the list.

### 13:27

- Reading a scanned MCS certificate no longer walks every page of the scan. It reads the first two pages as a smaller picture, and stops after the first page when the kilowatts and the module are already there. A normal PDF with real text is still read as text, and the figures that are printed are the ones that get filled in.

### 13:23

- The bottom bar has a yellow Imara-RDC button to the left of Alarms. The gap is the same 30px that already sits between Alarms and Refresh Page. The button opens the Imara-RDC page. It does not search other sites.

### 13:10

- Imara-RDC now has its own PostgreSQL database, named imara, on the same server as the plant log. The plant log is left in its database. The database owner creates imara with imara_postgres.sql. The Imara-RDC page stays off the tab bar until you tick it in Setup, and Check inventory is the only thing that opens that database. It does not look up PVOutput or any other site yet. Chinnor is stored as a 5 km circle. OX39 is only the name of the postcode district.

### 12:40

- Uploading an MCS certificate now reads it. A normal PDF is read as text. A scan or a photo is read as a picture, which takes a minute or two, and the page stays usable while that happens. The number, the installer, the commissioning date, the kilowatts, and the modules are filled from what is printed. Mounting rails are not counted as panels. If a scan’s product table is only partly readable, the panel total is the printed kilowatts divided by the module wattage, and the page says so. The certificate does not say how the panels are split between the two strings, and it does not print the panel voltages, so those are left alone.

### 12:15

- The file window on Upload certificate (and the other Open and Save windows) was only listing the system disk, so a memory stick did not appear. It now shows that stick by its name, on the left and on Computer next to `/`. Cancel’s border was incomplete because the resize corner covered it. The buttons sit further in, so the border closes.

### 11:49

- Physical Plant now has String design. A scenario is how many panels are in series on each string. It starts with 6 and 6, and with 7 and 5. For the panel in the database it works out the working voltage and the open-circuit voltage. You type the inverter’s lowest MPPT voltage, highest MPPT voltage, and maximum open-circuit voltage from its datasheet. A cold morning is checked only after you type the panel’s Voc temperature coefficient. The measured volts are left alone.

### 11:32

- The Close button at the bottom right now offers three choices. Minimise hides the window and leaves the energy-collector daemon running. Restart restarts that daemon and then the app. Close stops the daemon and quits the app. If the daemon cannot be stopped or restarted, the app stays open.

### 11:04

- Physical Plant now has an MCS certificate page. Upload keeps a PDF or a photo of the certificate on this computer, and the panel count, kilowatts, date, and installer can be typed from it. That record is the installation. String voltage no longer says a high reading means a different number of panels, and it does not multiply the volts the inverter reported. The house is 12 panels, 6 and 6, which the certificate agrees with.

### 10:34

- String voltage now sets the panel datasheet beside the measured line. The roof is 6 panels on string 1 and 6 on string 2 (5 and 1), all DAH DHM72x10, 550 W, 42.4 V at full power, 50.2 V open circuit, 12.97 A. Six of those should work near 254 V. The measured string 2 does. String 1 is much higher and matches about 9 of the same panel, so neither a 6-and-6 pair nor a 7-and-5 pair fits both strings. A hole in the log is left blank instead of a straight line down to the next reading.

## 2026-10-02

### 00:29

- Alarm defs now has an Edit button on each list: Signal, Comparison, Threshold, Duration, Additional Conditions, and Alarm. Edit adds, changes, or removes blocks you define yourself. The built-in blocks stay. A signal you add is either a logging column or an address and port. A comparison uses your words and still means below, above, at least, or that an address did not answer. A threshold is a unit and a number. A duration is another wait. An additional condition watches one signal. An alarm grade uses your words and still counts as critical, major, minor, or a warning. The purple column is now called Duration, and the orange one Additional Conditions.

### 00:01

- Starting the dashboard died immediately with UnboundLocalError while it loaded the saved alarm rules. The unit check used one name both for the lookup and for the answer, so Python refused the lookup. Those are now two names. Logged as BUG-084-20261002-01.

## 2026-10-01

### 23:53

- The Alarms page is now a list of rows, like a control-room alarm list. Each row has the rank, the state, the time, how long it has been true, the alarm, and the detail. Critical is red, major amber, minor yellow, and warning blue. Acknowledge means you have seen it and it stops repeating. Suppress shelves it until you unsuppress it, and that shelf is remembered. History on the page is what happened this session.

### 19:48

- On Alarm defs the red column is called Alarm. The choices are Critical, Critical because Lesser Alarm repeating, Major, Minor, Warning, Send SMS, and Create Desktop Alert. A rule you write uses that grade. A built-in alarm still decides its own grade. Older rules that already say send SMS or create a desktop alert still do.

## 2026-09-30

### 21:09

- Octopus Energy Data now has a Monthly bills tab. Load pulls each issued statement for the account on Octopus Live: electricity bought and sold, the usage and standing charges, export credit, gas when it is on the same bill, and the payment. Selecting a month lists the lines. These are the figures Octopus billed, separate from the Battery Simulation model.

### 20:45

- The annual bars on Battery Simulation were hard to trust because the pane never showed the sum. After a run it now writes the working: which half-hours were used, how average power became kilowatt-hours, the pack rules, the window's import and export pounds, and how that net is stretched to a year. It also says when a bigger pack never filled. The pounds themselves are the same model as before, not the Octopus bill. Logged as BUG-083-20260930-02.

### 09:09

- A second Energy Dashboard no longer opens. Starting it again brings the window that is already running to the front, including when that window is only in the tray. A second energy collector does not start either, so the boot service and the user-session copy cannot both poll. The dashboard and the collector can still run together. Logged as BUG-082-20260930-01.

## 2026-09-28

### 15:04

- The dashboard that was started just after 14:00 crashed again with a segmentation fault, about half an hour later. A Tasmota history read had started Python’s garbage collection while the tabs were being painted. That collection now runs on the window’s own thread, every 15 seconds, so a background read cannot start it. Logged as BUG-081-20260928-01.

### 14:25

- The dashboard that had been open since late evening crashed with a segmentation fault. An Octopus fetch was importing readings at the same moment the tab bar was painting, and that import was going through the Qt library’s own import hook. Ordinary imports now use the normal Python import again. Garbage collection stays on, and Qt objects stay out of it.

## 2026-09-27

### 22:19

- The live bar now says, while the battery is discharging, how many hours are left until the low-SOC threshold in Setup, in smaller text beside the SOC percentage. Beside the kilowatt figure it also says how fast that is, as a percent of the pack per hour. Both use the pack size from Setup. They stay blank when the battery is charging or holding.

### 22:15

- The dashboard felt slow because each Tasmota update laid out every page in the window, and the power charts were drawn twice. The table now only changes row heights when the pane or the number of devices has changed, and a live chart update draws once. The safety sweep that keeps Qt objects out of the garbage collector no longer re-scans every Qt class when nothing new has been imported.

### 21:16

- The dashboard that had been open since the afternoon aborted while drawing the Octopus daily chart. A Tasmota table update had paused to handle other waiting work, and that work started the chart draw inside the table update. Matplotlib’s font drawing cannot be entered that way, so the process stopped and the shell said Killed. The table update now only lets the layout settle, and leaves chart drawing for its own turn.

### 13:42

- Right-click a signal in the Alarm defs signal list for Define or Delete. Define asks which logging table and field hold that reading. Delete clears the choice. Clicking a signal that is already on a rule no longer opens that box.

### 13:37

- The alarm type on the right of each Alarm defs signal is now dark grey. The pale grey was hard to read on the blue pill.

### 13:22

- A rule you write on Alarm defs now fires, once you commit it. Click a signal and choose the logging table and the field that hold that reading. The alarm uses the latest number in that column. Inspect shows which parts are true, instead of saying the rule is ignored because it is not one of the built-in alarms.
- For the two string voltages, that column is the measured DC volts on each run of panels. They are stored as pv_string_voltage, v_string1 and v_string2.

### 13:13

- On the Alarm defs signal list, the alarm type (Hardware, Energy, and the rest) now sits on the right of the blue pill in 80% grey, on the same line as the name. The extra line under the name is gone, so each signal takes the same height as the other blocks.

### 12:51

- On Alarm defs, two or more signals in one rule now stretch across the whole signal slot. AND or OR stays a small button between them. Before, the coloured pills only covered the words and left the rest of the slot empty.

### 12:35

- Adds, edits, and removals on Alarm defs now wait for Commit. Until then the alarms that are running are unchanged. A rule you added or edited gets an amber outline. Commit flashes while anything is waiting, and Cancel puts every rule back.
- The rubbish bin has moved to the left, with the words Rubbish Bin beside it. Commit and Cancel sit on the right, with Cancel at the edge.

### 12:31

- Each rule on Alarm defs now has an Inspect button on the right. It opens that rule and marks every part Triggering or Not triggering from the last live check: the reading against its line, any extra condition, and whether the wait or the flapping count has been met. The last line says if the alarm is actually sounding.
- A rule that is not one of the built-in alarms is marked Not watched, because those sentences do not fire. The numbers are the same ones the alarm itself uses.

### 12:26

- How long on Alarm defs now has Is flapping. Dropping it opens a box that reads “Seen this many times in this many minutes, where the trigger threshold is exceeded for this many seconds.” You can change the three numbers, and click the block later to change them again.
- On one of the built-in alarms, that replaces the usual “it has to stay true for this long.” The alarm sounds when the line has been crossed that many times inside the window. A single long stretch counts as once. It stays sounding until those crossings are no longer inside the window, so a brief recovery does not clear it by itself.

### 12:12

- The While slot on Alarm defs is now called With additional Conditions. Its list has grown: it is daytime, it is night-time, the battery is charging, the battery is discharging, the grid is importing, the inverter is online, and Agile is in a cheap slot. These are palette blocks for writing rules; only the built-in alarms fire.
- An extra condition only means something against certain signals. "MQTT is still up" tells you about a feed or a plug, not about a string voltage. When a rule pairs a condition with a signal it has no bearing on, the sentence is still well formed, so the chip now says Syntax Correct/Non-Standard Logic - please check, on amber, and hovering it explains which condition adds nothing.
- Every signal on the palette now shows its alarm type in faint grey underneath: Hardware, Data flow, Data ingestion, Energy, Forecast, or External service.

### 12:04

- How long on Alarm defs is now a fixed list: is seen (no wait), 10 seconds, 30 seconds, 1 minute, 2 minutes, 5 minutes, 10 minutes, 30 minutes, and custom value. Custom value opens a box so you can type seconds or minutes. On a built-in alarm, that choice is how long the condition must stay true before it fires.

### 12:01

- The box that opens when you click a number on Alarm defs, including Volts, is taller so the explanation above the field is no longer cut off.

### 11:57

- The PowerMon tray menu now starts with three rows: Critical Alarms on red, Major Alarms on amber, and Minor Alarms on yellow. Each shows how many of that grade are sounding. Critical is a dead feed, the inverter offline, or the battery very low. Major is a warning that still needs a look. Minor is the house using almost all the solar, which is not a fault.

### 11:50

- The Alarms tab in Dashboards is red, and both that tab and the bottom-bar Alarms button show how many alarms are sounding, written as Alarms (n) with a space before the number.

## 2026-09-26

### 21:48

- The Growatt live bar is now Telemetry Source. You rank cloud, Grott, and Modbus as first, second, and third instead of picking one radio. If the first has nothing fresh, the next is used, and a fresh higher-ranked source takes the screen back. Hybrid and the “fill missing Grott data with API” checkbox are gone, so blank Grott registers stay blank.

### 21:44

- Alarm defs can now name four more things to watch: PV forecast, PVOutput.org, Wonderwatt, and Octopus. PV forecast, Wonderwatt, and PVOutput.org are power in kilowatts, so they can sit with spare solar. Octopus is energy in kilowatt-hours, so it will not share a comparison with a power or a percentage. A sentence built from these still does not raise an alarm on its own — only a built-in rule does that.

### 21:17

- The SMS gateway has its own page under Controls, next to Alarm defs. The phone number, the choice of HTTP or Twilio, and Test SMS live there. Setup & Info still has the alarm on/off tick, desktop pop-ups, and the hold time. Anything already saved is still used — the page writes the same settings.

### 21:12

- The little word between two signals on a rule is now a button. Click it and AND becomes OR: AND means both signals have to be true at once, OR means either one will do. The choice is saved with the rule.
- The outcome end of a rule can now also say how you are told. Drop “send SMS” or “create a desktop alert” next to the warning or critical wording, and on a rule that matches a real alarm that is what happens — text only, pop-up only, or both. Leave it alone and the Setup ticks decide, as they always did.

### 21:07

- A rule that mixes units is no longer marked Syntax Correct. Battery charge is a percentage and spare solar is power in kilowatts, so putting both on “stays below” the low-battery line now shows Syntax incorrect. Hover the row to see which units clashed. The built-in alarms still match, because each of those already compares like with like.

### 20:59

- Double-click a block on an Alarm defs rule and it comes off. You can also drop a second signal onto one that is already there; they sit side by side with “and” between them, and double-clicking one removes only that signal.

### 20:57

- The comparison list on Alarm defs was in the order each phrase was first used, so “stays below” and “stays above” sat at opposite ends. They now sit together, with the other level checks beside them, then the “it stopped” phrases, then “cannot be reached” and “is reported offline”.

### 20:55

- On Alarm defs, Tasmota device is a signal you can click. A box asks for that plug’s IP address. Once an address is saved, the “device gone quiet” alarm watches that plug and not the others.

### 20:19

- Live alarms can now text a phone. In Setup, tick SMS, put the number in, and choose an HTTP gateway address or Twilio. Test SMS sends one message so you can see the gateway answer. The password can stay in the secrets file rather than on the form. A real alarm texts on the same schedule as the desktop pop-up.

### 20:15

- Alarm defs can now use string A voltage and string B voltage as signals, and “has a differential of” as the comparison. Volts is a threshold: click it and a box asks how many volts.

### 20:11

- On Alarm defs the block lists now run down to the rules, instead of stopping short and leaving a gap. A bar between the lists and the rules can be dragged to give either side more room.

### 20:03

- On Alarm defs, clicking a block that has a number — a length of time, the hold time, the low-battery line, or the spare-solar minimum — opens a box so that figure can be changed. The alarm uses the new number.
- Each rule has a small handle on the left. Drag it to change the order. A bin at the bottom right takes a single block, or the whole rule if the handle is dropped there.

### 19:54

- On Alarm defs, a finished rule was only a green outline, and Syntax Correct was green writing with nothing behind it. The rule is now filled in, and those words sit on a solid green background.
- The rules themselves sit at the bottom of the page. The block lists stay at the top.

### 19:36

- The connectivity diagram was drawing Modbus as if it fed EMQX and then the dashboard. Modbus is the inverter’s RS485 registers. The only middle step is the mode already chosen under Setup & Info → Local Modbus check (Modbus TCP, RTU over TCP, or a USB adapter). That card now names that mode, and the EMQX arrow is gone.
- Growatt Live Status can use Modbus RS485 as the live source, alongside cloud, Grott, and Hybrid. Hybrid is unchanged. Connect and Refresh read the registers over that same Local Modbus check path.

### 19:35

- Dragging a block on Alarm defs did nothing you could see. The drag had no picture, so nothing followed the pointer, and the wording inside each slot was sitting on top of the drop target, so a drop never arrived. The lists now drag the coloured block itself, and a block only lands in a slot of the same colour.
- Each rule is numbered down the left. When the sentence is complete — signal, comparison, how long, and an outcome — the rule gets a green halo and the words “Syntax Correct” under the right-hand end. Take one of those pieces away and the halo goes. A sentence that is not one of the built-in alarms still does not fire; the hover says so.

### 19:16

- Alarm defs was taking a full screen for nine rules, because each rule was two rows of large boxes and the palette was a stack of wrapping chips. It is now the same idea as a compact rule builder: a short scrolling list for each kind of block, and one line per rule. All nine built-in alarms fit on the page with the palette still visible.
- Hovering a line shows the full WHEN / FOR / WHILE / THEN sentence. The line itself only has room for the blocks, so a long outcome is shortened with an ellipsis and the full wording stays on the hover.

### 18:01

- Alarm defs is now built from genuinely small pieces. The old chips were whole clauses — "stays below the low-battery line for the hold time" — which were too long to read and were hiding the fact that this is really three separate things: a comparison, a threshold, and a length of time. Each of those is its own draggable block now, with its own colour and its own palette column.
- A row is six boxes: the **signal** being watched (battery state of charge, spare solar, the Grott feed…), the **comparison** (stays below, is at least, drops, goes silent), the **threshold** it is measured against, **how long** it has to hold, an optional **while** for an extra condition that must also be true, and the **outcome**. A block only drops into a box of its own colour, and right-clicking a box empties it.
- Two boxes are allowed to stay empty, because some alarms genuinely have no limit to compare against: "the inverter is reported offline" has nothing to be below or above.
- Blocks shared by more than one alarm appear once in the palette, so "the hold time" is a single chip used by three rules. A row is only marked live when every block matches a built-in alarm, so changing one block turns it into a draft. As before, a sentence on this page cannot make a new alarm fire — the code behind it still has to know how to measure the thing.

### 15:59

- The two alarm pages swapped homes. **Alarms** is a new page in Dashboards: it lists whatever is sounding right now, worst first, with how long the condition has been true, and underneath it every alarm raised since the app was started. The Alarms button on the bottom bar, the red banner, and the tray menu all open that page now instead of throwing up a pop-up box you had to dismiss.
- **Alarm defs** moved to Controls, next to the Bug Tracker. It is the page that describes the rules; the Alarms page is the page that shows what those rules caught. Having the description sat in Dashboards while the live view was hidden behind a button was the wrong way round.
- The new page does not judge anything itself — it reads the one alarm monitor the tray and the banner already use, so the three can never tell you different stories. The history is for this session only, and the page says so.

### 15:42

- The tray database lines are ordinary menu entries now, the same kind as Stop Broker. They had been small embedded panels, and this desktop reserves the space for those but never draws them — which is why two colour fixes changed nothing. Clicking one of the lines opens Show system health.

### 15:39

- The group strip now says Physical Plant and Import/Export. Help pages that point at those groups use the same short names.

### 15:37

- Alarm defs is on Dashboards, after Combined Dashboard. Each row is What, Condition, and Outcome. Drag those pieces in to build the sentence. A matching sentence is a live rule. Any other mix is a draft and does not fire.

### 15:34

- Controls has an Alarm defs tab. It lists each alarm, how serious it is, how long the condition has to last, and what it means. The line at the top is the hold time and thresholds from Setup & Info.

### 15:25

- The database lines on the tray menu are drawn in white on the dark background. The menu style had been painting them the same colour as the menu, so that block looked blank.

### 15:23

- Alarms and Refresh Page have swapped on the bottom bar. Alarms is on the left, then a 30px gap, then Refresh Page.

### 15:18

- An Alarms button with a red background sits 30px to the right of Refresh Page on the bottom bar. It opens the same alarm list as the tray menu.

### 15:11

- The tray icon is a sun and a battery instead of a warning triangle. The database lines on that menu now use light text on the same dark background as the rest of the dashboard, so they can be read.

### 14:25

- Right-click the tray icon for how much data landed in the last 15 minutes and the last hour, how many streams are writing, and the database address, plus Start/Stop Broker, system health, a Settings placeholder, alarms, and Quit PowerMon. Closing the window now leaves the app in the tray. Quit PowerMon is the way out.

### 14:18

- String 1 and String 2 charge lots are now written by the energy-collector boot service, not only while the dashboard is open. Restart that service to start filling the chart. Earlier hours today are not filled in.

### 14:00

- Logged BUG-071. On PV String Charge, String 1 and String 2 contributions are not showing on the charts. Still open.

### 12:06

- The bottom button bar is back on screen. A tall page was stretching the window under the taskbar, which hid Refresh Page, Refresh All, Help, and Close. The page now stops above that bar.

### 12:00

- Popup windows can be copied, pasted, and screenshotted again. They are no longer forced above every other window, which had been closing the Copy and Paste menu and hiding the popup from the screenshot tool.

### 11:53

- Maximise no longer covers the taskbar. The window snaps to the space above the panel, so the buttons along the bottom stay visible. A guessed title-bar gap is not added back.

### 11:43

- A 2px line in 70% grey now runs under the whole tab bar, so the tabs sit on a clearer edge.

### 11:39

- Each worklog session now has a clock time under the day. A later session on the same day is written above the earlier time. Times already in git are filled in. Days that were only saved later, with no clock, stay under the date.

### 11:37

- Bug Tracker now starts with progress per day, just above the open bugs: how many were opened, how many were fixed, and how many were still open at the end of that day.

### 11:35

- Fixed BUG-066. The Connectivity popup was on screen for about a second, then Qt hid it because the stay-on-top code changed the window’s flags while the app was still waiting for an answer. Stay-on-top is now set before the popup is shown, and a status refresh no longer deletes the Table history button under the click.
- Diagnosed BUG-066. A Connectivity click opens a blocking window, then the stay-on-top watcher hides that window by changing its flags while the app is still waiting for an answer. On Wayland the window does not reliably come back, so the dashboard looks frozen. The port 8899 timeout is the Modbus gateway not answering; when that check finishes it rebuilds the Table history buttons on the window thread, which can delete the button under the click.

### 11:23

- Show Alarms on Connectivity crashed. The code wrapped the alarm dictionary in a list and then asked that list for `.values()`. It now reads the alarms correctly. The “connection to port 8899 timed out” line is the local Modbus gateway not answering; that probe already runs in the background and is not this crash.
- Logged BUG-066. Connectivity Status freezes when a diagram box or a button is clicked. Still open.

### 11:17

- Clicking the DEGRADED banner on Connectivity now opens the exact problem. If Grott is missing registers, that window names each one (what it measures, and the Growatt field) instead of only saying how many are missing.

### 11:15

- Connectivity Status was leaving the table-size column blank. One table was asked for a column it does not have, the database then refused the rest of the read, and the page threw the sizes away. Sizes show again (rows and the disk size right now). Each row has a Table history button that charts how the stored rows have grown, day by day.

### 10:06

- Roof layout’s imagery menu has its own Google historic choice. Older Google photos are not on the tile address any more, so that choice opens Google Earth’s timeline in the map panel. Satellite map brings the roof outline back. The dated archive menu is still the separate Esri set, not old Google pictures.

### 09:37

- String voltage can show one London day, or a rolling 24-hour window. The rolling window puts “now” where 22:00 sits on the day chart: 22 hours of history and two empty hours to the right, so the latest volts still fit beside the line. Today stays the default. The day menu was stuck on yesterday after midnight; opening it now allows today.

## 2026-09-25

### 13:37

- Octopus Live was about half a day behind when 15-minute was selected. Octopus rejected that grouping, so the page used the ordinary meter instead of the Home Mini. 15-minute now uses the live 5-minute readings, added up into quarter-hour slots, so the chart reaches the latest half hour.

### 13:32

- Roof layout can no longer show older Google satellite photos. The public tile address now returns the same current picture for every old version number. Dated aerial photos are still on the imagery menu as Historic satellite (the Esri archive), with Year and Release. Those frames are not old Google pictures.

### 12:53

- The Roof layout crash is fixed. Opening that page was killing the dashboard before the satellite map could appear: a watcher on every Qt event wrapped the same object twice while a property was being set. Dialogs that need an answer still stay above the main window, but that watcher is a short timer now, not a filter on the whole application. Restart to pick up 2.9.434.

### 12:50

- Panel database is a new page under Physical Plant Tools, after Roof layout. You type the modules on the roof there (maker, model, watts, size, and datasheet volts if you have them). Roof layout’s panel menu uses that list. Volts you leave blank stay blank — they are not filled from the live string reading. The 12:45 crash (pid 1622947) happened on Roof layout and the satellite map still did not appear; that is the same open BUG-060.

### 12:07

- String voltage now writes the last reading for each string beside the teal “now” line, in that string’s colour, so you can see the volts without leaving the chart.

### 10:54

- Dump logs is a new page under Controls, after Console. It shows the crash log, including core-dump stacks, so a segmentation fault can be read without opening the file by hand. The 10:47 crash (pid 1579891) is the same still-open main-thread fault as BUG-060.

### 10:49

- String voltage is now a tab under Physical Plant Tools, next to PV String Charge. It charts each string’s measured volts for a London day. Today shows the live reading. Earlier days are the stored lots only, and days before logging started are empty.

### 10:26

- Stale tab headers no longer look bigger than the rest. The light outline is drawn inside the tab, on the same shape as the green and blue ones.

### 10:12

- String voltage now has its own database table, `pv_string_voltage`. While the dashboard is open it stores each string’s measured DC volts in 2-minute lots, so a later history view has real numbers. Days before this build stay empty. On PostgreSQL the new table is created by running the Setup script as the database owner.

### 10:08

- Page tabs that are not selected and have not been refreshed now have a stronger outline and a slight white tint (10%), so they don’t disappear into the black bar.

### 10:07

- On a previous day, PV String Charge now shows each string’s percentage of that day’s solar generation, beside the kilowatt-hours. Measured battery charge is also shown as a percentage of that day’s PV.

### 09:58

- The bug log now keeps two separate lists. Open bugs come first. Fixed bugs are only under Fixed. A line sits between the two lists. A resolved bug is moved out of Open.

### 09:52

- Logged BUG-060-20260925-03. A 2.9.423 session segfaulted on the main thread while PySide was setting a Qt property (not the overnight background-collector crash). Still open.

### 09:50

- Roof layout moved from Energy Forecasts into Physical Plant Tools. Applying it still updates the forecast.

### 09:42

- On a previous day, PV String Charge cards were still showing live kilowatts (often 0). They now lead with that day’s kWh for each string. Day is a calendar dropdown instead of a stepper.

### 09:36

- PV String Charge charts were locked to today. A Day field (and Today) now opens an earlier London day from the stored 2-minute lots. The live kilowatt cards stay as “right now”. A past day is not stretched forward to the current time.

### 08:20

- On a Connectivity login (Growatt cloud and the other boxes), the test result now sits on the same row as Test, at the right, instead of a line underneath.

### 08:14

- Fixed BUG-058 and BUG-059. The 08:10 crash was a background thread inside Python’s cycle collector while the tab bar was painting and tearing down a Qt object. Automatic collection stays on. Qt objects are taken off that collector so a background pass cannot destroy one mid-repaint. Restart to pick up 2.9.421.

### 08:04

- Bug tracker titles are coloured: red while a bug is open, green once it is fixed.

### 08:02

- Logged BUG-059-20260925-02: turning off Python’s cycle collector in 2.9.419 is not the fix for the overnight segfault. Collection stays on; the crash itself is still open (BUG-058-20260925-01).

### 07:58

- The dashboard segfaulted again after being open overnight (2.9.418, and the same pattern on 2.9.417). The crash log shows a background thread garbage-collecting while it loaded Tasmota plug history from the database, at the same moment the main thread was painting the tab bar. Python’s cycle collector now runs only on the main thread, between updates, so it does not walk Qt objects from a worker. Restart to pick up 2.9.419.

## 2026-09-24

### 01:16

- A 2.9.417 session segfaulted overnight. Crash log pointed at PySide while updating a Qt property — likely the new QLabel widgets inside Agile Year’s prior-year table cells. Those cells now paint the smaller bracketed delta without cell widgets (2.9.418). Restart the dashboard to pick it up.

## 2026-09-23

### 21:18

- On Agile Year, Avg −1y / −2y / −3y now show the past average plus a smaller bracketed difference versus this day’s average (negative = cheaper than this year).

### 21:12

- Agile Year Fetch year was only asking Octopus for about a year of rates, so the table stopped around 18 Sep 2025. It now asks for about three years when that tariff has the history, so Avg −1y / −2y can fill.

### 21:09

- On Agile Year, the table now has Avg −1y / −2y / −3y: the daily average price on the same calendar date one, two, and three years earlier, taken only from days already stored. A dash means that prior date is not in the table yet. The chart is unchanged.

### 16:42

- The Octopus Live Monitor title chip is now opaque frosted glass (a soft highlight over a solid dark fill) with the same neat 1px grey border.
- On Cost view the charts change with the toggle: only Imported is priced (£/h on top, cumulative £ on a right-hand axis). Generated, Total Used, and Exported stay as kWh with no cost, including the bottom-right labels.

### 16:35

- The Octopus Live Monitor panel title now sits in a light glass chip with a neat 1px grey border, so it reads as a label rather than plain text on the frame.

### 15:58

- On Octopus Live Cost view the bottom chart had switched to pounds (import cost / export credit / net). That hid the energy story. The bottom chart now always shows Generated Energy (PV), Imported Energy, Total Used Energy, and Exported Energy. Cost still puts money on the top chart and the cards only.

### 10:23

- A segmentation fault was only a one-line “core dumped” in the terminal. The dashboard now writes those to `~/.energy_dashboard_crash.log` (the Python stacks, and the system core-dump stack for the thread that died) and adds a Crash line on the Console. Closing the window in the normal way is not recorded as a crash. The core file itself still stays with the system.

### 10:14

- On PV String Charge, clicking String 1 or String 2 opens a history table of measured generation from the stored 2-minute lots. You can open Month → Day → Hour and see each string’s kWh, the total, and how the two strings share that total.

### 09:59

- Octopus Live Cost cards were easy to misread: the large Import cost / Export credit figures are the Hours window (e.g. 24 h can mix yesterday and today), which looked “wrong” next to the cumulative chart’s today line. Those cards now keep the window as the large number and add a smaller `(Today: £…)` for London midnight to now.

### 09:42

- The dashboard would not start: Command Sim needed a motif size name that never arrived because of how that module loads through `common`. Launch works again.

### 09:31

- Setup & Info → Database Export now has **Show missing** on each engine row. It checks which logger tables are not on that database yet, lists them, and shows CREATE SQL for only those tables (PostgreSQL includes the GRANT lines for the User field).

### 09:21

- Command Sim’s Bind address (and the other fields) now use the same grey fill and blue border as Setup spins. The server and Modbus client controls sit on the left and stop around the middle of the window, instead of stretching full width or parking on the far right.

### 09:19

- Grott Setup’s Live feed line was painting “connected · fresh” in the same white as the rest of the box, because a stylesheet colour overrode the green HTML. That state is bold green again (stale / not connected stay bold amber / red). Text boxes and spins across the app now share the same slight grey fill the spin motif already used, so fields no longer disappear into the dark panel.

### 00:59

- Octopus Energy Data was asking Octopus with the default API key from the secrets file. Octopus answered “Invalid API key”, and the tab turned that into an empty white chart. It now uses the key you saved on Octopus Live (the one that account accepts) and writes the reason on the chart if a fetch still fails.

### 00:34

- Database Viewer’s table menu was a short fixed list, so solar forecast, the MIX chart, the two shadow-trial tables, and connectivity history were missing even when those tables exist. The menu now lists every logger table, the same set as the Setup CREATE script, and the popup is tall enough to show them all.

### 00:28

- The Broker URL test was showing a raw “no route to host” for the logging database without saying where that address comes from. It now says the host is the PostgreSQL Host box on Setup & Info (saved as db/pg_host), copied into POWERMON_PG_HOST for the collector, and it prints the value in the box and the value the collector is actually using. That address is not written into the program.

## 2026-09-22

### 23:55

- The GitHub front page now opens with the same introduction as the About popup in the app (Growatt and Octopus, and how to get in touch).

### 23:54

- On Octopus Live, Save has moved off the account row and now sits to the right of the Hours radios and the Power/Cost view, with a vertical line between those two controls so they do not read as one group. Test is immediately to the right of Save. It asks Octopus whether the API key and account are accepted, and it leaves the charts as they are.

### 23:32

- Commit messages on GitHub now include a short line for each change in that patch, in everyday language, so the history says what changed without opening the code.

### 23:18

- Octopus Live can now show money as well as power. A Power / Cost switch sits in the live monitor panel. Cost is the energy in each slot times the Agile spot price (import and export tariffs, VAT included). For earlier days that Octopus has already metered, the chart uses that half-hour meter — what Octopus will actually bill from — instead of the live stream. The gap between those settled days and the live stream is used as a scale on today’s running estimate, and the summary shows the factor and the days it came from. Today stays labelled as an estimate. The standing charge is not in the figure.
- From the next change onward, each version patch is its own git commit and is pushed to GitHub (`youcangetjules/EnergyDashboard2`, branch `main`). GitHub was still on 2.9.245 while this machine was on 2.9.399, and those in-between versions were never saved one at a time, so they go up together as one catch-up. After that, a patch is committed and pushed before the next one starts.
- Run Advisor now turns pale green when the run finishes cleanly, the same green a tab uses just after it refreshes. If the run fails, that button turns black so you can see the last attempt did not work.
- Battery Expansion Simulator used to leave blank charts when there was nothing to simulate, with only a short note in the status bar. It now writes on the charts and in Simulation Results that it needs at least a day of half-hour history, and how many slots it actually found.
- Starting the dashboard was still printing two graphics lines (it could not name a DRM render node, then Chromium said GPU info was not ready). Those lines were caused by the old “turn the GPU off” flags, not by a failed start. The flags are gone. The window still draws with software OpenGL, which stays quiet. Hardware graphics is still the opt-in `POWERMODEL_WEBENGINE_GPU=1`.
- Maximising was leaving a gap under the window. The snap had been cutting the title-bar height off the screen, so the window came up short. Maximise now keeps the full height of that screen, above the taskbar, and still will not grow wider than the monitor.
- Maximising the dashboard was still letting it grow wider than the screen it sits on, because the window manager’s maximise ignored the size cap and followed a layout that wanted to be wider than the monitor. Maximise now snaps the window to that screen’s usable resolution and will not go past it.
- Physical Plant Tools now holds Battery Analysis, PV String Charge, and Potential Issues (the page that was called Pot. Issues). Starting the app still opens Dashboards.
- The group that was labelled Energy Usage is now Dashboards, and it is the first group on the left. Starting the app always lands there (Growatt Live Status), instead of reopening whichever group you had open last time.
- The main window’s largest size is now the screen it is sitting on. It was allowed to grow past that monitor when the layout asked for more room than the screen had. Dragging it to another monitor updates the limit, and it still stops above the taskbar.
- The dashboard was opening a separate MQTT login for Grott and another for the Tasmota plugs, and Grott minted a new name every time it connected, so the broker filled up with sessions and two dashboard windows kicked each other off. There is now one connection, named energy_dashboard, shared by both. A second window will not open another one. Close any older dashboard before starting this version so the old sessions can drop.
- On Growatt Live, Manual packs (Auto, Apply, and Probe packs) now sits on one line instead of Probe packs dropping underneath.
- The Tasmota Power History chart title no longer explains a gap at the left of the window (when the database samples start, or a reminder to check the collector). The title is just the time window, where the line came from, and the watts cap if you pinned one.
- MQTT looked like it was dropping every few seconds on the EMQX subscriptions page. Two copies of the dashboard were signed into the broker at once (one left running since 02:47, another started at 11:28). They share one Tasmota client name, so the broker keeps kicking one off and that one signs back in and kicks the other. Extra Grott sessions from each launch were also left sitting there. The plugs themselves were not reconnecting on that few-second rhythm.
- Octopus Live used to say how many readings came back and how old the newest meter slot was, without saying whether Octopus itself answered. That line now starts with Connectivity — green when the live GraphQL stream answered, amber if only the slower half-hour REST meter is filling in or the link has gone quiet, red if the last request failed. The same word is on the bottom strip next to the database. The meter’s age is still shown separately, because a six-minute-old 5-minute slot can be a healthy link.
- The dashboard was stretching to the full monitor a moment after launch, so the bottom of the window sat under the taskbar and that strip could not be clicked. It now stops above the panel. Maximise does the same, instead of covering the bar. Message boxes that need OK or Cancel stay on top of the app so they cannot hide behind the main window and leave everything else stuck.
- Test on a Connectivity login (EMQX, Grott, Growatt cloud, the inverter web page, Modbus, PVOutput, and each database) now leaves a line in the bottom-right of that panel. Green means the last test passed, red means it failed. If that pass is more than an hour old the line turns amber and reads “Connectivity - last OK (Stale >1hr since last test)”. Closing the window does not wipe it — the time is remembered, and an open panel flips to amber on its own after the hour.
- Agile Year now writes each day’s high / low / average into the database (`agile_year_daily`) as well as the half-hour slots. Opening the tab can show stored days immediately, then Fetch year refreshes from Octopus. The spike at the far right of the chart was not a real expensive day in the table — it was leftover overlay axes plus a 1–2 slot “ghost” day (a standing rate or timezone spill). Those sparse days are dropped, so the line matches the table. Four trend-line tick boxes (Monthly, YTD, Yearly, Since start) sit on the toolbar; the table has resizable columns plus % vs long-term trend and how many standard deviations each day sits from that line. On PostgreSQL, run the Setup CREATE script once so the new table exists (the app login still cannot create tables).
- The bottom panel of Growatt Live Status is now four columns instead of three lopsided ones: dashboard model plus today's energy, battery equipage (packs, chemistry, serials), grid & PV live readings, and pack & status live readings, with a faint divider between each. Field names sit in their own fixed-width column that wraps, so a long name can no longer run under the value beside it, and values that need two lines get two lines instead of being cut off. Names are shorter; the full explanation is still in the hover tooltip.
- Forecast charts now use the height they are given. Previously the app shrank the whole figure to make room for the per-day kWh totals written inside the solar chart, which just left empty bands above and below — the totals moved down with the chart anyway. Those labels now get breathing room inside the chart (a little extra headroom on the y-axis) and the figure keeps its full height, so the two panes take about 80% of the canvas instead of roughly 64%. The Forecast Summary boxes at the bottom start shorter and the divider favours the charts.
- Growatt API popup (and other Connectivity logins) open about 1200 px wide so Username, Password, API key, and Serial have room. **Test connection** on that popup (and on Setup & Info) checks Growatt cloud login and a live inverter read — result stays on the popup line, not a blocking box.
- Controls group has a new **Bug Tracker** tab that shows the same `bug_tracker.md` file agents keep at the project root (open bugs, then fixed). Reload refreshes from disk; the tab does not write the file.
- Connectivity architecture boxes were too short: ALARM/WARN and the second line of text sat on the bottom edge. Cards are a little taller now so that text fits.

## 2026-09-21

- Long-running dashboard PID 345239 died with a segmentation fault around 22:13. Core dump shows a background thread importing through Shiboken while the main window was painting — not the old WebEngine GPU startup crash. Fresh launch is fine. Worker→GUI callbacks now always queue onto the GUI thread (`Invoker`) so a plain Python thread cannot run UI code by accident.
- Grott “missing registers” amber was misleading overnight: the stick publishes full status frames and short heartbeats (SOC + grid volts/hertz). The heartbeat was wiping the app’s memory of which registers Grott had already sent, so those fields were patched from the Growatt cloud again. Recent Grott registers now stay “present” across heartbeats, and the Connectivity banner names any fields that are still cloud-filled.
- Checked the actual database: all eleven logger tables already existed in `mqtt_user`, owned by `postgres`, and the `emqx` login had no rights on any of them. Creating a table does not give access to it, so the create script alone could never fix “Tables not readable”. The PostgreSQL script now also grants that login read and write on those tables (and the id sequences), named from the User field. Run the whole thing yourself as the database owner.
- Battery Analysis was opening a blocking error box when it could not read battery history. That froze the tab bar and the Close button. The same words now stay on the status line, so the rest of the window keeps working.
- PostgreSQL tables are created by the SQL on Setup & Info, which you run yourself as the database owner. That script creates every logger table. The EMQX login is not allowed to create them, and the app no longer tries. “Tables not readable (0/11)” means that login can connect but cannot use the eleven logger tables.
- Clicking a box on the Connectivity diagram now shows that component’s login under the status text — the same usernames, passwords, and API keys as Setup & Info (or the Octopus tabs, for the Octopus box). Save and Test write back to those same fields. Boxes with nothing to sign in to (battery, forecast, AI, the dashboard itself) stay as they were. Wonderwatt already had its share link.
- Setup & Info database rows now show the prepared CREATE script for that engine on the right (every table the dashboard logs into), plus Copy SQL. Setup Database runs that same script, so SQLite/MySQL/PostgreSQL get the full set — not just the old four tables.
- Connected / Disabled / Database not found text sits immediately left of that SQL, left-aligned, instead of floating in the middle of the leftover space.
- If MySQL or PostgreSQL is ticked but the server is down, the app used to stall on long network waits (clicks felt stuck). It now gives up after a few seconds, waits before retrying, and keeps the rest of the dashboard moving. Logging resumes on its own when the database is back.
- Setup database status now says three separate things: whether that engine’s database was seen, whether we connected, and whether the logger tables are there. Hover the red line for the detailed reason (wrong password vs missing database vs host down).
- New Energy Forecasts tab <b>Agile Year</b>, next to Agile Spot Prices. It looks back a bit over a year and, for each London day, shows the highest, lowest and average Agile slot price, plus how many hours that day were below 0p (the times Octopus paid you to import, on import view). Fetch year talks to Octopus; it does not invent missing days.
- A two-line strip now sits across the bottom of the window (above Refresh / Help / Close). Line 1 is whether the logging database is connected and how much Growatt + Tasmota data arrived in the last 15 minutes, hour, and since London midnight. Line 2 is the whole PC’s CPU and RAM, including a rolling one-hour average. Hover for this-app CPU/RAM. The database poll runs in the background and gives up after a few seconds if the server is down.
- Live alarms (banner + tray) now also fire when the logging database is unreachable, when Growatt/Tasmota rows stop landing while those devices are still live, when Growatt says the inverter is offline, when Tasmota MQTT drops, or when a named plug/CT goes quiet. Battery/Grott alarms are unchanged.
- Octopus Live “No Growatt PV” and a footer ingest of 0 were not a quiet solar day: PostgreSQL was connected as the MQTT user, which is not allowed to read `growatt_readings`. Setup now says tables are not readable; ingest says no table access; the chart names that permission problem.

---

## 2026-09-17

- `./run-dashboard.sh` was printing two GPU lines (EGL couldn’t find a DRM render node, then Chromium “GPUInfo not initialized”). That is the same Linux graphics probe that used to crash the app; it now stays on software drawing and those messages should stay quiet. Use `POWERMODEL_WEBENGINE_GPU=1` only if you want the real GPU back.
- PV String Charge: the third (lifetime) chart under today’s kW and kWh panes is gone. Those two charts now use the extra height.
- Battery Analysis: the AC charge stop box was too narrow to show the number, so it looked broken. It is a proper spin now (0–100%). Battery capacity defaults from Growatt Live Status (you can still change it here). <b>Save</b> stores capacity, low-SOC threshold, and charge-stop % on this computer; <b>Set on inverter</b> is the write to the MIX and now checks the inverter read-back.
- Battery Analysis: next to Fetch Battery History there is a <b>Refresh every: … min</b> spin so the SOC/power charts can keep up without clicking. 0 is Off; the interval is remembered.
- Octopus Energy Data: under the daily import/export and £ charts there is now a weekly row — Monday to Sunday totals for power (kWh) and net cost (£), with a dashed trend so you can see whether each is drifting up or down week by week. A week that only has a few days in the selected range is shown paler and not multiplied up to seven days.
- PV String Charge left axis was stretching to ~40 kW at sunrise. That was not a 40 kW array — Grott reports each string in watts, and readings under 50 W (typical at dawn) were stored as if they were already kW. String 2’s “today” kWh was inflated the same way. String power is now converted like total PV, old lots are corrected when loaded, and the scale follows real kilowatts.

---

## 2026-09-16

- Roof Layout: **Use clearest image** scans the satellite/aerial sources at your house (Google, Esri live mosaic, dated Esri Wayback snapshots, Sentinel-2 years) and switches the map to the sharpest one — so panel edges are easier to trace. It remembers that choice.
- PV String Charge: each string card now shows **now** (live kW from that string) and **today since 00:00** (kWh generated, plus estimated kWh into the battery). The big number is no longer “estimated charge”, which read 0.00 whenever the battery was discharging even though the strings were still producing.
- PV String Charge: the cards were right (String 1 higher) but the stacked chart put String 2 on top so it looked reversed. Series are now overlaid from zero with 50% fills and solid 1 px lines. The last 6 hours are stored in a new `pv_string_charge` table, with a cumulative kWh line and the solar forecast on the same chart.
- Grott “feed lost” tray toasts: MQTT was never dropping. The Shine stick reconnects (often hourly) and Grott has nothing live to publish for about 11 minutes. The two notifications (162s then 462s) were one gap on the 5-minute repeat. Alarm text now says that; Connectivity history records stale/recover. Historical Grott buffer dumps on the same topic are ignored so midnight numbers cannot overwrite live cards.

---

## 2026-09-15

- Roof Layout satellite map: hint, imagery-date, and attribution boxes share one baseline 10 px up from the bottom.
- Roof Layout faces table: new String column for which inverter MPPT / DC string that face feeds (editable, saved with the layout).
- Added **MOTIFS.md** as the standing UI design brief: muted green primary buttons, electric-blue spin/fields, and alignment rules (Setup grids, Save under field / Test to the right, Octopus MPAN stacks). Wired into `AGENTS.md` and the Cursor agent rules.
- Octopus Live: Import MPAN sits on its own row under Account, left-aligned with Export MPAN (same for historic Import/Export). Fields no longer sit mid-row past Granularity.
- Growatt Physical “System status” now explains the raw code in plain English (e.g. 5 = PV charging the battery on SPH/MIX hybrids); hover for the full legend. Help text updated.
- Connectivity State menu on Tasmota devices: “Go to Tasmota Tab” jumps straight to the Tasmota Devices page.
- Connectivity State right-click is context-aware: Show Alarms; Test Connection and Show Downtime for Octopus, Forecast.solar, PVOutput, Wonderwatt, and Databases; Databases no longer offers Disable.
- Connectivity diagram now gives a full degradation picture: a DEGRADED banner lists what failed (Grott stale/disconnected, alarms, amber API patches), cards say who is carrying live (e.g. cloud fallback), links tint amber/red on the broken path, and click-through adds “What’s happening right now”.
- Softened Connectivity alarm visuals: warn/alarm links are a steady red/amber tint (no marching dash that looked like flashing). The ALARM badge only appears for live AlarmMonitor hits.
- Connectivity diagram now surfaces live alarms (low SOC, sun wasted, Grott lost, …) and connectivity warn/bad on the matching boxes and links (badge, border tint, link colour). Click a box for the full alarm text.
- Connectivity diagram: reverse lines between the inverter and Cloud / GROTT / Modbus are now on parallel ports (they used to share endpoints and vanish). Grott→EMQX has its own clear emerald flow lane above the amber return.
- Debugged intermittent Grott loss: auto-refresh was fully reconnecting MQTT whenever telemetry looked stale. Now we keep the session and only soft re-subscribe; full reconnect if the socket is down. Disconnect/reconnect counts and history appear on Connectivity.
- Connectivity highlight now matches **exact link edges** for the selected row (no more lighting every line into the dashboard).
- Modbus inverter writes are now **opt-in**: Setup checkbox “Allow inverter writes via Modbus”, or right-click **Inverter write (this app)** → Enable. Default remains off (safety). Connectivity row and diagram amber control reflect the flag.
- Connectivity Status: right-click a **State** cell for Disable/Enable (mutes the row), Highlight on diagram (blinks matching links at double thickness), and Show history (new `connectivity_events` table plus live alarm buffer).
- Connectivity diagram: added a **direct Modbus → Dashboard** data lane (in addition to Modbus → EMQX); left-edge ports re-spaced to six equal slots.
- Connectivity diagram: uncrossed Growatt API ↔ Dashboard and EMQX ↔ Dashboard by nesting parallel lanes (upper↔upper, lower↔lower).
- Connectivity diagram: left-edge connectors on the Energy Dashboard are equally spaced, inset 12 px from the top and bottom of the box.
- Wonderwatt Connectivity dialog: fix HTML formatting; paste/save/test the Advanced share link there (synced with Setup / Pot. Issues).
- Connectivity diagram: AI Controller and Databases are each **two-way** with the Energy Dashboard (parallel lanes up and down).
- Bugfix: PVOutput upload logging used `_log.info("…")` with one argument; the console logger needs a source tag and a message. That TypeError in the upload thread was crashing after a good upload. Same pattern cleaned up in a few other places.
- Connectivity diagram: Modbus now joins EMQX on the **left** of the broker box (same side as GROTT and Tasmota), not the bottom.
- Connectivity diagram: AI Controller and Databases sit half-width on the same top row with a link between them; Energy Dashboard is 50 px wider.
- Setup & Info: Save buttons under PVOutput, Wonderwatt, and auto-refresh left-align with the spin/field above; Test buttons sit to the right of Save.
- Connectivity diagram: Octopus, PV forecast, PVOutput, and Wonderwatt moved to an even horizontal row along the bottom.
- Connectivity diagram: EMQX moved up, centred between GROTT and Tasmota.
- Connectivity diagram: Growatt Inverter is **50% taller** and centred on the four boxes to its right (API / GROTT / Tasmota / Modbus); battery packs move down with it and show the **full serial number** (wider cards, no ellipsis trim).
- Connectivity diagram: **Tasmota ↔ EMQX is two-way** — devices publish tele/stat and accept cmnd on the same broker (drawn as two parallel green lanes). Modbus stays one-way into EMQX.
- Added **community outputs**: **PVOutput.org** (we push live generation via Add Status when you enable it in Setup) and **Wonderwatt.com** on the Connectivity diagram. Wonderwatt has no public upload API — it already pulls your plant from Growatt’s cloud; we keep the Advanced share link for forecast compare on Pot. Issues / Setup.
- Connectivity diagram redesigned so **no data flow line crosses another**. Trick: the middle column stacks Growatt API, GROTT, Tasmota, Modbus top-to-bottom in the same order their lines enter EMQX (upper-left, mid-left, bottom) and the dashboard — every route nests inside the one above it. The cloud lane runs over EMQX, Octopus / PV forecast run under Modbus, and the dashboard's Modbus write command threads the free channel between the Octopus lane and the Modbus→EMQX feed. Verified with an offscreen render.
- Connectivity diagram: Modbus now feeds **into EMQX** (one-way — the broker never drives Modbus registers) and the Modbus box sits directly under EMQX so that feed is a clean vertical line. All routes re-anchored so no line passes under a box (Tasmota's line used to clip the Modbus box, and the cloud line grazed EMQX).
- Connectivity diagram corrected again: only **Growatt API**, **GROTT**, and **Modbus** as connection methods — dropped the WiFi Direct and LAN Direct boxes entirely (stick web UI remains Setup diagnostics only).
- Added **bug_tracker.md**: standing timestamped log of every bug (symptom, cause, resolution). Seeded with today’s fixes (Connectivity diagram, GPU crash, Tasmota pin/syntax, Roof imagery chip, tight_layout). `AGENTS.md` and the always-on Cursor rule now require agents to open an entry when a bug is found and update it when fixed.
- Connectivity diagram fixed in the app (not only the docs): Wi‑Fi Direct and Modbus no longer feed into Growatt API / Grott — those are separate peers from the inverter.
- Startup crash fix: WebEngine / GPU path now forced to software GL by default (avoids “GPUInfo not initialized” segfault). Use `POWERMODEL_WEBENGINE_GPU=1` only if you want hardware GPU back.
- Architecture corrected: Growatt **cloud API**, **Grott**, **Modbus**, and the **stick web UI** are independent peers — Wi‑Fi Direct does not feed the API, and LAN/Modbus does not feed Grott.
- Architecture doc updated so **Modbus TCP/RTU** is a first-class path alongside Grott and the Growatt cloud API.
- Radio buttons on every tab now have a white 1 px outline so Import/Export and other switches are easier to see on the dark background.
- Tasmota Power History: “Pin chart 2 max” still locks the scale, but you can type the watts yourself (not fixed at 500).
- Status bar now shows this app’s CPU and RAM use in the middle (how busy one core is, and how much memory the dashboard is holding right now), updated once a second.
- Roof Layout satellite view: moved the “Imagery: Esri Wayback…” chip to the bottom centre so it no longer covers the legal map credit in the corner.
- Added root **AGENTS.md** so every AI session starts from the same brief: solar-aware, plain English, no fudging live meter/battery numbers.
- Wired an always-on Cursor rule so agents must re-read that brief (not rely on chat memory).
- Added companion docs as the **basic instructions for the development environment**: **architecture.md** (how the app is built and why), **worklog.md** (this diary), **skills.md** (expected expert skills) — all referred to from `AGENTS.md`.
- Octopus Live cumulative chart: end-of-day Imp / PV / Cons labels sit **under** the lines; today’s running tallies stay on the right.
- Tasmota charts: stopped using matplotlib `tight_layout` (it was spamming warnings on short panes) and used fixed margins instead.
- Earlier the same calendar period (see About changelog): Modbus pack serials, Setup save/load battery-solar settings, Octopus Live midnight reset and label stacking, Battery Analysis ΔSOC slope, Pot. Issues chart titles/dates, and assorted connectivity hardening — details live in `energy_dashboard/content/about.py` by version.
