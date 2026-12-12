import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import "@testing-library/jest-dom";
import Login from "../pages/login";

const mockedUsedNavigate = jest.fn();

jest.mock("react-router-dom", () => ({
  ...jest.requireActual("react-router-dom"),
  useNavigate: () => mockedUsedNavigate,
}));

beforeEach(() => {
  jest.clearAllMocks();
  localStorage.clear();
  global.fetch = jest.fn();
});

afterAll(() => {
  delete global.fetch;
});

test("test: render login page", () => {
  render(<Login />);

  expect(screen.getByPlaceholderText("Username")).toBeInTheDocument();
  expect(screen.getByPlaceholderText("Password")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Login" })).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Register" })).toBeInTheDocument();
  expect(
    screen.getByRole("button", { name: "Login with Google" })
  ).toBeInTheDocument();
  expect(
    screen.getByRole("button", { name: "Login with Facebook" })
  ).toBeInTheDocument();

  expect(
    screen.getByRole("button", { name: "Login with Google" }).closest("a")
  ).toHaveAttribute(
    "href",
    "https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/google_authorize"
  );
  expect(
    screen.getByRole("button", { name: "Login with Facebook" }).closest("a")
  ).toHaveAttribute(
    "href",
    "https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/facebook_authorize"
  );
  expect(
    screen.getByRole("button", { name: "Register" }).closest("a")
  ).toHaveAttribute("href", "/register");
});

test("test: login successful", async () => {
  const token = "mock_token";
  global.fetch.mockResolvedValue({
    ok: true,
    status: 200,
    json: jest.fn().mockResolvedValue({ access_token: token }),
  });
  const setItemSpy = jest.spyOn(Storage.prototype, "setItem");

  render(<Login />);

  fireEvent.change(screen.getByPlaceholderText("Username"), {
    target: { value: "testuser1" },
  });
  fireEvent.change(screen.getByPlaceholderText("Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Login" }));

  await waitFor(() => {
    expect(global.fetch).toHaveBeenCalledWith(
      "https://sweng861-login-service-chckhkcfhuesdxgh.eastus2-01.azurewebsites.net/login",
      expect.objectContaining({
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: "testuser1", password: "testpass1" }),
        credentials: "include",
      })
    );
    expect(setItemSpy).toHaveBeenCalledWith("token", token);
    expect(mockedUsedNavigate).toHaveBeenCalledWith("/welcome", {
      replace: true,
    });
  });
  setItemSpy.mockRestore();
});

test("test: login failed", async () => {
  global.fetch.mockResolvedValue({
    ok: false,
    status: 401,
    json: jest.fn().mockResolvedValue({ error: "Login Failed" }),
  });

  render(<Login />);

  fireEvent.change(screen.getByPlaceholderText("Username"), {
    target: { value: "testuser1" },
  });
  fireEvent.change(screen.getByPlaceholderText("Password"), {
    target: { value: "testwrongpass" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Login" }));
  const err = await screen.findByText("Login Failed");
  expect(err).toBeInTheDocument();
});

test("test: server error", async () => {
  global.fetch.mockRejectedValue(new Error("Server error"));
  render(<Login />);
  fireEvent.change(screen.getByPlaceholderText("Username"), {
    target: { value: "testuser1" },
  });
  fireEvent.change(screen.getByPlaceholderText("Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Login" }));
  const err = await screen.findByText("Server error");
  expect(err).toBeInTheDocument();
});
