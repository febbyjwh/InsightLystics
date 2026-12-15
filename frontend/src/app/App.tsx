import { RouterProvider } from 'react-router';
import { router } from './routes';
import { WorkflowProvider } from './workflow';
import { forecastIntegration } from './api';

export default function App() {
  return <WorkflowProvider integration={forecastIntegration}><RouterProvider router={router} /></WorkflowProvider>;
}
