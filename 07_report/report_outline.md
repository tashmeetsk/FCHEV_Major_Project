# Report plan and key details

This is the running checklist for the final report. Add to it whenever a step is finished.

## DTU format (from the DTU guidelines dated 18 April 2018)

- A4 paper. Margins: left 35 mm; top, bottom and right 25 mm.
- Times New Roman 12, 1.5 line spacing. Declaration, certificate, abstract and acknowledgement: double spacing.
- Order: cover, declaration, certificate, abstract, acknowledgement, contents, list of tables, list of figures, symbols and abbreviations, chapters, appendices, references.
- Abstract: two pages at most. Acknowledgement: one page at most.
- Roman page numbers for the front pages, then 1, 2, 3 from Chapter 1.
- Chapter heading centred, 50 mm from the top of the page.
- Table captions above, figure captions below, numbered by chapter (Table 2.1, Fig. 3.4). Equations numbered (2.1).
- References in IEEE style.
- Similarity 20% or less. Two copies plus a soft copy. Navy blue cover with silver-white print.
- The guidelines disagree with themselves on page number position (bottom centre in section 5, top right in 8.1) and table numbers (Roman in 6.11, 2.1 style in 8.3). We follow the mid-term report: bottom centre, and Table 2.1 style.
- Until the end, reference numbers match the source sheet. Renumber them in order of appearance in the final version.

## Chapters

| Chapter | Content | From step | Status |
|---|---|---|---|
| 1. Introduction | Background, problem statement, objectives, scope | 2 | Draft ready |
| 2. Literature review | What others have done, and the gap | 2 | To do |
| 3. Data and vehicle model | Sources, car values, drive cycle, power needed, check against the real test | 3 | Data collected |
| 4. Battery-only and fuel-cell-only cars | Models, and checks against real data | 4, 5 | Models done, chapter to write |
| 5. Where each falls short, and our hypothesis | Comparison of the two, then the hypothesis | 6, 7 | To do |
| 6. Hybrid and power management | Hybrid model, EMS methods, Simulink model | 8 | To do |
| 7. Results and comparison | All three cars on the same measures | 9 | To do |
| 8. Blender model | Power flow display | 10 | To do |
| 9. Conclusion and future scope | Findings, limits, future work | 11 | To do |

## Key details that must go in

### Chapter 3
- Three cars, one body. Only the power source changes, so the comparison is fair.
- Mirai values: 1,928 kg; A = 143.8 N, B = 1.990 N/(m/s), C = 0.4072 N/(m/s)^2 [1].
- Drive cycle: EPA city cycle (UDDS), 1,370 points, 11.99 km. The EPA file in mph matches our m/s file at every point.
- Results: peak 40.8 kW, average 4.4 kW, peak braking -32.2 kW, driving 1.68 kWh, braking 0.81 kWh (48%), 17 stops.
- Check: our 139.8 Wh/km at the wheels against about 142.8 Wh/km from the Argonne test, about 2% apart. The 142.8 is our calculation: 217.3 (Table A-1, p. 870) x 0.657 (Table 3, p. 867). It is not printed in the paper. Page numbers are from the journal version.
- Mirai test 61712010, second run (hot-start city cycle), from the raw data: 11.98 km, 78.1 g hydrogen, 217 Wh/km (same as Table 4 in [1]). Fuel cell peak 35.7 kW, battery peak 19.0 kW giving and 29.0 kW charging, fuel cell gives no power 53% of the time and switches on 55 times, battery charge 59.0% to 60.5%.
- The Mirai file also has a measured wheel force. It leaves out the tyre losses on the test rollers, so do not compare it with our wheel power.

- BMW i3 trip A05 (real car, 12.4 km, 22.8 min, chosen because it is closest to our city cycle): peak 88.5 kW out, 52.0 kW in, 2.18 kWh out, 0.68 kWh put back (31%), 121 Wh/km, charge 66.7% to 60.2%. The i3 is a different car, so use it to show how a battery behaves, not to compare energy with the Mirai body.
- The BMW page says 72 trips, but the zip has 70 trip files.

### Chapter 4: battery-only EV
- Drive efficiency from the Mirai test: 0.82 battery to wheels, 0.84 wheels to battery, 0.41 kW when stopped. The measured power includes the fuel cell's air compressor and pumps. Taking them out changes the efficiencies by about 0.01, so we left them in.
- City cycle, 60 kWh: 2.18 kWh out, 0.64 kWh recovered (29%), 1.55 kWh net, 129 Wh/km, peak 50.6 kW out and 26.4 kW in, city range 464 km.
- Check on 32 summer BMW i3 trips (562 km): 80.7 kWh from the model against 75.0 kWh measured (+8%). Typical error on one trip 13%, largest 38%. It reads low on some short trips and high on the longest ones. Accessories are a fixed 0.41 kW in the model, but real trips use cabin cooling and heating.
- To match the Mirai's city range on 5 kg of hydrogen (767 km), the EV needs about 111 kWh and 802 kg of battery, 16 h at 7 kW, or 106 min to 80% at 50 kW. A 350 kW charger would be much faster.
- Limits: city range from a warm test cycle, with no cabin heating or cooling and the full battery used. Real range is lower. The Bolt, a lighter car with the same 60 kWh, is rated at 238 miles (383 km) [10].

### Chapter 4: fuel-cell-only car
- Hydrogen curve fitted to Argonne's steady mapping tests (61712037, 61712049, 61712057), 168 blocks of 20 s: hydrogen kW = 0.146 + 1.513 P + 0.00984 P^2. The 0.146 kW is the idle flow of 4.39 g/h [1].
- Best efficiency 62.9% (Argonne 63.7%). 57.5% at 22.5 kW (Argonne 58% at 25% of maximum).
- Check on two drives not used for the fit: city x 2, 165.5 g against 161.1 g measured (+2.7%); WLTP, 194.3 g against 191.0 g (+1.7%). This checks the hydrogen curve, not the whole car.
- City cycle: 111.9 g hydrogen, 0.93 kg/100 km, 311 Wh/km, average efficiency 59%, peak 50.1 kW, braking loss 0.81 kWh at the wheels, range 536 km on 5 kg. Power rises by up to 11.4 kW and drops by up to 13.2 kW in one second.
- The real Mirai, which has a small battery, used 78.1 g on the same cycle.
- Assumptions: the fuel cell can follow every power change, stays on at stops, and runs warm. There is no steady data below about 4 kW, so the curve there rests on the idle flow.

### Chapter 5: failure analysis
- EV: 129 Wh/km, 0.64 kWh saved from braking, 62 min for 400 km at 50 kW.
- Fuel cell only: 311 Wh/km, nothing saved from braking, under 5 min to refill.
- Fuel cell wear in one trip: 0.000742% from 12.5 full load changes, 0.000223% from 637 s of idling (below 1 kW, our choice), 0.00196% from one start and stop. While driving, load changes are 77% of the wear. On one short trip, the start and stop is 67% of the total.
- How load changes are counted: add every rise in power and divide by 90 kW. Pei et al. tested full swings from idle to rated power, so counting partial swings in proportion is our assumption.
- We did not calculate battery wear. Say so.
- Hypothesis: see hypothesis.md.

### Chapter 6: hybrid with simple rules
- Battery: 1.6 kWh [1], 277 V, 0.44 ohm, 29 kW giving and 31 kW taking at most, all from the Mirai tests. Loss is current^2 x resistance. An earlier version used a flat 5% loss and gave 80.2 g (-28%). The current-based loss is stricter, so we use it.
- Charge kept between 40% and 80%, target 60% (our choice).
- Rules: the fuel cell follows a 60 s running average of the power needed, plus 0.25 kW for every 1% the charge is below 60%. The battery covers the rest. The fuel cell stays on.
- Settings were picked on five practice drives with one score: hydrogen % + 0.25 x load change %. The city cycle was not used.
- City result: 83.4 g hydrogen against 111.9 g (-25%), 232 Wh/km, range 719 km, full load changes 1.2 against 12.5 (-90%). Wear while driving 0.08 against 0.97 (0.001%). With one start and stop, 2.04 against 2.93 (-30%).
- The trip repeats until the battery ends with the charge it started with.
- The hybrid uses more energy per km than the EV (232 against 129 Wh/km), as we expected.
- The real Mirai used 78.1 g on this cycle. Use it only as a reality check.
- Not included: battery wear, and a change in car weight.

### Chapter 6: first AI version
- Neural network with 6 inputs, 8 hidden units and 65 weights. It changes the fuel cell power by up to 3 kW each second. Same safety rules as the simple controller.
- Trained by an evolution strategy (a type of reinforcement learning): 64 players, best 10 kept, 150 rounds, three random starts. About 2 minutes, no GPU.
- Practice score: 86.3 to 86.5 for the three AIs, 88.4 for the rules (lower is better).
- City exam: the AI chosen on practice used 82.6 g and 0.8 load changes; the rules used 83.4 g and 1.2. All three AIs gave similar results (82.5 to 82.7 g).
- Say it plainly: the hydrogen gain over the rules is about 1%. The clearer gain is smoother running. The exam is one drive cycle.
- The AI keeps the battery fuller (about 70%) than the rules (about 59%).

### Chapters 4 to 7
- Fuel cell: stack 114.6 kW, net system 90 kW, peak efficiency 63.7%, 58% at 25% power [1].
- State that equal weight is a simplification, then show the effect of a heavier EV battery.
- Write the hypothesis before running the hybrid.
- Report it honestly if the hybrid does not win on something.
- Wear measure, from Pei et al. [12], Equation (3): loss per hour = 0.0000593% x load cycles + 0.00196% x start-stops + 0.00126% x idle hours + 0.00147% x high-power hours. We checked it: their bus data gives 56.5% from load changes, 33.0% from start-stop, and about 989 h of life (they report about 1,000 h).
- Limits of that measure: it comes from a 2008 bus stack, and one load cycle means idle to rated power and back. Use it to compare our cars with each other, not to predict real life.
- Pei et al. also found that start-stop wear can be almost removed if the voltage is brought down quickly after stopping.

### Do not carry over from the mid-term report
- Values without a source: 60 kW, 5 kWh, 1.5 kW/s, 1,850 kg, Crr, area.
- "A fuel cell responds slowly." Argonne found a high dynamic response in the Mirai [1]. Use wear and lost braking energy instead.
- The old results (23%, 37%, 0.70 kg/100 km). They came from the old model.

## Title
- New title: "Hybrid Case Study of a Hydrogen-Battery Electric Vehicle using Artificial Intelligence in Blender Software". The team decided to remove "robotics" on 28 Dec 2026.
- Use exactly the same title on the cover, declaration and certificate.
- "Artificial Intelligence" is in the title, so the learning-based EMS must be done.

## To confirm with Dr. Alka Singh
- Her exact designation, for the certificate.
- Whether help from AI tools has to be declared.
