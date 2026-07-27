-- ==============================================================================
-- Industrial IoT Predictive Maintenance System
-- Production-Ready PostgreSQL Database Initialization Script
-- Target Database: iiot_predictive_maintenance
-- PostgreSQL Version: 15+
-- ==============================================================================

-- Enable required extension for UUID generation
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ==============================================================================
-- AUTOMATIC TIMESTAMP TRIGGER FUNCTION
-- ==============================================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- ==============================================================================
-- 1. USERS TABLE
-- ==============================================================================
CREATE TABLE IF NOT EXISTS users (
    user_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(30) NOT NULL DEFAULT 'OPERATOR',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_user_email_format CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    CONSTRAINT chk_user_role CHECK (role IN ('ADMIN', 'ENGINEER', 'OPERATOR', 'VIEWER'))
);

CREATE TRIGGER trigger_update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ==============================================================================
-- 2. DEVICES TABLE
-- ==============================================================================
CREATE TABLE IF NOT EXISTS devices (
    device_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_name VARCHAR(100) NOT NULL,
    device_type VARCHAR(50) NOT NULL,
    location VARCHAR(150) NOT NULL,
    installation_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_device_status CHECK (status IN ('ACTIVE', 'WARNING', 'CRITICAL', 'MAINTENANCE', 'INACTIVE')),
    CONSTRAINT chk_installation_date CHECK (installation_date <= CURRENT_DATE)
);

CREATE TRIGGER trigger_update_devices_updated_at
    BEFORE UPDATE ON devices
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ==============================================================================
-- 3. TELEMETRY TABLE (High-Frequency Sensor Streams)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS telemetry (
    telemetry_id BIGSERIAL PRIMARY KEY,
    device_id UUID NOT NULL REFERENCES devices(device_id) ON DELETE CASCADE,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    temperature NUMERIC(6, 2) NOT NULL,      -- Celsius (°C)
    pressure NUMERIC(6, 2) NOT NULL,         -- Bar / PSI
    vibration NUMERIC(6, 3) NOT NULL,        -- mm/s RMS
    rotational_speed NUMERIC(8, 2) NOT NULL, -- RPM
    torque NUMERIC(6, 2) NOT NULL,           -- Newton meters (Nm)
    current NUMERIC(6, 2) NOT NULL,          -- Amperes (A)
    voltage NUMERIC(6, 2) NOT NULL,          -- Volts (V)
    humidity NUMERIC(5, 2) NOT NULL,         -- % Relative Humidity
    oil_level NUMERIC(5, 2) NOT NULL,        -- % Level
    power_consumption NUMERIC(8, 2) NOT NULL,-- kW
    machine_failure BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_telemetry_temperature CHECK (temperature BETWEEN -50.0 AND 500.0),
    CONSTRAINT chk_telemetry_pressure CHECK (pressure >= 0.0),
    CONSTRAINT chk_telemetry_vibration CHECK (vibration >= 0.0),
    CONSTRAINT chk_telemetry_rpm CHECK (rotational_speed >= 0.0),
    CONSTRAINT chk_telemetry_torque CHECK (torque >= 0.0),
    CONSTRAINT chk_telemetry_current CHECK (current >= 0.0),
    CONSTRAINT chk_telemetry_voltage CHECK (voltage >= 0.0),
    CONSTRAINT chk_telemetry_humidity CHECK (humidity BETWEEN 0.0 AND 100.0),
    CONSTRAINT chk_telemetry_oil_level CHECK (oil_level BETWEEN 0.0 AND 100.0),
    CONSTRAINT chk_telemetry_power CHECK (power_consumption >= 0.0)
);

-- ==============================================================================
-- 4. PREDICTIONS TABLE (ML Model Inference Outputs)
-- ==============================================================================
CREATE TABLE IF NOT EXISTS predictions (
    prediction_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id UUID NOT NULL REFERENCES devices(device_id) ON DELETE CASCADE,
    prediction VARCHAR(50) NOT NULL,             -- e.g., 'NO_FAILURE', 'BEARING_WEAR', 'OVERHEATING', 'IMBALANCE'
    confidence_score NUMERIC(5, 4) NOT NULL,     -- 0.0000 to 1.0000 scale
    risk_level VARCHAR(20) NOT NULL,
    recommended_action TEXT NOT NULL,
    prediction_time TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_confidence_score CHECK (confidence_score BETWEEN 0.0000 AND 1.0000),
    CONSTRAINT chk_risk_level CHECK (risk_level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL'))
);

CREATE TRIGGER trigger_update_predictions_updated_at
    BEFORE UPDATE ON predictions
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ==============================================================================
-- 5. MAINTENANCE_RECORDS TABLE
-- ==============================================================================
CREATE TABLE IF NOT EXISTS maintenance_records (
    maintenance_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id UUID NOT NULL REFERENCES devices(device_id) ON DELETE CASCADE,
    maintenance_type VARCHAR(50) NOT NULL,
    engineer_name VARCHAR(100) NOT NULL,
    maintenance_date TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    remarks TEXT,
    next_due_date DATE NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_maintenance_type CHECK (maintenance_type IN ('PREVENTIVE', 'CORRECTIVE', 'PREDICTIVE', 'INSPECTION')),
    CONSTRAINT chk_next_due_date CHECK (next_due_date >= maintenance_date::date)
);

CREATE TRIGGER trigger_update_maintenance_records_updated_at
    BEFORE UPDATE ON maintenance_records
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ==============================================================================
-- 6. ALERTS TABLE
-- ==============================================================================
CREATE TABLE IF NOT EXISTS alerts (
    alert_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id UUID NOT NULL REFERENCES devices(device_id) ON DELETE CASCADE,
    alert_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    message TEXT NOT NULL,
    acknowledged BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_alert_severity CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    CONSTRAINT chk_alert_type CHECK (alert_type IN ('TEMPERATURE_SPIKE', 'VIBRATION_ANOMALY', 'PRESSURE_DROP', 'RUL_WARNING', 'SYSTEM_FAULT'))
);

CREATE TRIGGER trigger_update_alerts_updated_at
    BEFORE UPDATE ON alerts
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ==============================================================================
-- INDEXES FOR HIGH-FREQUENCY SENSOR QUERIES AND ANALYTICS
-- ==============================================================================

-- Devices Indexes
CREATE INDEX idx_devices_status ON devices(status);
CREATE INDEX idx_devices_type ON devices(device_type);

-- Telemetry Indexes (Optimized for time-series range queries & machine failure lookups)
CREATE INDEX idx_telemetry_device_timestamp ON telemetry(device_id, timestamp DESC);
CREATE INDEX idx_telemetry_timestamp ON telemetry(timestamp DESC);
CREATE INDEX idx_telemetry_failures ON telemetry(device_id, machine_failure) WHERE machine_failure = TRUE;

-- Predictions Indexes
CREATE INDEX idx_predictions_device_time ON predictions(device_id, prediction_time DESC);
CREATE INDEX idx_predictions_risk ON predictions(risk_level);

-- Maintenance Indexes
CREATE INDEX idx_maintenance_device_date ON maintenance_records(device_id, maintenance_date DESC);
CREATE INDEX idx_maintenance_next_due ON maintenance_records(next_due_date);

-- Alerts Indexes
CREATE INDEX idx_alerts_device_ack ON alerts(device_id, acknowledged, severity);
CREATE INDEX idx_alerts_unacknowledged ON alerts(acknowledged) WHERE acknowledged = FALSE;

-- Users Indexes
CREATE UNIQUE INDEX idx_users_email ON users(email);

-- ==============================================================================
-- TABLE & COLUMN DOCUMENTATION (COMMENTS)
-- ==============================================================================

COMMENT ON TABLE users IS 'Stores plant authentication credentials and operational roles.';
COMMENT ON COLUMN users.role IS 'User access level: ADMIN, ENGINEER, OPERATOR, VIEWER.';

COMMENT ON TABLE devices IS 'Tracks physical industrial equipment and operational statuses.';
COMMENT ON COLUMN devices.status IS 'Current operational state: ACTIVE, WARNING, CRITICAL, MAINTENANCE, INACTIVE.';

COMMENT ON TABLE telemetry IS 'Stores high-frequency sensor streams (temperature, vibration, RPM, etc.).';
COMMENT ON COLUMN telemetry.vibration IS 'Vibration magnitude in mm/s RMS.';
COMMENT ON COLUMN telemetry.machine_failure IS 'Ground truth label indicating if equipment experienced breakdown.';

COMMENT ON TABLE predictions IS 'Stores machine learning inference results (RUL and failure mode probabilities).';
COMMENT ON COLUMN predictions.confidence_score IS 'ML Model probability confidence score between 0.0000 and 1.0000.';

COMMENT ON TABLE maintenance_records IS 'Logs completed work orders and schedules upcoming preventive maintenance.';
COMMENT ON COLUMN maintenance_records.maintenance_type IS 'Category of work: PREVENTIVE, CORRECTIVE, PREDICTIVE, INSPECTION.';

COMMENT ON TABLE alerts IS 'Real-time alert notifications generated by anomaly detectors or ML models.';
COMMENT ON COLUMN alerts.acknowledged IS 'Flag indicating whether a field engineer has acknowledged the alert.';

-- ==============================================================================
-- SAMPLE SEED DATA
-- ==============================================================================

-- 1. Insert Users (Password hashes are placeholders for bcrypt hashes)
INSERT INTO users (user_id, full_name, email, password_hash, role) VALUES
    ('a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11', 'Admin Supervisor', 'admin@factory.com', '$2b$12$eImiTXuWVxfM37uY4JANjO5E/o./N2fG8F3N.1aK.W7SgN2W.2.2S', 'ADMIN'),
    ('b0eebc99-9c0b-4ef8-bb6d-6bb9bd380a22', 'Sarah Jenkins', 's.jenkins@factory.com', '$2b$12$eImiTXuWVxfM37uY4JANjO5E/o./N2fG8F3N.1aK.W7SgN2W.2.2S', 'ENGINEER'),
    ('c0eebc99-9c0b-4ef8-bb6d-6bb9bd380a33', 'Marcus Vance', 'm.vance@factory.com', '$2b$12$eImiTXuWVxfM37uY4JANjO5E/o./N2fG8F3N.1aK.W7SgN2W.2.2S', 'OPERATOR')
ON CONFLICT (email) DO NOTHING;

-- 2. Insert Devices
INSERT INTO devices (device_id, device_name, device_type, location, installation_date, status) VALUES
    ('11111111-1111-1111-1111-111111111111', 'High-Pressure Steam Turbine A', 'TURBINE', 'Plant 1 - Sector A', '2022-03-15', 'ACTIVE'),
    ('22222222-2222-2222-2222-222222222222', 'Centrifugal Cooling Pump B', 'PUMP', 'Plant 1 - Cooling Station', '2021-08-20', 'WARNING'),
    ('33333333-3333-3333-3333-333333333333', 'Industrial Rotary Compressor C', 'COMPRESSOR', 'Plant 2 - Compressor House', '2020-01-10', 'CRITICAL'),
    ('44444444-4444-4444-4444-444444444444', 'Heavy-Duty Belt Conveyor D', 'CONVEYOR', 'Plant 2 - Assembly Line', '2023-05-12', 'ACTIVE'),
    ('55555555-5555-5555-5555-555555555555', '5-Axis CNC Milling Machine E', 'CNC_MACHINE', 'Plant 3 - Precision Workshop', '2022-11-01', 'MAINTENANCE')
ON CONFLICT (device_id) DO NOTHING;

-- 3. Insert Telemetry Streams
INSERT INTO telemetry (device_id, timestamp, temperature, pressure, vibration, rotational_speed, torque, current, voltage, humidity, oil_level, power_consumption, machine_failure) VALUES
    ('11111111-1111-1111-1111-111111111111', NOW() - INTERVAL '15 minutes', 78.50, 4.20, 1.150, 3000.00, 150.25, 45.10, 400.00, 45.00, 92.50, 18.04, FALSE),
    ('11111111-1111-1111-1111-111111111111', NOW() - INTERVAL '10 minutes', 79.10, 4.22, 1.180, 3005.00, 151.00, 45.30, 400.20, 45.20, 92.40, 18.13, FALSE),
    ('11111111-1111-1111-1111-111111111111', NOW() - INTERVAL '5 minutes',  78.80, 4.19, 1.140, 2998.00, 149.80, 44.90, 399.80, 44.90, 92.30, 17.95, FALSE),
    
    ('22222222-2222-2222-2222-222222222222', NOW() - INTERVAL '15 minutes', 92.30, 5.80, 3.420, 1750.00, 210.50, 62.40, 410.00, 50.00, 68.00, 25.58, FALSE),
    ('22222222-2222-2222-2222-222222222222', NOW() - INTERVAL '5 minutes',  96.70, 6.10, 4.150, 1742.00, 218.00, 65.80, 408.50, 51.20, 65.50, 26.88, FALSE),
    
    ('33333333-3333-3333-3333-333333333333', NOW() - INTERVAL '10 minutes', 118.40, 8.90, 6.850, 3520.00, 310.00, 88.50, 395.00, 58.00, 42.00, 34.96, TRUE),
    ('33333333-3333-3333-3333-333333333333', NOW() - INTERVAL '2 minutes',  124.10, 9.40, 7.920, 3480.00, 325.40, 93.20, 392.10, 60.10, 38.00, 36.54, TRUE);

-- 4. Insert ML Predictions
INSERT INTO predictions (prediction_id, device_id, prediction, confidence_score, risk_level, recommended_action, prediction_time) VALUES
    ('a1111111-1111-1111-1111-111111111111', '11111111-1111-1111-1111-111111111111', 'NO_FAILURE', 0.9850, 'LOW', 'System operating normally. Continue standard routine inspection schedule.', NOW() - INTERVAL '1 hour'),
    ('b2222222-2222-2222-2222-222222222222', '22222222-2222-2222-2222-222222222222', 'BEARING_WEAR', 0.8420, 'HIGH', 'Schedule bearing lubrication and alignment check within 48 hours.', NOW() - INTERVAL '30 minutes'),
    ('c3333333-3333-3333-3333-333333333333', '33333333-3333-3333-3333-333333333333', 'OVERHEATING_BREAKDOWN', 0.9410, 'CRITICAL', 'IMMEDIATE SHUTDOWN REQUIRED: High risk of motor seizure due to thermal overload.', NOW() - INTERVAL '10 minutes')
ON CONFLICT (prediction_id) DO NOTHING;

-- 5. Insert Maintenance Records
INSERT INTO maintenance_records (maintenance_id, device_id, maintenance_type, engineer_name, maintenance_date, remarks, next_due_date) VALUES
    ('m1111111-1111-1111-1111-111111111111', '11111111-1111-1111-1111-111111111111', 'PREVENTIVE', 'Sarah Jenkins', NOW() - INTERVAL '30 days', 'Replaced oil filters and calibrated vibration sensors.', CURRENT_DATE + INTERVAL '60 days'),
    ('m2222222-2222-2222-2222-222222222222', '33333333-3333-3333-3333-333333333333', 'PREDICTIVE', 'Sarah Jenkins', NOW() - INTERVAL '2 days', 'Investigated overheating alert. Work order dispatched for rotor alignment.', CURRENT_DATE + INTERVAL '7 days')
ON CONFLICT (maintenance_id) DO NOTHING;

-- 6. Insert Alerts
INSERT INTO alerts (alert_id, device_id, alert_type, severity, message, acknowledged) VALUES
    ('x1111111-1111-1111-1111-111111111111', '22222222-2222-2222-2222-222222222222', 'VIBRATION_ANOMALY', 'HIGH', 'Vibration level exceeded threshold (4.15 mm/s RMS vs limit 3.50 mm/s RMS).', FALSE),
    ('x2222222-2222-2222-2222-222222222222', '33333333-3333-3333-3333-333333333333', 'TEMPERATURE_SPIKE', 'CRITICAL', 'Critical temperature threshold breached: 124.10°C.', TRUE),
    ('x3333333-3333-3333-3333-333333333333', '33333333-3333-3333-3333-333333333333', 'RUL_WARNING', 'CRITICAL', 'ML Model predicted Remaining Useful Life under 10 operating hours.', FALSE)
ON CONFLICT (alert_id) DO NOTHING;
