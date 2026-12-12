import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import "@testing-library/jest-dom";
import Register from "../pages/register";

const mockedUsedNavigate = jest.fn();

jest.mock("react-router-dom", () => ({
  ...jest.requireActual("react-router-dom"),
  useNavigate: () => mockedUsedNavigate,
}));

beforeEach(() => {
  jest.clearAllMocks();
  global.fetch = jest.fn();
  global.alert = jest.fn();
});

afterAll(() => {
  delete global.fetch;
  delete global.alert;
});

test("test: render registration page", () => {
  render(<Register />);

  expect(screen.getByPlaceholderText("Username")).toBeInTheDocument();
  expect(screen.getByPlaceholderText("Password")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Register" })).toBeInTheDocument();
  expect(
    screen.getByText("Already have an account? Login").closest("a")
  ).toHaveAttribute("href", "/");
});

test("test: successful registration", async () => {
  global.fetch.mockResolvedValue({
    ok: true,
    status: 200,
    json: jest.fn().mockResolvedValue({}),
  });

  render(<Register />);

  fireEvent.change(screen.getByPlaceholderText("Username"), {
    target: { value: "testuser1" },
  });
  fireEvent.change(screen.getByPlaceholderText("Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Register" }));

  await waitFor(() => {
    expect(global.alert).toHaveBeenCalledWith(
      "Registration successful! You can now login."
    );
    expect(mockedUsedNavigate).toHaveBeenCalledWith("/", { replace: true });
  });
});

test("test: registraction failed", async () => {
  global.fetch.mockResolvedValue({
    ok: false,
  });

  render(<Register />);

  fireEvent.change(screen.getByPlaceholderText("Username"), {
    target: { value: "testuser1" },
  });
  fireEvent.change(screen.getByPlaceholderText("Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Register" }));

  const error = await screen.findByText("Registration failed");
  expect(error).toBeInTheDocument();
});

test("test: network error", async () => {
  global.fetch.mockRejectedValue(new Error("Network error"));

  render(<Register />);

  fireEvent.change(screen.getByPlaceholderText("Username"), {
    target: { value: "testuser1" },
  });
  fireEvent.change(screen.getByPlaceholderText("Password"), {
    target: { value: "testpass1" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Register" }));

  const error = await screen.findByText("Network error");
  expect(error).toBeInTheDocument();
});
