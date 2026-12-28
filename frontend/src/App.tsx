import {
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

import AppLayout from "./components/layout/AppLayout";

import Dashboard from "./pages/Dashboard";
import Documents from "./pages/Documents";
import Assistant from "./pages/Assistant";
import { AppDataProvider } from "./context/AppDataProvider";

function App() {
  return (
    <BrowserRouter>
      <AppDataProvider>
        <Routes>

        <Route element={<AppLayout />}>

          <Route path="/" element={<Dashboard />} />

          <Route path="/documents" element={<Documents />} />

          <Route path="/assistant" element={<Assistant />} />

        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />

        </Routes>
      </AppDataProvider>
    </BrowserRouter>
  );
}

export default App;
