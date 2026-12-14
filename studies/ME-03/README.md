# ME-03 · Aero lag and platform motion

**Does a fitted dynamic aero lag predict platform attitude better than a static map?**

Fitting one **45 ms** lag lowered mean absolute maximum-axle response error from **0.227 to 0.048 mm**. Both methods selected the best of three setups in all 20 test conditions. The gain concerns amplitude prediction. The study found no setup-selection gain.

## What was measured

The rigid platform has 1300 kg mass, 1900 kg·m² pitch inertia and a 2.8 m wheelbase. Front and rear support stiffness and common damping vary across three candidates. Dynamic downforce softens each axle by an assumed speed-squared sensitivity. Front and rear forcing are 300 N and 220 N harmonic inputs separated by the wheelbase travel time.

The reference mixes 18 ms and 100 ms first-order responses with weights 0.65 and 0.35. A 0–100 ms grid fits one lag at 0.25, 0.5 and 0.75 Hz. Both candidate models are scored on five new frequencies and four speeds. Each result triple stores maximum axle amplitude in mm, heave amplitude in mm and pitch amplitude in mrad. The frequency-domain axle solution is checked against net vertical force and pitch moment and the static gain limit.

The reference is synthetic. No aerodynamic coefficients were measured. Forced response at individual frequencies cannot establish free-motion stability, aerodynamic stall, structural deflection or racing-rule applicability. A next test should include near-tied setups and a reference identified from separate forced-motion measurements.

## Scope and reproducibility

The [forced-motion sedan study](https://www.jstage.jst.go.jp/article/jfst/14/2/14_2019jfst0012/_article) motivates time-dependent loading. No wind-tunnel data were imported.
All values are explicit study assumptions or synthetic outputs. Held-out conditions were excluded from selection. They were visible to the author.

[Study protocol](protocol.json) · [Calculation](run.py) · [First result and case records](result.json)

Run `python3.12 -B run.py --verify` in this directory. The standard-library runner recomputes the cases and checks exact JSON bytes, including source, protocol and input hashes. The original runtime was CPython 3.12.14. A different math library can change the last digits. Preserve any discrepancy for investigation. The capture option uses exclusive creation to protect the initial record.
