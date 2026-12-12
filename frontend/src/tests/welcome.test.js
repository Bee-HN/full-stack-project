import { render, screen, waitFor, fireEvent } from "@testing-library/react";
import "@testing-library/jest-dom";
import Welcome from "../pages/welcome";

const mockedUsedNavigate = jest.fn();

jest.mock("react-router-dom", () => ({
  ...jest.requireActual("react-router-dom"),
  useNavigate: () => mockedUsedNavigate,
}));

beforeEach(() => {
  jest.clearAllMocks();
  global.fetch = jest.fn();
  global.alert = jest.fn();
  localStorage.clear();
});

afterAll(() => {
  delete global.fetch;
  delete global.alert;
});

test("test: render welcome page", async () => {
  localStorage.setItem("token", "mock-token");
  global.fetch.mockResolvedValueOnce({
    ok: true,
    json: jest.fn().mockResolvedValue({ username: "testuser1" }),
  });
  render(<Welcome />);
  await waitFor(() => {
    expect(
      screen.getByRole("button", { name: "Unregister User" })
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Reset Password" })
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Logout" })).toBeInTheDocument();
  });
});

test("test: no token found", async () => {
  render(<Welcome />);
  await waitFor(() => {
    expect(mockedUsedNavigate).toHaveBeenCalledWith("/", { replace: true });
  });
});

test("test: fetches user data and renders username", async () => {
  localStorage.setItem("token", "mock-token");
  global.fetch.mockResolvedValueOnce({
    ok: true,
    json: jest.fn().mockResolvedValue({ username: "testuser1" }),
  });

  render(<Welcome />);

  await waitFor(() => {
    expect(screen.getByText("Username: testuser1")).toBeInTheDocument();
  });
});

test("test: fetch user fails", async () => {
  localStorage.setItem("token", "mock-token");

  global.fetch.mockResolvedValueOnce({
    ok: false,
    json: jest.fn().mockResolvedValue({ error: "Failed to fetch user" }),
  });

  render(<Welcome />);

  await waitFor(() => {
    expect(localStorage.getItem("token")).toBeNull();
    expect(mockedUsedNavigate).toHaveBeenCalledWith("/", { replace: true });
  });
});

test("test: unregister user successful", async () => {
  localStorage.setItem("token", "mock-token");

  global.fetch
    .mockResolvedValueOnce({
      ok: true,
      json: jest.fn().mockResolvedValue({ username: "testuser1" }),
    })
    .mockResolvedValueOnce({
      ok: true,
      json: jest.fn().mockResolvedValue({}),
    });

  render(<Welcome />);

  await screen.findByText("Username: testuser1");

  fireEvent.click(screen.getByRole("button", { name: "Unregister User" }));

  await waitFor(() => {
    expect(global.alert).toHaveBeenCalledWith("User unregistered successfully");
    expect(mockedUsedNavigate).toHaveBeenCalledWith("/", { replace: true });
    expect(localStorage.getItem("token")).toBeNull();
  });
});

test("test: unregister fail", async () => {
  localStorage.setItem("token", "mock-token");

  const mockUser = { username: "testuser1" };
  global.fetch
    .mockResolvedValueOnce({
      ok: true,
      json: jest.fn().mockResolvedValue({ username: "testuser1" }),
    })
    .mockResolvedValueOnce({
      ok: false,
      json: jest.fn().mockResolvedValue({ error: "Failed to unregister user" }),
    });

  render(<Welcome />);

  fireEvent.click(screen.getByRole("button", { name: "Unregister User" }));

  await waitFor(() => {
    expect(localStorage.getItem("token")).toBe("mock-token");
    const errorMessage = screen.queryByText("Failed to unregister user");
    expect(errorMessage).toBeInTheDocument();
  });
});

test("test: reset password button click", async () => {
  localStorage.setItem("token", "mock-token");

  global.fetch.mockResolvedValue({
    ok: true,
    json: jest.fn().mockResolvedValue({ username: "testuser1" }),
  });

  render(<Welcome />);

  await screen.findByText("Username: testuser1");

  fireEvent.click(screen.getByRole("button", { name: "Reset Password" }));
  expect(mockedUsedNavigate).toHaveBeenCalledWith("/reset-password", {
    replace: true,
  });
});

test("test: logout", async () => {
  localStorage.setItem("token", "mock-token");

  global.fetch.mockResolvedValue({
    ok: true,
    json: jest.fn().mockResolvedValue({ username: "testuser1" }),
  });

  render(<Welcome />);
  await screen.findByText("Username: testuser1");

  fireEvent.click(screen.getByRole("button", { name: "Logout" }));
  expect(localStorage.getItem("token")).toBeNull();
  expect(mockedUsedNavigate).toHaveBeenCalledWith("/", { replace: true });
});

test("test: OAuth user disables buttons", async () => {
  localStorage.setItem("token", "mock-token");

  global.fetch.mockResolvedValue({
    ok: true,
    json: jest.fn().mockResolvedValue({
      username: "mock_google_user",
      oauth_provider: "google",
    }),
  });

  render(<Welcome />);

  await screen.findByText("Username: mock_google_user");

  expect(
    screen.getByRole("button", { name: "Unregister User" })
  ).toBeDisabled();
  expect(screen.getByRole("button", { name: "Reset Password" })).toBeDisabled();
});
