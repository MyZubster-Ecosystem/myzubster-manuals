# Robot thermal management

## Scope

This manual describes a safe, repeatable way to monitor actuator temperatures,
apply warning and shutdown policies, and expose thermal state to a dashboard.
It covers NTC thermistors and DS18B20 digital sensors connected to an ESP32.

Target components:

- ESP32 firmware that samples motor temperature sensors;
- a backend endpoint that accepts thermal telemetry;
- a dashboard that shows current and historical temperatures;
- motor-control code that can reduce power or stop motion safely.

The values below are examples, not universal hardware limits. Confirm the motor,
driver, gearbox, sensor, wiring and enclosure ratings before using them on a
physical robot.

## Sensor roles

| Sensor | Best use | Strength | Limitation |
| --- | --- | --- | --- |
| 10 kOhm NTC thermistor | Fast surface measurement near a motor or driver | Small, inexpensive and responsive | Requires calibration and an ADC divider |
| DS18B20 | Digital reference or enclosure temperature | Calibrated digital output and multiple sensors on one bus | Slower response and requires a pull-up resistor |

Use one sensor per actuator when each motor can heat independently. Place the
sensor on a stable, electrically insulated surface close to the expected hot
spot. Do not place a sensor where it can enter moving parts.

## Prerequisites

- ESP32 development board with a known 3.3 V ADC range;
- one or more 10 kOhm NTC thermistors and 10 kOhm reference resistors, or
  waterproof DS18B20 sensors and a 4.7 kOhm pull-up resistor;
- a multimeter and a trusted reference thermometer;
- insulated wire, strain relief and temperature-rated adhesive;
- firmware support for ADC or OneWire temperature readings;
- a non-production backend and dashboard for the first integration test;
- an accessible hardware emergency stop for physical testing.

Disconnect motor power before changing sensor wiring. Never depend on software
thermal protection as the only emergency-stop mechanism.

## Wiring

### NTC voltage divider

For each thermistor:

1. Connect the 10 kOhm reference resistor from 3.3 V to the ADC input.
2. Connect the NTC thermistor from the ADC input to ground.
3. Connect all grounds to the ESP32 ground.
4. Keep the ADC lead short and away from motor power wiring.
5. Record the ADC pin and actuator name in the firmware configuration.

With this orientation, calculate resistance from the measured voltage:

```text
R_ntc = R_reference * V_adc / (V_supply - V_adc)
```

Reject readings at or near 0 V or the supply voltage; they usually indicate a
short circuit, open circuit or incorrect configuration.

### DS18B20 bus

1. Connect `VDD` to 3.3 V and `GND` to ground.
2. Connect `DQ` to the configured ESP32 GPIO.
3. Add a 4.7 kOhm pull-up resistor between `DQ` and 3.3 V.
4. Record each sensor ROM address and its actuator name.
5. Verify that missing or disconnected sensors are reported as faults, not as
   plausible temperatures.

Avoid parasite-power mode for a robot installation unless it has been tested
under the actual cable length and electrical-noise conditions.

## Firmware sampling

Sample each sensor at a fixed interval, validate it, then publish both the value
and its status. A practical starting interval is one second.

Each telemetry record should include:

```json
{
  "actuatorId": "left-shoulder",
  "sensorId": "ntc-adc-34",
  "temperatureC": 42.6,
  "status": "NORMAL",
  "sampledAt": "2026-08-31T12:00:00Z"
}
```

Use UTC timestamps. Do not substitute zero for a failed reading. Publish a
sensor-fault status and move the actuator to the configured safe state.

For an NTC, convert resistance to temperature with the beta equation using the
values from the sensor datasheet:

```text
1 / T_kelvin = 1 / T0_kelvin + ln(R_ntc / R0) / beta
T_celsius = T_kelvin - 273.15
```

Apply a short median or moving-average filter to reduce ADC noise, but retain
the raw value for diagnostics. A filter must not delay a critical shutdown.

## Thresholds and control policy

Store thresholds in configuration rather than hard-coding them. The following
values are only a commissioning example:

| State | Example condition | Required action |
| --- | --- | --- |
| `NORMAL` | below 50 °C | Normal operation |
| `WARNING` | 50 °C or above | Alert and reduce the configured power limit |
| `CRITICAL` | 70 °C or above | Stop the affected actuator and raise a critical alert |
| `SENSOR_FAULT` | invalid, stale or missing reading | Enter the configured safe state |

Add hysteresis so that a temperature hovering around a boundary does not switch
states repeatedly. For example, leave `WARNING` only after the temperature has
remained below 45 °C for 30 seconds. Require an operator acknowledgement before
recovering from `CRITICAL` or `SENSOR_FAULT`.

Control actions should be idempotent. Repeated critical samples must not create
multiple stop sequences or alert storms.

## Backend and dashboard

Send validated records to the non-production thermal endpoint, for example
`POST /api/thermal`. The backend should reject malformed payloads, keep the
latest sample per actuator and retain enough history for diagnosis.

The dashboard should show:

- current temperature and state for every actuator;
- a line chart with a clearly labelled time range;
- warning, critical, stale-data and sensor-fault states;
- the time of the latest valid sample;
- the active power limit and whether an emergency stop is engaged.

Do not rely on color alone. Pair colors with state text or icons, and show stale
data distinctly from a safe temperature.

## Verification

Complete simulation before powering motors:

1. Inject normal, warning, critical, stale and invalid readings.
2. Confirm that the backend stores the correct value, state and timestamp.
3. Confirm that the dashboard displays each state without treating stale data as
   normal.
4. Confirm that warning reduces only the configured power limit.
5. Confirm that critical and sensor-fault inputs stop the affected actuator.
6. Confirm that repeated samples do not duplicate actions or alerts.
7. Confirm that recovery requires the configured cooldown and acknowledgement.

For a controlled hardware test:

1. Keep the robot lifted or otherwise unable to move unexpectedly.
2. Compare each sensor at room temperature with the reference thermometer.
3. Warm the sensor gradually with a controlled heat source; do not use an open
   flame or exceed component ratings.
4. Verify warning and critical transitions at temporary test thresholds below
   the hardware limits.
5. Use the physical emergency stop once during commissioning.
6. Restore production thresholds only after recording the test results.

Record firmware revision, threshold configuration, sensor IDs, test date and
observed transition temperatures. A simulation pass is not evidence that the
physical installation has passed commissioning.

## Calibration and maintenance

At installation and on a regular maintenance schedule:

- compare sensors with a trusted reference at two or more temperatures;
- store calibration offsets by sensor ID;
- inspect adhesion, insulation, strain relief and cable damage;
- test open-circuit and disconnected-sensor handling;
- review temperature trends for drift or increasing actuator load;
- repeat commissioning after replacing a sensor, motor, driver or controller.

## Rollback and recovery

If telemetry or control behavior is unreliable:

1. Stop motion with the physical emergency stop.
2. Disable the new thermal-control configuration without disabling the physical
   safety system.
3. Restore the last known-good firmware and threshold configuration.
4. Keep the robot out of service until sensor wiring and readings are verified.
5. Re-run simulation and controlled hardware verification before release.

Never bypass a critical state merely to resume operation. Preserve fault logs
and test evidence without recording credentials, personal data or secrets.
