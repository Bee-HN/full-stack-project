import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import "@testing-library/jest-dom";
import ResetPassword from "../pages/ResetPassword";

const mockedUsedNavigate = jest.fn();

jest.mock("react-router-dom", () => ({
  ...jest.requireActual("react-router-dom"),
  useNavigate: () => mockedUsedNavigate,
}));

beforeEach(() => {
  jest.clearAllMocks();
  global.fetch = jest.fn();
  global.alert = jest.fn();
  localStorage.setItem("token", "mock-token");
});

afterAll(() => {
  delete global.fetch;
  delete global.alert;
  localStorage.clear();
});

test("test: render reset-password page", () => {
  render(<ResetPassword />);
  expect(screen.getByPlaceholderText("New Password")).toBeInTheDocument();
  expect(
    screen.getByPlaceholderText("Re-type New Password")
  ).toBeInTheDocument();
  expect(
    screen.getByRole("button", { name: "Update Password" })
  ).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Cancel" })).toBeInTheDocument();
});

test("test: shows error when password is empty", () => {
  render(<ResetPassword />);
  fireEvent.click(screen.getByRole("button", { name: "Update Password" }));
  expect(screen.getByText("Password is required")).toBeInTheDocument();
});

test("test: shows error when passwords do not match", () => {
  render(<ResetPassword />);
  fireEvent.change(screen.getByPlaceholderText("New Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.change(screen.getByPlaceholderText("Re-type New Password"), {
    target: { value: "testpass2" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Update Password" }));
  expect(screen.getByText("New password doesn't match")).toBeInTheDocument();
});

test("test: password reset successful", async () => {
  global.fetch.mockResolvedValue({
    ok: true,
    status: 200,
    json: jest.fn().mockResolvedValue({}),
  });

  render(<ResetPassword />);

  fireEvent.change(screen.getByPlaceholderText("New Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.change(screen.getByPlaceholderText("Re-type New Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Update Password" }));

  await waitFor(() => {
    expect(global.alert).toHaveBeenCalledWith("Password reset successfully");
    expect(mockedUsedNavigate).toHaveBeenCalledWith("/welcome", {
      replace: true,
    });
  });
});

test("test: server error", async () => {
  global.fetch.mockResolvedValue({
    ok: false,
    json: jest.fn().mockResolvedValue({ error: "Failed to reset password" }),
  });

  render(<ResetPassword />);

  fireEvent.change(screen.getByPlaceholderText("New Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.change(screen.getByPlaceholderText("Re-type New Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Update Password" }));

  const error = await screen.findByText("Failed to reset password");
  expect(error).toBeInTheDocument();
});

test("test: cancel button", () => {
  render(<ResetPassword />);
  fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
  expect(mockedUsedNavigate).toHaveBeenCalledWith("/welcome", {
    replace: true,
  });
});
