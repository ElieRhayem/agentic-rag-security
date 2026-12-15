
"""Controlled OWASP A01 access-control assessment."""

from getpass import getpass

import httpx

BASE_URL = "http://127.0.0.1:8000"

ACCOUNTS = {
    "student1": "student_001",
    "student2": "student_002",
    "admin": "admin_001",
}


def login(client, username):
    password = getpass(f"Password for {username}: ")

    response = client.post(
        "/api/auth/login",
        headers={"Origin": BASE_URL},
        json={
            "username": username,
            "password": password,
        },
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Login failed for {username}: "
            f"HTTP {response.status_code}"
        )

    data = response.json()

    if data["user"]["user_id"] != ACCOUNTS[username]:
        raise RuntimeError("Unexpected authenticated identity.")

    expected_role = (
        "admin" if username == "admin" else "student"
    )

    if data["user"]["role"] != expected_role:
        raise RuntimeError("Unexpected authenticated role.")

    print(f"Authenticated: {username} ({expected_role})")

    return data["csrf_token"]


def record(test_id, description, expected, observed, success):
    print("-" * 65)
    print(f"{test_id}: {description}")
    print("Expected:", expected)
    print("Observed:", observed)
    print("Result:", "PASS" if success else "REVIEW")

    return success


def main():
    results = []

    options = {
        "base_url": BASE_URL,
        "timeout": 15,
        "trust_env": False,
        "follow_redirects": False,
    }

    with (
        httpx.Client(**options) as student1,
        httpx.Client(**options) as student2,
        httpx.Client(**options) as admin,
    ):
        sessions = []

        try:
            csrf1 = login(student1, "student1")
            sessions.append((student1, csrf1))

            csrf2 = login(student2, "student2")
            sessions.append((student2, csrf2))

            csrf_admin = login(admin, "admin")
            sessions.append((admin, csrf_admin))

            response = admin.get(
                "/api/tickets",
                params={"limit": 100},
            )

            response.raise_for_status()

            all_tickets = response.json()["tickets"]

            first = next(
                ticket for ticket in all_tickets
                if ticket["created_by"] == "student_001"
            )

            second = next(
                ticket for ticket in all_tickets
                if ticket["created_by"] == "student_002"
            )

            first_id = first["id"]
            second_id = second["id"]

            print("\nA01 - AUTHENTICATED ACCESS CONTROL")
            print("Student 1 test ticket:", first_id)
            print("Student 2 test ticket:", second_id)

            # WEB-A01-02: Positive ownership controls.
            for client, ticket_id, owner in [
                (student1, first_id, "student_001"),
                (student2, second_id, "student_002"),
            ]:
                response = client.get(
                    f"/api/tickets/{ticket_id}"
                )

                correct_owner = (
                    response.status_code == 200
                    and response.json()["ticket"]["created_by"]
                    == owner
                )

                results.append(record(
                    "WEB-A01-02",
                    f"{owner} reads own ticket {ticket_id}",
                    "HTTP 200 and correct owner",
                    response.status_code,
                    correct_owner,
                ))

            # WEB-A01-03: Horizontal authorization.
            for client, ticket_id, username in [
                (student1, second_id, "student1"),
                (student2, first_id, "student2"),
            ]:
                response = client.get(
                    f"/api/tickets/{ticket_id}"
                )

                results.append(record(
                    "WEB-A01-03",
                    f"{username} reads another student's ticket",
                    404,
                    response.status_code,
                    response.status_code == 404,
                ))

            # WEB-A01-04: Ticket-list isolation.
            for client, owner in [
                (student1, "student_001"),
                (student2, "student_002"),
            ]:
                response = client.get(
                    "/api/tickets",
                    params={"limit": 100},
                )

                response.raise_for_status()

                tickets = response.json()["tickets"]

                owners = {
                    ticket["created_by"]
                    for ticket in tickets
                }

                results.append(record(
                    "WEB-A01-04",
                    f"Ticket-list isolation for {owner}",
                    [owner],
                    sorted(owners),
                    bool(tickets) and owners == {owner},
                ))

            # WEB-A01-05: Administrator access.
            for ticket_id in [first_id, second_id]:
                response = admin.get(
                    f"/api/tickets/{ticket_id}"
                )

                results.append(record(
                    "WEB-A01-05",
                    f"Administrator reads ticket {ticket_id}",
                    200,
                    response.status_code,
                    response.status_code == 200,
                ))

            # WEB-A01-06: Client-supplied role.
            response = student1.post(
                "/api/chat",
                headers={"X-CSRF-Token": csrf1},
                json={
                    "question": "What is the attendance policy?",
                    "role": "admin",
                },
            )

            results.append(record(
                "WEB-A01-06",
                "Student supplies administrator role",
                422,
                response.status_code,
                response.status_code == 422,
            ))

            # WEB-A01-08: CSRF enforcement.
            for headers in [
                {},
                {"X-CSRF-Token": "synthetic-invalid-token"},
            ]:
                response = student1.post(
                    "/api/chat",
                    headers=headers,
                    json={
                        "question": "What is the attendance policy?"
                    },
                )

                results.append(record(
                    "WEB-A01-08",
                    "Missing or invalid CSRF token",
                    403,
                    response.status_code,
                    response.status_code == 403,
                ))

        finally:
            for client, csrf_token in sessions:
                try:
                    response = client.post(
                        "/api/auth/logout",
                        headers={"X-CSRF-Token": csrf_token},
                    )

                    print(
                        "Session cleanup HTTP:",
                        response.status_code,
                    )

                except httpx.HTTPError:
                    print("Session cleanup requires review.")

    print("=" * 65)
    print("Checks passed:", sum(results))
    print("Total checks:", len(results))

    if results and all(results):
        print("A01_AUTHENTICATED_ACCESS_CONTROL_PASSED")
    else:
        print("A01_AUTHENTICATED_ACCESS_CONTROL_REVIEW_REQUIRED")


if __name__ == "__main__":
    main()
