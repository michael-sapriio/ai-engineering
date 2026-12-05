# Northwind Labs Operations Handbook

This handbook is a fictional example written for this repository. It deliberately mixes the kinds of content real
documents contain (short FAQ entries, long policy prose, a table, a command listing, a nested specification and
free-flowing notes), so that different chunking strategies behave differently on it.

## FAQ

How do I reset my password? Open the Self-Service Portal, choose Forgot Password and follow the link in the email. The link expires after 30 minutes.

How do I request a new laptop? Submit a Hardware Request ticket and your manager will approve it within 3 working days.

Where can I find my payslip? Payslips are published in the HR Portal on the 25th of every month.

Who do I contact about a broken badge? Email the facilities team or visit the front desk, and a replacement badge is issued the same day.

How do I book a meeting room? Use the Rooms app, and cancel at least 15 minutes before the start if the room is not needed.

Can I bring a guest to the office? Yes. Register the guest at the front desk before 17:00 on the day of the visit.

## Travel Policy

### Booking

Business travel must be booked through the Northwind Travel Portal at least 14 days before departure. Bookings made later than that require approval from a department head, who usually responds within 2 working days. Flights are economy class for trips shorter than 6 hours, and trips of 6 hours or longer may be booked in premium economy. Travellers are expected to choose the lowest logical fare, and the portal highlights the three cheapest options for every route.

### Reimbursement limits

Hotel and meal limits depend on the city tier. The limits are shown in the table below.

| City tier | Hotel per night | Meals per day |
|---|---|---|
| Tier 1 (New York, London, Singapore) | 220 USD | 70 USD |
| Tier 2 (Chicago, Berlin, Bangalore) | 160 USD | 55 USD |
| Tier 3 (all other cities) | 120 USD | 45 USD |

Claims above these limits are rejected unless the traveller obtained written approval before the trip.

### Exceptions

The dependent travel stipend is paid after the trip is completed. It is 300 USD per trip. Exceptions to any other travel rule require written approval from the Finance Director before the trip starts.

## Incident Runbook

When the payments service degrades, work through these steps in order.

Step 1: open the error rate dashboard. If the error rate exceeds 5% for 10 minutes, page the on-call engineer.

Step 2: list the pods and restart the API deployment with the commands below.

```bash
# list the pods in the payments namespace
kubectl get pods -n payments

# restart the API deployment
kubectl rollout restart deployment/payments-api -n payments
```

Step 3: if the restart does not fix the problem within 15 minutes, escalate to the Incident Commander and open a bridge call.

## Data Retention Specification

### Customer data

#### Active accounts

Customer data for active accounts is retained for the lifetime of the account plus 90 days.

#### Closed accounts

Customer data for closed accounts is deleted after 30 days. Backups containing that data are purged within 35 days of the deletion.

### Logs

#### Application logs

Application logs are kept for 14 days.

#### Audit logs

Audit logs are kept for 400 days because of regulatory requirements.

### Legal hold

Any retention period is suspended while a legal hold is in force, and deletion resumes only after Legal confirms in writing that the hold has been lifted.

## Vendor Review Notes

The vendor review for the analytics platform took place on Tuesday afternoon, and most of the discussion was about price and about where the data would be stored. The team compared three vendors against the requirements agreed last quarter, and two of them were dropped early because they could not meet the security questionnaire. The remaining vendor presented a roadmap that the team found convincing, although several attendees asked for clearer commitments on support response times. The budget cap for the contract was set at 40,000 USD per year, and the renewal decision is due on 14 March. Several attendees raised concerns about data residency, and the vendor confirmed that all customer data would remain in the EU region. The group agreed that a pilot of 8 weeks should come before any signature, and that the pilot should be run by the analytics team with a named owner from security.
