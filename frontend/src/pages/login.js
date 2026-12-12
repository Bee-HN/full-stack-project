import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./login.css";

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");

    try {
      const res = await fetch(
        "https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/login",
        {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, password }),
          credentials: "include",
        }
      );
      const data = await res.json();
      if (!res.ok) {
        setError(data.error || "Login failed");
      } else {
        localStorage.setItem("token", data.access_token);
        navigate("/welcome", { replace: true });
      }
    } catch (err) {
      setError("Server error");
    }
  };
  return (
    <div className="login-container">
      <div className="login-box">
        <h1>Login</h1>
        <form onSubmit={handleLogin}>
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
          <button type="submit">Login</button>
          {error && <p className="error">{error}</p>}
        </form>
        <a href="/register" className="w-full">
          <button>Register</button>
        </a>
        <hr />
        <a
          href="https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/google_authorize"
          className="w-full"
        >
          <button className="google-btn">Login with Google</button>
        </a>
        <a
          href="https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/facebook_authorize"
          className="w-full"
        >
          <button className="facebook-btn">Login with Facebook</button>
        </a>
      </div>
    </div>
  );
}
