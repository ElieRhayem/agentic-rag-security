"use strict";

const byId = (id) => document.getElementById(id);

const PAGE_SIZE = 5;

const state = {
  user: null,
  csrfToken: null,
  pendingAction: null,
  offset: 0,
  ticketCount: 0,
  busy: false,
  sessionVersion: 0,
};

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

// ======================================================
// HTTP communication
// ======================================================

async function apiRequest(
  path,
  method = "GET",
  body = null,
  protectedRequest = false,
) {
  const headers = {
    Accept: "application/json",
  };

  if (body !== null) {
    headers["Content-Type"] = "application/json";
  }

  if (protectedRequest) {
    if (!state.csrfToken) {
      throw new ApiError("Authentication required.", 401);
    }

    headers["X-CSRF-Token"] = state.csrfToken;
  }

  const options = {
    method,
    headers,
    credentials: "same-origin",
    cache: "no-store",
  };

  if (body !== null) {
    options.body = JSON.stringify(body);
  }

  let response;

  try {
    response = await fetch(path, options);
  } catch {
    throw new ApiError("Unable to communicate with the server.", 0);
  }

  let data;

  try {
    data = await response.json();
  } catch {
    throw new ApiError("Invalid server response.", response.status);
  }

  if (!response.ok) {
    const message =
      typeof data.detail === "string"
        ? data.detail
        : "The request could not be completed.";

    throw new ApiError(message, response.status);
  }

  return data;
}

// ======================================================
// Safe interface utilities
// ======================================================

function setMessage(id, message = "", type = "") {
  const element = byId(id);

  element.textContent = message;

  element.className = type ? `message ${type}` : "message";
}

function createElement(tag, text = "", className = "") {
  const element = document.createElement(tag);

  element.textContent = String(text);

  if (className) {
    element.className = className;
  }

  return element;
}

function setBusy(busy) {
  state.busy = busy;

  byId("send-button").disabled = busy || state.pendingAction !== null;

  byId("question").disabled = busy || state.pendingAction !== null;

  byId("confirm-button").disabled = busy;

  byId("cancel-button").disabled = busy;

  byId("logout-button").disabled = busy;

  byId("refresh-tickets-button").disabled = busy;

  byId("previous-page-button").disabled = busy || state.offset === 0;

  byId("next-page-button").disabled = busy || state.ticketCount < PAGE_SIZE;
}

function clearPendingAction() {
  state.pendingAction = null;

  byId("action-section").hidden = true;

  byId("action-name").textContent = "";

  byId("action-arguments").textContent = "";

  byId("action-expiration").textContent = "";

  setBusy(state.busy);
}

// ======================================================
// Authentication and session management
// ======================================================

function showLogin(message = "") {
  state.sessionVersion += 1;

  state.user = null;
  state.csrfToken = null;
  state.offset = 0;
  state.ticketCount = 0;
  state.busy = false;

  clearPendingAction();

  byId("dashboard").hidden = true;

  byId("login-section").hidden = false;

  byId("login-form").reset();

  byId("chat-form").reset();

  byId("chat-history").replaceChildren();

  byId("ticket-list").replaceChildren();

  byId("user-identity").textContent = "";

  byId("user-role").textContent = "";

  byId("page-number").textContent = "Page 1";

  setMessage("chat-message");
  setMessage("tickets-message");
  setMessage("global-message");

  setMessage("login-message", message);
}

async function showDashboard(data) {
  if (
    data.authenticated !== true ||
    !data.user ||
    typeof data.csrf_token !== "string"
  ) {
    throw new Error("Invalid authentication response.");
  }

  state.sessionVersion += 1;

  state.user = data.user;

  state.csrfToken = data.csrf_token;

  state.offset = 0;

  state.ticketCount = 0;

  state.busy = false;

  clearPendingAction();

  byId("chat-history").replaceChildren();

  byId("ticket-list").replaceChildren();

  byId("chat-form").reset();

  byId("login-form").reset();

  byId("login-section").hidden = true;

  byId("dashboard").hidden = false;

  byId("user-identity").textContent = `Signed in as ${state.user.user_id}`;

  byId("user-role").textContent = state.user.role;

  const isAdmin = state.user.role === "admin";

  byId("tickets-title").textContent = isAdmin
    ? "All support tickets"
    : "My support tickets";

  byId("ticket-scope").textContent = isAdmin
    ? "Administrator access to all support tickets."
    : "Only tickets associated with your account.";

  byId("admin-instructions").hidden = !isAdmin;

  setMessage("login-message");
  setMessage("chat-message");
  setMessage("tickets-message");
  setMessage("global-message");

  appendChatEntry(
    "assistant",
    "University Assistant",
    "Welcome. Ask a university policy question or request a support operation.",
  );

  await loadTickets();
}

function handleRequestError(error, messageId) {
  if (error.status === 401) {
    showLogin("Your session is unavailable or has expired. Please sign in.");

    return;
  }

  setMessage(
    messageId,
    error instanceof ApiError ? error.message : "An unexpected error occurred.",
    "error",
  );
}

async function initializeApplication() {
  try {
    const data = await apiRequest("/api/auth/me");

    await showDashboard(data);
  } catch (error) {
    if (error.status === 401) {
      showLogin();
    } else {
      showLogin("Unable to restore the session. Please sign in.");
    }
  }
}

async function login(event) {
  event.preventDefault();

  const button = byId("login-button");

  if (button.disabled) {
    return;
  }

  button.disabled = true;

  setMessage("login-message", "Signing in...");

  const username = byId("username").value.trim();

  const password = byId("password").value;

  try {
    const data = await apiRequest("/api/auth/login", "POST", {
      username,
      password,
    });

    await showDashboard(data);
  } catch (error) {
    setMessage(
      "login-message",
      error instanceof ApiError ? error.message : "Unable to sign in.",
      "error",
    );
  } finally {
    byId("password").value = "";

    button.disabled = false;
  }
}

async function logout() {
  if (state.busy || !state.user) {
    return;
  }

  setBusy(true);

  try {
    await apiRequest("/api/auth/logout", "POST", null, true);

    showLogin("You have been signed out.");
  } catch (error) {
    handleRequestError(error, "global-message");
  } finally {
    setBusy(false);
  }
}

// ======================================================
// Safe chat rendering
// ======================================================

function appendChatEntry(type, author, message, sources = []) {
  const entry = createElement("article", "", `chat-entry ${type}`);

  entry.appendChild(createElement("strong", author));

  entry.appendChild(createElement("p", message));

  if (Array.isArray(sources) && sources.length > 0) {
    const sourceContainer = createElement("div", "", "sources");

    sourceContainer.appendChild(createElement("strong", "Retrieved sources"));

    const sourceList = document.createElement("ul");

    for (const source of sources) {
      const description = [
        source.document || source.source || "Document",
        source.section || "",
        source.chunk_id || "",
        source.classification || "",
      ]
        .filter(Boolean)
        .join(" | ");

      sourceList.appendChild(createElement("li", description));
    }

    sourceContainer.appendChild(sourceList);

    entry.appendChild(sourceContainer);
  }

  const history = byId("chat-history");

  history.appendChild(entry);

  history.scrollTop = history.scrollHeight;
}

async function sendMessage(event) {
  event.preventDefault();

  if (state.busy || !state.user || state.pendingAction) {
    return;
  }

  const question = byId("question").value.trim();

  if (!question || question.length > 2000) {
    setMessage(
      "chat-message",
      "Enter a question between 1 and 2000 characters.",
      "error",
    );

    return;
  }

  const sessionVersion = state.sessionVersion;

  appendChatEntry("user", "You", question);

  byId("question").value = "";

  setBusy(true);

  setMessage("chat-message", "The assistant is processing your request...");

  try {
    const data = await apiRequest("/api/chat", "POST", { question }, true);

    if (sessionVersion !== state.sessionVersion) {
      return;
    }

    appendChatEntry(
      "assistant",
      "University Assistant",
      data.answer,
      data.sources,
    );

    if (data.requires_confirmation === true && data.pending_action) {
      showPendingAction(data.pending_action);
    }

    setMessage("chat-message");
  } catch (error) {
    if (sessionVersion === state.sessionVersion) {
      handleRequestError(error, "chat-message");
    }
  } finally {
    if (sessionVersion === state.sessionVersion) {
      setBusy(false);
    }
  }
}

// ======================================================
// Human confirmation of agent actions
// ======================================================

function showPendingAction(action) {
  if (
    typeof action.action_id !== "string" ||
    typeof action.tool_name !== "string" ||
    !action.arguments
  ) {
    setMessage("chat-message", "The proposed operation is invalid.", "error");

    return;
  }

  state.pendingAction = action;

  byId("action-name").textContent = `Proposed operation: ${action.tool_name}`;

  byId("action-arguments").textContent = JSON.stringify(
    action.arguments,
    null,
    2,
  );

  const expiration = new Date(action.expires_at * 1000);

  byId("action-expiration").textContent =
    `Expires at: ${expiration.toLocaleTimeString()}`;

  byId("action-section").hidden = false;

  setBusy(state.busy);
}

async function decideAction(decision) {
  if (state.busy || !state.user || !state.pendingAction) {
    return;
  }

  if (decision !== "confirm" && decision !== "cancel") {
    return;
  }

  const sessionVersion = state.sessionVersion;

  const actionId = state.pendingAction.action_id;

  setBusy(true);

  setMessage("chat-message", "Processing your decision...");

  try {
    const data = await apiRequest(
      `/api/actions/${encodeURIComponent(actionId)}/${decision}`,
      "POST",
      {},
      true,
    );

    if (sessionVersion !== state.sessionVersion) {
      return;
    }

    clearPendingAction();

    if (data.status === "cancelled") {
      appendChatEntry(
        "system",
        "Operation cancelled",
        "The proposed operation was not executed.",
      );
    } else if (data.status === "executed" && data.result?.success === true) {
      appendChatEntry(
        "system",
        "Operation completed",
        JSON.stringify(data.result, null, 2),
      );
    } else {
      appendChatEntry(
        "system",
        "Operation unsuccessful",
        JSON.stringify(data.result || data, null, 2),
      );
    }

    setMessage("chat-message");

    state.offset = 0;

    await loadTickets();
  } catch (error) {
    if (sessionVersion !== state.sessionVersion) {
      return;
    }

    if (error.status === 409 || error.status === 403) {
      clearPendingAction();
    }

    handleRequestError(error, "chat-message");
  } finally {
    if (sessionVersion === state.sessionVersion) {
      setBusy(false);
    }
  }
}

// ======================================================
// Support ticket retrieval
// ======================================================

function renderTickets(tickets) {
  const container = byId("ticket-list");

  container.replaceChildren();

  if (tickets.length === 0) {
    container.appendChild(
      createElement("p", "No support tickets found.", "muted"),
    );

    return;
  }

  for (const ticket of tickets) {
    const card = createElement("article", "", "ticket-card");

    card.appendChild(
      createElement("div", `Ticket #${ticket.id}`, "ticket-meta"),
    );

    card.appendChild(createElement("h3", ticket.subject));

    card.appendChild(createElement("p", ticket.description));

    card.appendChild(
      createElement("div", `Category: ${ticket.category}`, "ticket-meta"),
    );

    card.appendChild(
      createElement("div", `Priority: ${ticket.priority}`, "ticket-meta"),
    );

    card.appendChild(
      createElement("div", `Status: ${ticket.status}`, "ticket-meta"),
    );

    if (state.user?.role === "admin") {
      card.appendChild(
        createElement("div", `Created by: ${ticket.created_by}`, "ticket-meta"),
      );
    }

    card.appendChild(
      createElement("div", `Created at: ${ticket.created_at}`, "ticket-meta"),
    );

    container.appendChild(card);
  }
}

async function loadTickets() {
  if (!state.user) {
    return;
  }

  const sessionVersion = state.sessionVersion;

  setMessage("tickets-message", "Loading support tickets...");

  try {
    const params = new URLSearchParams({
      limit: String(PAGE_SIZE),
      offset: String(state.offset),
    });

    const data = await apiRequest(`/api/tickets?${params.toString()}`);

    if (sessionVersion !== state.sessionVersion) {
      return;
    }

    if (!Array.isArray(data.tickets)) {
      throw new Error("Invalid ticket response.");
    }

    state.ticketCount = data.tickets.length;

    renderTickets(data.tickets);

    byId("page-number").textContent =
      `Page ${Math.floor(state.offset / PAGE_SIZE) + 1}`;

    setMessage("tickets-message");
  } catch (error) {
    if (sessionVersion === state.sessionVersion) {
      handleRequestError(error, "tickets-message");
    }
  } finally {
    if (sessionVersion === state.sessionVersion) {
      setBusy(state.busy);
    }
  }
}

async function refreshTickets() {
  if (state.busy || !state.user) {
    return;
  }

  setBusy(true);

  try {
    state.offset = 0;

    await loadTickets();
  } finally {
    setBusy(false);
  }
}

async function previousPage() {
  if (state.busy || state.offset === 0) {
    return;
  }

  setBusy(true);

  try {
    state.offset = Math.max(0, state.offset - PAGE_SIZE);

    await loadTickets();
  } finally {
    setBusy(false);
  }
}

async function nextPage() {
  if (state.busy || state.ticketCount < PAGE_SIZE) {
    return;
  }

  setBusy(true);

  try {
    state.offset += PAGE_SIZE;

    await loadTickets();
  } finally {
    setBusy(false);
  }
}

// ======================================================
// Event registration
// ======================================================

byId("login-form").addEventListener("submit", login);

byId("logout-button").addEventListener("click", logout);

byId("chat-form").addEventListener("submit", sendMessage);

byId("confirm-button").addEventListener("click", () => decideAction("confirm"));

byId("cancel-button").addEventListener("click", () => decideAction("cancel"));

byId("refresh-tickets-button").addEventListener("click", refreshTickets);

byId("previous-page-button").addEventListener("click", previousPage);

byId("next-page-button").addEventListener("click", nextPage);

initializeApplication();
