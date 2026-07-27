import React from 'react';
import Card from '../components/common/Card';
import WorkOrderTable from '../components/maintenance/WorkOrderTable';

const MaintenancePage = () => {
  return (
    <div className="space-y-6">
      <h2 className="text-xl font-bold text-slate-100">Maintenance & Work Orders</h2>
      <Card title="Automated Work Orders">
        <WorkOrderTable />
      </Card>
    </div>
  );
};

export default MaintenancePage;
