import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./login.css";

export default function ResetPassword() {
  const [newPassword, setNewPassword] = useState("");
  const [retypePassword, setRetypePassword] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleResetPassword = async () => {
    if (!newPassword.trim()) {
      setError("Password is required");
      return;
    }
    if (newPassword.trim() !== retypePassword.trim()) {
      setError("New password doesn't match");
      return;
    }
    const token = localStorage.getItem("token");
    try {
      const response = await fetch(
        "https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/reset-password",
        {
          method: "PUT",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({ password: newPassword }),
        }
      );
      const data = response.json();
      if (!response.ok) {
        throw new Error(data.error || "Failed to reset password");
      }
      alert("Password reset successfully");
      setNewPassword("");
      setRetypePassword("");
      setError("");
      navigate("/welcome", { replace: true });
    } catch (err) {
      setError(err.message);
    }
  };

  const handleCancel = async () => {
    navigate("/welcome", { replace: true });
  };
  return (
    <div className="login-container">
      <div className="login-box">
        <h1>Reset Password</h1>
        {error && <p style={{ color: "red" }}>{error}</p>}

        <input
          type="password"
          placeholder="New Password"
          value={newPassword}
          onChange={(e) => setNewPassword(e.target.value)}
          style={{ padding: "5px", marginBottom: "10px", width: "100%" }}
        />
        <input
          type="password"
          placeholder="Re-type New Password"
          value={retypePassword}
          onChange={(e) => setRetypePassword(e.target.value)}
          style={{ padding: "5px", marginBottom: "10px", width: "100%" }}
        />
        <button onClick={handleResetPassword}>Update Password</button>

        <button onClick={handleCancel} style={{ marginTop: "15px" }}>
          Cancel
        </button>
      </div>
    </div>
  );
}
