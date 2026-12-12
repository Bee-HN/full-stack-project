import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./login.css";

export default function Welcome() {
  const [user, setUser] = useState(null);
  const [error, setError] = useState("");
  const [isOAuthUser, setIsOAuthUser] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    const urlParams = new URLSearchParams(window.location.search);
    const tokenFromQuery = urlParams.get("token");

    if (tokenFromQuery) {
      localStorage.setItem("token", tokenFromQuery);
    }

    const token = tokenFromQuery || localStorage.getItem("token");
    if (!token) {
      navigate("/", { replace: true });
      return;
    }
    const fetchUser = async () => {
      try {
        const response = await fetch(
          "https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/user",
          {
            method: "GET",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
          }
        );

        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.error || "Failed to fetch user");
        }
        setUser(data);
        if (data?.oauth_provider) {
          setIsOAuthUser(true);
        }
      } catch (err) {
        setError(err.message);
        localStorage.removeItem("token");
        navigate("/", { replace: true });
      }
    };

    fetchUser();
  }, [navigate]);

  const handleUnregister = async () => {
    const token = localStorage.getItem("token");
    try {
      const response = await fetch(
        "https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/user",
        {
          method: "DELETE",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
        }
      );
      const data = await response.json();
      if (data["error"]) {
        throw new Error(data.error || "Failed to unregister user");
      }
      alert("User unregistered successfully");
      handleLogout();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/", { replace: true });
  };

  const handleResetPassword = () => {
    navigate("/reset-password", { replace: true });
  };

  return (
    <div className="login-container">
      <div className="login-box">
        <h1>Logged In</h1>
        {user?.username && <p>Username: {user.username}</p>}
        {error && <p className="error">{error}</p>}
        <button
          onClick={handleUnregister}
          className="button"
          disabled={isOAuthUser}
        >
          Unregister User
        </button>
        <button
          onClick={handleResetPassword}
          className="button"
          disabled={isOAuthUser}
        >
          Reset Password
        </button>
        <button onClick={handleLogout}>Logout</button>
      </div>
    </div>
  );
}
