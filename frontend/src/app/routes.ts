import { createBrowserRouter } from 'react-router';
import { Layout, NotFound } from './layout';
import { Dashboard, Market } from './market';
import { Forecast, Analysis, Recommendations } from './workflow';

export const router = createBrowserRouter([{
  path: '/', Component: Layout, children: [
    { index: true, Component: Dashboard },
    { path: 'forecast', Component: Forecast },
    { path: 'analisis-forecast', Component: Analysis },
    { path: 'rekomendasi', Component: Recommendations },
    { path: 'market', Component: Market },
    { path: '*', Component: NotFound },
  ],
}]);