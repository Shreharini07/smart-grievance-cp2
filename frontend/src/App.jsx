import { useState } from "react";
import Login from "./login";
import StudentDashboard from "./StudentDashboard";
import AuthorityDashboard from "./AuthorityDashboard";

export default function App() {
  const [user, setUser] = useState(null);
  const [role, setRole] = useState(null);

  const handleLogin = (userData, userRole) => {
    setUser(userData);
    setRole(userRole);
  };

  const handleLogout = () => {
    setUser(null);
    setRole(null);
  };

  if (!user) return <Login onLogin={handleLogin} />;
  if (role === "student") return <StudentDashboard user={user} onLogout={handleLogout} />;
  if (role === "authority") return <AuthorityDashboard user={user} onLogout={handleLogout} />;
};