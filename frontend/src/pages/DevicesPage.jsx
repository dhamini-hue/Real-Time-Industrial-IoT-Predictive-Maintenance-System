import React from 'react';
import Card from '../components/common/Card';
import DeviceList from '../components/devices/DeviceList';

const DevicesPage = () => {
  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-slate-100">Equipment & Device Registry</h2>
      <Card title="Industrial Assets Overview">
        <DeviceList />
      </Card>
    </div>
  );
};

export default DevicesPage;
