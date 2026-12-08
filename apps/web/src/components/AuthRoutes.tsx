import { useEffect } from "react";
import { Navigate, Outlet, Route, Routes } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { USE_AUTH_COOKIES, isAuthenticated } from "../lib/auth";
import { API_BASE } from "../lib/api";
import { AppLayout } from "../layouts/AppLayout";
import { AdminPage } from "../pages/AdminPage";
import { DataPage } from "../pages/DataPage";
import { DashboardPage } from "../pages/DashboardPage";
import { InboxPage } from "../pages/InboxPage";
import { LoginPage } from "../pages/LoginPage";
import { MyRequestsPage } from "../pages/MyRequestsPage";
import { RequestDetailPage } from "../pages/RequestDetailPage";
import { SubmitRequestPage } from "../pages/SubmitRequestPage";
import { AiWorkflowPage } from "../pages/AiWorkflowPage";
import { SettingsPage } from "../pages/SettingsPage";
import { WorkflowsPage } from "../pages/WorkflowsPage";
import { FormDesignerPage } from "../pages/FormDesignerPage";
import { CustomWorkflowPage } from "../pages/CustomWorkflowPage";
import { ProcessDesignerPage } from "../pages/ProcessDesignerPage";
import { BpmnEditorPage } from "../pages/BpmnEditorPage";
import { PublicApprovePage } from "../pages/PublicApprovePage";
import { NotificationsPage } from "../pages/NotificationsPage";
import { SetupWizardPage } from "../pages/SetupWizardPage";
import { TemplatesPage } from "../pages/TemplatesPage";
import { AnalyticsPage } from "../pages/AnalyticsPage";
import { ReportsPage } from "../pages/ReportsPage";
import { IntegrationsPage } from "../pages/IntegrationsPage";
import { AiControlsPage } from "../pages/AiControlsPage";
import { KnowledgePage } from "../pages/KnowledgePage";
import { AppBuilderPage } from "../pages/AppBuilderPage";
import { AppsPage } from "../pages/AppsPage";
import { SuitesPage } from "../pages/SuitesPage";
import { LearningResourcesPage } from "../pages/LearningResourcesPage";
import { ProcessIntelPage } from "../pages/ProcessIntelPage";
import { MasterDataPage } from "../pages/MasterDataPage";
import { HelpPage } from "../pages/HelpPage";
import { AcceptInvitePage } from "../pages/AcceptInvitePage";
import { RemindersPage } from "../pages/RemindersPage";
import { RecurringSchedulesPage } from "../pages/RecurringSchedulesPage";
import { PublicFormPage } from "../pages/PublicFormPage";
import { ChecklistsPage } from "../pages/ChecklistsPage";
import { PublicTaskPage } from "../pages/PublicTaskPage";
import { ForgotPasswordPage } from "../pages/ForgotPasswordPage";
import { ResetPasswordPage } from "../pages/ResetPasswordPage";

function LoadingScreen() {
  return (
    <div className="min-h-screen flex items-center justify-center text-slate-500 bg-[rgb(var(--wf-page-bg))]">
      Loading…
    </div>
  );
}

/** Logged-out users only (login). */
export function LoginRoute() {
  const { user, loading } = useAuth();
  if (loading) return <LoadingScreen />;
  if (user || (!USE_AUTH_COOKIES && isAuthenticated())) {
    return <Navigate to="/" replace />;
  }
  return <LoginPage />;
}

/** One-click public demo: the API sets the session cookies and redirects back to "/". */
function DemoRoute() {
  useEffect(() => {
    window.location.replace(`${API_BASE}/api/v1/auth/demo${window.location.search}`);
  }, []);
  return <LoadingScreen />;
}

/** Redirect unknown paths based on session. */
function CatchAllRoute() {
  const { user, loading } = useAuth();
  if (loading) return <LoadingScreen />;
  const authed = Boolean(user) || (!USE_AUTH_COOKIES && isAuthenticated());
  return <Navigate to={authed ? "/" : "/login"} replace />;
}

/** Requires a valid session. */
export function RequireAuth() {
  const { user, loading } = useAuth();

  if (!USE_AUTH_COOKIES && !isAuthenticated()) {
    return <Navigate to="/login" replace />;
  }

  if (loading) {
    return <LoadingScreen />;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <Outlet />;
}

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<LoginRoute />} />
      <Route path="/demo" element={<DemoRoute />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/reset-password" element={<ResetPasswordPage />} />
      <Route path="/approve/:token" element={<PublicApprovePage />} />
      <Route path="/invite/:token" element={<AcceptInvitePage />} />
      <Route path="/p/:token" element={<PublicFormPage />} />
      <Route path="/t/:token" element={<PublicTaskPage />} />
      <Route element={<RequireAuth />}>
        <Route element={<AppLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="apps" element={<AppsPage />} />
          <Route path="suites" element={<SuitesPage />} />
          <Route path="workflows" element={<WorkflowsPage />} />
          <Route path="form-designer" element={<FormDesignerPage />} />
          <Route path="custom-workflow" element={<CustomWorkflowPage />} />
          <Route path="process-designer" element={<ProcessDesignerPage />} />
          <Route path="process-designer/:id" element={<BpmnEditorPage />} />
          <Route path="data" element={<DataPage />} />
          <Route path="knowledge" element={<KnowledgePage />} />
          <Route path="app-builder" element={<AppBuilderPage />} />
          <Route path="ai" element={<AiWorkflowPage />} />
          <Route path="submit" element={<SubmitRequestPage />} />
          <Route path="requests" element={<MyRequestsPage />} />
          <Route path="requests/:id" element={<RequestDetailPage />} />
          <Route path="inbox" element={<InboxPage />} />
          <Route path="templates" element={<TemplatesPage />} />
          <Route path="notifications" element={<NotificationsPage />} />
          <Route path="setup" element={<SetupWizardPage />} />
          <Route path="analytics" element={<AnalyticsPage />} />
          <Route path="process-intel" element={<ProcessIntelPage />} />
          <Route path="reports" element={<ReportsPage />} />
          <Route path="admin" element={<AdminPage />} />
          <Route path="integrations" element={<IntegrationsPage />} />
          <Route path="ai-controls" element={<AiControlsPage />} />
          <Route path="master-data" element={<MasterDataPage />} />
          <Route path="reminders" element={<RemindersPage />} />
          <Route path="recurring-schedules" element={<RecurringSchedulesPage />} />
          <Route path="checklists" element={<ChecklistsPage />} />
          <Route path="settings" element={<SettingsPage />} />
          <Route path="help" element={<HelpPage />} />
          <Route path="learning" element={<LearningResourcesPage />} />
        </Route>
      </Route>
      <Route path="*" element={<CatchAllRoute />} />
    </Routes>
  );
}
