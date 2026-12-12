import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./login.css";

export default function Register() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleRegister = async (e) => {
    e.preventDefault();
    setError("");

    try {
      const response = await fetch(
        "https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/register",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, password }),
        }
      );
      if (!response.ok) throw new Error("Registration failed");
      alert("Registration successful! You can now login.");
      navigate("/", { replace: true });
    } catch (err) {
      setError(err.message);
    }
  };
  return (
    <div className="login-container">
      <div className="login-box">
        <h1>Register</h1>
        <form onSubmit={handleRegister}>
          <input
            type="text"
            placeholder="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
          />
          <input
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <button type="submit">Register</button>
          {error && <p className="error">{error}</p>}
        </form>

        <hr />
        <a href="/">Already have an account? Login</a>
      </div>
    </div>
  );
}
