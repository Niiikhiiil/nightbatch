# Nightbatch

Nightbatch is a local print exchange pilot. Print shops list overnight production capacity and their cost and minimum profit. Buyers submit standardized print orders, maximum budgets, city and pickup deadlines. Every 15 seconds, a Python worker pools at least two compatible orders and reserves a slot if the projected payout covers the shop's costs and profit requirement.

## What is Nightbatch used for?

Nightbatch is a local business-to-business (B2B) print marketplace that connects customers who need small quantities of printed materials with print shops that have spare production capacity. It groups compatible customer orders into a single overnight booking so the print shop can share production overhead across several orders.

Typical products include A5 flyers, A6 postcards and A4 promotional leaflets. Orders must use one of the standardized print specifications supported by the pilot.

## Why is Nightbatch needed?

- **Print shops lose revenue when equipment sits idle.** Spare production capacity can be offered to nearby buyers.
- **Small print orders can be expensive.** Combining compatible orders can spread setup costs and reduce the cost of serving each customer.
- **Businesses need printed materials on short notice.** Customers can submit their budgets and pickup deadlines without individually contacting multiple print shops.
- **Manual coordination takes time.** The matching engine automatically checks compatibility, available capacity, buyer budgets, deadlines and seller profit requirements.
- **Marketplace operators need a scalable revenue model.** Eligible bookings can generate commission automatically while the platform is running.

## Where can Nightbatch be used?

The initial target market is a city or local business district with multiple commercial print shops and frequent demand for small print orders. Pune and Mumbai are example cities included in the pilot data.

| Location or industry | Example use |
| --- | --- |
| Commercial print shops and digital printing studios | Fill available overnight production slots. |
| Restaurants, cafés and retail stores | Order promotional flyers, menus or offer cards for the following day. |
| Event management companies | Arrange small batches of invitations or event handouts with a pickup deadline. |
| Advertising and design agencies | Pool print requests from multiple clients. |
| Local markets and small businesses | Obtain standardized promotional materials within a predefined budget. |
| Colleges and training institutions | Arrange eligible flyers and event promotional materials. |
| E-commerce sellers | Order compatible printed promotional inserts for upcoming shipments. |

The city-based matching model is suited to local pickup. Expansion into other cities would depend on onboarding enough buyers and print providers.

## Who are the end users?

| User | What they need | How they use Nightbatch | Benefit |
| --- | --- | --- | --- |
| Print shop owner or production manager (seller) | Additional orders for spare production capacity | List available units, stock specification, cost per unit, minimum profit and pickup-ready time | Potential additional revenue from otherwise unused capacity |
| Small business owner (buyer) | Affordable, timely promotional materials | Submit the required quantity, stock, city, maximum budget and deadline | Access to compatible local production within budget |
| Marketing agency or freelance designer (buyer) | Reliable printed materials for clients | Submit standardized print requests and track booking status | Less time spent coordinating print suppliers |
| Event organizer (buyer) | Printed materials needed for an upcoming event | Submit quantities and a pickup deadline | Access to matching local capacity |
| Marketplace owner (platform operator) | Automated transaction-based revenue | Monitor orders, capacity, bookings, projected seller payouts and platform fees | Potential commission from completed customer orders |

The first commercial users would ideally be independent digital print shops and recurring small-business buyers in one city. The current pilot presents all participant activities in a shared dashboard. Separate seller, buyer and administrator accounts are part of the commercial development scope.

## How Nightbatch is used

### 1. Print shop publishes capacity

The seller opens **Capacity** and selects **List capacity**. They enter their shop name, city, supported print stock, maximum available units, production cost per unit, minimum profit for accepting a batch and the time when the finished order can be ready for pickup.

### 2. Buyer submits a print order

The buyer opens **Orders**, selects **New order** and enters their name, city, print stock, required quantity, maximum total budget and pickup deadline.

The order enters the waiting queue.

### 3. Nightbatch automatically finds compatible orders

The Python matching engine runs every 15 seconds when autopilot is enabled. It can also be triggered using **Run matching**.

The engine:

1. Finds waiting orders in the same city with the same supported stock specification.
2. Checks whether the seller's ready time meets the buyer's deadline.
3. Ensures the combined quantity fits the available capacity.
4. Calculates prices within each buyer's maximum budget.
5. Checks that the seller's projected payout covers production costs and their minimum profit after the platform commission.
6. Books a batch if at least two compatible orders satisfy these conditions.

### 4. Participants review the booking

The dashboard shows booked orders, reserved capacity, total order value, projected seller payout and projected platform commission. Orders that cannot currently be matched remain waiting until a suitable slot becomes available or their deadlines expire.

### 5. Print shop fulfills the order (commercial workflow)

Following a commercial launch, buyers would supply approved artwork and payment. The print shop would prepare and print the combined batch, perform quality checks and notify customers when their individual orders are ready for pickup.

Artwork handling, physical production and payment processing are planned commercial features. The existing pilot demonstrates the booking and matching workflow.

## Real-world example

Suppose a Pune print shop has spare capacity for 1,000 A5 matte 170gsm flyers overnight. Its production cost is INR 3 per unit, and it requires at least INR 300 profit.

Two nearby businesses submit orders:

| Buyer | Quantity | Maximum budget |
| --- | ---: | ---: |
| Olive Cafe | 300 flyers | INR 1,800 |
| Studio North | 250 flyers | INR 1,500 |

Both orders use the same specification and have compatible pickup deadlines. Nightbatch can reserve a single batch using 550 units of the shop's capacity.

Using the current matching engine and its whole-INR pricing:

| Transaction breakdown | Amount |
| --- | ---: |
| Combined buyer charges | INR 2,167 |
| Platform commission (10%, rounded down) | INR 216 |
| Projected seller payout | INR 1,951 |
| Seller's production cost | INR 1,650 |
| Projected seller profit | INR 301 |

The engine creates this reservation automatically, even when the marketplace operator is asleep, provided the server remains running. Revenue would become real after successful fulfillment and collection of customer payments.

## Run locally

Prerequisites: Node.js 20.19+ or 22.12+, Python 3.10+.

In one terminal:

    python backend/server.py

On this Windows machine, the working interpreter is:

    & 'C:\Users\A3\AppData\Local\Python\bin\python.exe' backend/server.py

In another terminal:

    npm.cmd install
    npm.cmd run dev

Open http://localhost:5173. The frontend proxies API requests to port 8787. The SQLite database is created automatically with illustrative orders and capacity. Autopilot starts enabled. Use the matching button to trigger a cycle immediately.

## Market research (22 December 2026)

- [Ekam Capacity](https://ekamcapacity.com/) already lists idle shifts and equipment and facilitates direct deals.
- [GrowinCo](https://www.growinco.com/idle-capacities-listing) connects manufacturers with co-manufacturing demand.
- [BrokerPrint](https://www.brokerprints.com/printing-marketplace) offers a competitive bidding marketplace for print buyers.
- [Dataline](https://www.dataline.eu/en/multipress/end-end-process-optimisation/gang-run/imp-gang-run-integration) provides automated gang-run optimization in print production software.
- [Production Solutions](https://www.productionsolutions.com/the-good-the-bad-and-the-truth-about-ganged-print-runs/) explains the setup cost savings and specification constraints of pooling print jobs.

The proposed differentiation is the combination of city-level overnight slots, multiple independently budgeted buyers, automatic reservation against a minimum seller profit, and commission on each batch. The searches did not establish an exact equivalent, but cannot establish worldwide uniqueness or what private AI systems have generated.

## Business model

A proposed 10% commission on booked order value. For example, INR 100,000 in monthly completed orders would imply INR 10,000 gross platform commission before operating costs, taxes, refunds and payment fees. This is a scenario, with no validated demand or guaranteed income.

## Pilot scope

The matching engine supports three standardized full-color print stock specifications, city matching, capacity limits, deadline checks, buyer budgets, minimum seller profit, automatic matching, atomic booking and persistent SQLite records. Pricing is expressed in whole INR and matching uses a greedy earliest-deadline strategy. The UI polls the backend every three seconds.

All bookings and commission are simulated. No payment or print file is collected. Before a commercial launch, validate demand with local print shops and buyers, introduce authenticated accounts and authorization, artwork upload and preflight, actual imposition and production confirmation, payment processing and refunds, notifications, contractual terms, and hosted infrastructure. Physical fulfillment requires independently arranged staffed shop operations. The current single-user local API is a prototype and must not be exposed publicly.

