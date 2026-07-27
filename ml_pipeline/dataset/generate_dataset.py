"""
Synthetic Industrial IoT Telemetry Dataset Generator
Generates realistic sensor telemetry streams for Predictive Maintenance modeling.
"""

import os
import numpy as np
import pandas as pd

def generate_iiot_dataset(num_samples: int = 5000, random_state: int = 42) -> pd.DataFrame:
    np.random.seed(random_state)
    
    # 90% normal operational data, 10% failure instances
    n_normal = int(num_samples * 0.90)
    n_failure = num_samples - n_normal

    # Normal Operation Features
    normal_temp = np.random.normal(70.0, 5.0, n_normal)
    normal_press = np.random.normal(4.2, 0.4, n_normal)
    normal_vib = np.random.normal(1.2, 0.3, n_normal)
    normal_rpm = np.random.normal(2500, 150, n_normal)
    normal_torque = np.random.normal(150, 15, n_normal)
    normal_curr = np.random.normal(45.0, 4.0, n_normal)
    normal_volt = np.random.normal(400.0, 10.0, n_normal)
    normal_humid = np.random.normal(45.0, 5.0, n_normal)
    normal_oil = np.random.normal(85.0, 5.0, n_normal)
    normal_power = np.random.normal(20.0, 2.5, n_normal)
    normal_target = np.zeros(n_normal, dtype=int)

    # Failure Instances Features (Spikes, Overheating, Degradation)
    fail_temp = np.random.normal(110.0, 12.0, n_failure)
    fail_press = np.random.normal(8.5, 1.5, n_failure)
    fail_vib = np.random.normal(6.5, 1.2, n_failure)
    fail_rpm = np.random.normal(3400, 300, n_failure)
    fail_torque = np.random.normal(320, 35, n_failure)
    fail_curr = np.random.normal(85.0, 10.0, n_failure)
    fail_volt = np.random.normal(340.0, 20.0, n_failure)
    fail_humid = np.random.normal(62.0, 8.0, n_failure)
    fail_oil = np.random.normal(35.0, 10.0, n_failure)
    fail_power = np.random.normal(42.0, 6.0, n_failure)
    fail_target = np.ones(n_failure, dtype=int)

    # Combine Normal and Failure streams
    temperature = np.concatenate([normal_temp, fail_temp])
    pressure = np.concatenate([normal_press, fail_press])
    vibration = np.concatenate([normal_vib, fail_vib])
    rotational_speed = np.concatenate([normal_rpm, fail_rpm])
    torque = np.concatenate([normal_torque, fail_torque])
    current = np.concatenate([normal_curr, fail_curr])
    voltage = np.concatenate([normal_volt, fail_volt])
    humidity = np.concatenate([normal_humid, fail_humid])
    oil_level = np.concatenate([normal_oil, fail_oil])
    power_consumption = np.concatenate([normal_power, fail_power])
    machine_failure = np.concatenate([normal_target, fail_target])

    # Build DataFrame
    df = pd.DataFrame({
        'Temperature': temperature,
        'Pressure': pressure,
        'Vibration': vibration,
        'Rotational Speed': rotational_speed,
        'Torque': torque,
        'Current': current,
        'Voltage': voltage,
        'Humidity': humidity,
        'Oil Level': oil_level,
        'Power Consumption': power_consumption,
        'Machine Failure': machine_failure
    })

    # Shuffle dataset rows
    df = df.sample(frac=1.0, random_state=random_state).reset_index(drop=True)

    # Introduce subtle random missing values & duplicates to test data cleaning
    mask_missing = np.random.rand(*df[['Temperature', 'Pressure', 'Vibration']].shape) < 0.01
    df[['Temperature', 'Pressure', 'Vibration']] = df[['Temperature', 'Pressure', 'Vibration']].mask(mask_missing)

    return df

if __name__ == '__main__':
    dataset_dir = os.path.dirname(__file__)
    output_path = os.path.join(dataset_dir, 'iiot_telemetry_dataset.csv')
    df = generate_iiot_dataset()
    df.to_csv(output_path, index=False)
    print(f"Generated synthetic IIoT dataset with {len(df)} records at {output_path}")
