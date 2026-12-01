import { Route, Routes } from "react-router-dom";
import Layout from "./components/Layout.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";
import SentimentPage from "./pages/SentimentPage.jsx";
import IrisPage from "./pages/IrisPage.jsx";
import ImagePage from "./pages/ImagePage.jsx";
import PerformancePage from "./pages/PerformancePage.jsx";
import HistoryPage from "./pages/HistoryPage.jsx";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/sentiment" element={<SentimentPage />} />
        <Route path="/iris" element={<IrisPage />} />
        <Route path="/image" element={<ImagePage />} />
        <Route path="/performance" element={<PerformancePage />} />
        <Route path="/history" element={<HistoryPage />} />
      </Route>
    </Routes>
  );
}
