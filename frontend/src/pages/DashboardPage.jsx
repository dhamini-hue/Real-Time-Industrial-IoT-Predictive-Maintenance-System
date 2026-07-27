import React from 'react';
import Card from '../components/common/Card';
import DeviceHealthCard from '../components/dashboard/DeviceHealthCard';
import TelemetryChart from '../components/dashboard/TelemetryChart';
import RULGauge from '../components/dashboard/RULGauge';
import AnomalyList from '../components/dashboard/AnomalyList';

const DashboardPage = () => {
  return (
    <div className="space-y-6">
      {/* Top Banner Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <p className="text-xs text-slate-400 font-medium uppercase">Active Assets</p>
          <p className="text-2xl font-bold text-slate-100 mt-1">24 Equipment</p>
          <span className="text-[11px] text-emerald-400 mt-1 block">91.6% Operational</span>
        </Card>
        <Card>
          <p className="text-xs text-slate-400 font-medium uppercase">Telemetry Stream</p>
          <p className="text-2xl font-bold text-cyan-400 mt-1">1,240 msg/s</p>
          <span className="text-[11px] text-slate-400 mt-1 block">Latency: 12ms</span>
        </Card>
        <Card>
          <p className="text-xs text-slate-400 font-medium uppercase">Predicted Risk</p>
          <p className="text-2xl font-bold text-amber-400 mt-1">2 Warnings</p>
          <span className="text-[11px] text-amber-400 mt-1 block">RUL &lt; 50 Hours</span>
        </Card>
        <Card>
          <p className="text-xs text-slate-400 font-medium uppercase">Open Work Orders</p>
          <p className="text-2xl font-bold text-rose-400 mt-1">1 Urgent</p>
          <span className="text-[11px] text-slate-400 mt-1 block">Assigned: Tech Sector-A</span>
        </Card>
      </div>

      {/* Main Charts & Analytics Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <Card title="Live Sensor Telemetry Streams">
            <TelemetryChart />
          </Card>

          <Card title="Equipment Health Overview">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <DeviceHealthCard deviceCode="DEV-TURBINE-001" name="Steam Turbine A" status="NORMAL" healthScore={98} />
              <DeviceHealthCard deviceCode="DEV-PUMP-002" name="Cooling Pump B" status="WARNING" healthScore={72} />
              <DeviceHealthCard deviceCode="DEV-COMP-003" name="Rotary Compressor C" status="CRITICAL" healthScore={34} />
            </div>
          </Card>
        </div>

        <div className="space-y-6">
          <Card title="ML Model RUL Estimation">
            <RULGauge hours={48} />
          </Card>

          <Card title="Recent Sensor Anomalies">
            <AnomalyList />
          </Card>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
